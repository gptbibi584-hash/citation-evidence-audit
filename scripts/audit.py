"""Offline evidence-record validator. Never proves semantic truth or publication status."""
import argparse
import csv
import io
import hashlib
import json
import math
import re
import sys
from datetime import date
from pathlib import Path
import unicodedata

VERSION="0.1.0-preview"
NOTICE="Record consistency and declared review readiness only; neither source authenticity nor scientific truth is verified. A review fingerprint binds content, not identity."

def _pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out:
            raise ValueError("duplicate JSON key")
        out[k]=v
    return out

def _finite(x):
    if isinstance(x,float) and not math.isfinite(x):
        raise ValueError("non-finite number")
    if isinstance(x,dict):
        for v in x.values(): _finite(v)
    if isinstance(x,list):
        for v in x: _finite(v)

def parse_json(text):
    val=json.loads(text,object_pairs_hook=_pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError("non-finite number")))
    _finite(val)
    return val

def fingerprint(record):
    payload={k:v for k,v in record.items() if k!="review"}
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")).hexdigest()

def nonempty(v):
    return isinstance(v,str) and any(not (c.isspace() or unicodedata.category(c).startswith("C")) for c in v)

def normalize_doi(value):
    if not isinstance(value,str): return None
    v=value.strip()
    if v.lower().startswith("https://doi.org/"): v=v[len("https://doi.org/"):]
    elif v.lower().startswith("doi:"): v=v[4:].strip()
    if not re.fullmatch(r"10\.[0-9]{4,9}/[^\s?#]+",v) or any(unicodedata.category(c).startswith("C") for c in v):
        return None
    return v.lower()

def valid_date(v):
    try: return isinstance(v,str) and date.fromisoformat(v).isoformat()==v
    except (ValueError,TypeError): return False

def normalize_text(v):
    return " ".join(unicodedata.normalize("NFC",v).split()).casefold() if isinstance(v,str) else None

def validate_reference(ref):
    if not isinstance(ref,dict): return False
    if not nonempty(ref.get("title")) or type(ref.get("year")) is not int: return False
    if not isinstance(ref.get("authors"),list) or not ref["authors"] or not all(nonempty(a) for a in ref["authors"]): return False
    return (ref.get("doi") is None and nonempty(ref.get("identifier"))) or normalize_doi(ref.get("doi")) is not None

def compare_reference(a,b):
    if not validate_reference(a) or not validate_reference(b): return ["incomplete reference"]
    differences=[]
    for key in ("title","year","authors"):
        left,right=a[key],b[key]
        if key=="authors": left,right=[normalize_text(v) for v in left],[normalize_text(v) for v in right]
        elif key=="title": left,right=normalize_text(left),normalize_text(right)
        if left!=right: differences.append(key)
    for key in ("venue","publisher","volume","issue","page"):
        if a.get(key) is not None and normalize_text(str(a[key]))!=normalize_text(str(b.get(key))): differences.append(key)
    if a.get("doi") is not None or b.get("doi") is not None:
        if normalize_doi(a.get("doi"))!=normalize_doi(b.get("doi")): differences.append("doi")
    elif normalize_text(a.get("identifier"))!=normalize_text(b.get("identifier")): differences.append("identifier")
    return differences

def validate_scope(scope,sources,claims,errors,blockers):
    if not nonempty(scope.get("manuscript_version")): errors.append("scope.manuscript_version required")
    cov=scope.get("coverage")
    if cov not in ("complete","partial"): errors.append("scope.coverage invalid")
    if cov!="complete": blockers.append("scope coverage incomplete")
    for key,items in (("received_sources",sources),("received_claims",claims)):
        v=scope.get(key)
        if v is None and cov=="partial": continue
        if type(v) is not int or v<0 or v<len(items) or (cov=="complete" and v!=len(items)):
            errors.append("scope."+key+" inconsistent")
    lim=scope.get("limitations")
    if not isinstance(lim,list) or not all(nonempty(x) for x in lim) or (cov=="partial" and not lim):
        errors.append("scope limitations missing or invalid")
    if not claims: blockers.append("no claims declared")

def index_items(items,kind,errors):
    result={}
    for item in items:
        if not isinstance(item,dict) or not nonempty(item.get("id")):
            errors.append(kind+" id missing"); continue
        ident=item["id"]
        if ident in result: errors.append(kind+" duplicate id "+ident); continue
        result[ident]=item
    return result

def validate_metadata(s,errors,blockers):
    ref=s.get("reference"); m=s.get("metadata"); sid=s["id"]
    if not validate_reference(ref): errors.append(sid+" invalid reference")
    if not isinstance(m,dict): errors.append(sid+" metadata missing"); return
    status=m.get("status")
    if status not in ("verified","pending","mismatch","not_found","source_conflict"):
        errors.append(sid+" invalid metadata status"); return
    if status!="verified": blockers.append(sid+" identity "+status)
    if status!="pending" and (not nonempty(m.get("source")) or not valid_date(m.get("checked_at"))):
        errors.append(sid+" metadata evidence/date required")
    if status=="verified":
        diff=compare_reference(ref,m.get("record"))
        if diff: errors.append(sid+" verified metadata conflicts: "+", ".join(diff))

def normalize_quote(value):
    return " ".join(unicodedata.normalize("NFC",value).split()) if isinstance(value,str) else ""

def source_pages(source,errors):
    sid=source["id"]; pages={}
    if source.get("access") not in ("unavailable","metadata","abstract","excerpt","fulltext_relevant_read"):
        errors.append(sid+" access level invalid")
    if source.get("access")!="unavailable" and not nonempty(source.get("version")):
        errors.append(sid+" source version missing")
    values=source.get("pages")
    if not isinstance(values,list): errors.append(sid+" pages must be array"); return pages
    for p in values:
        if not isinstance(p,dict) or type(p.get("pdf_page")) is not int or p["pdf_page"]<1 or not nonempty(p.get("text")):
            errors.append(sid+" invalid page"); continue
        if p["pdf_page"] in pages: errors.append(sid+" duplicate PDF page"); continue
        if p.get("printed_page") is not None and not nonempty(p["printed_page"]): errors.append(sid+" invalid printed page")
        pages[p["pdf_page"]]=p
    return pages

def validate_links(claim,src_index,page_index,errors,blockers,rows):
    cid=claim["id"]; links=claim.get("links")
    action=claim.get("action")
    final=claim.get("final_text")
    if not nonempty(claim.get("text")) or not nonempty(claim.get("location")): errors.append(cid+" claim text/location required")
    if action not in ("retain","revise","remove","pending"): errors.append(cid+" invalid action")
    if action=="retain" and final!=claim.get("text"): errors.append(cid+" retain final_text differs")
    if action=="revise" and not nonempty(final): errors.append(cid+" revision final_text missing")
    if action=="remove" and final is not None: errors.append(cid+" removed final_text must be null")
    if action=="pending": blockers.append(cid+" pending action")
    kind=claim.get("kind")
    if kind not in ("source_report","numeric","causal","direct_quote","synthesis","proposal","scope_note"): errors.append(cid+" kind invalid")
    if kind in ("synthesis","proposal","scope_note") and not nonempty(claim.get("inference_note")): errors.append(cid+" inference_note required")
    if not isinstance(links,list): errors.append(cid+" links must be array"); return
    if action in ("retain","revise") and not links and kind!="scope_note": blockers.append(cid+" lacks evidence links")
    supported=False
    for link in links:
        if not isinstance(link,dict): errors.append(cid+" invalid link"); continue
        sid=link.get("source_id")
        if not isinstance(sid,str) or sid not in src_index: errors.append(cid+" unknown source"); continue
        src=src_index[sid]; page=link.get("pdf_page"); quote=link.get("quote")
        if link.get("support")!="not_checked":
            if link.get("source_version")!=src.get("version"): errors.append(cid+" "+sid+" source version mismatch")
            expected=final if action in ("retain","revise") or (action=="pending" and final is not None) else claim.get("text")
            if action!="remove" and link.get("assessed_text")!=expected: errors.append(cid+" "+sid+" assessed_text stale")
            if not nonempty(link.get("assessed_text")): errors.append(cid+" "+sid+" assessed_text missing")
        support=link.get("support")
        role=link.get("role")
        basis=link.get("basis")
        if role not in ("evidence","counterevidence","study_object"): errors.append(cid+" "+sid+" invalid role")
        if support not in ("supports","partial","contradicts","not_located","not_checked"): errors.append(cid+" "+sid+" invalid support")
        levels=("unavailable","metadata","abstract","excerpt","fulltext_relevant_read")
        if support!="not_checked":
            if basis not in levels[1:] or src.get("access") not in levels or levels.index(basis)>levels.index(src["access"]):
                errors.append(cid+" "+sid+" basis exceeds access")
            if basis=="metadata" and support in ("supports","partial","contradicts"):
                errors.append(cid+" "+sid+" metadata cannot establish semantic support")
            if not nonempty(link.get("rationale")) or not valid_date(link.get("checked_at")):
                errors.append(cid+" "+sid+" rationale/date missing")
        if action in ("retain","revise"):
            if support!="supports": blockers.append(cid+" "+sid+" "+str(support))
            if basis=="abstract" and kind in ("numeric","causal","direct_quote"):
                if kind=="causal" or link.get("verification_target")!="abstract_content": blockers.append(cid+" "+sid+" abstract insufficient")
            if support=="supports" and role!="study_object": supported=True
        located="not_checked"; page_sha=None
        if link.get("support")!="not_checked":
            if type(page) is not int or page not in page_index[sid]:
                errors.append(cid+" "+sid+" PDF page not present"); located="missing_page"
            else:
                actual=page_index[sid][page]
                page_sha=hashlib.sha256(actual["text"].encode("utf-8")).hexdigest()
                if actual.get("printed_page")!=link.get("printed_page"):
                    errors.append(cid+" "+sid+" printed page mismatch")
                if support=="not_located":
                    located="not_located"
                elif not nonempty(quote) or normalize_quote(quote) not in normalize_quote(actual["text"]):
                    errors.append(cid+" "+sid+" quote not located"); located="not_located"
                else: located="located"
        rows.append({"claim_id":cid,"source_id":sid,"pdf_page":page,"printed_page":link.get("printed_page"),
                     "literal_quote":located,"declared_support":link.get("support"),"page_sha256":page_sha,
                     "claim_sha256":hashlib.sha256(link["assessed_text"].encode("utf-8")).hexdigest() if isinstance(link.get("assessed_text"),str) else None,
                     "semantic_status":"declared_by_reviewer_not_machine_verified"})
    if action in ("retain","revise") and kind!="scope_note" and not supported: blockers.append(cid+" lacks declared supporting evidence")

def validate_publication(source,active_links,errors,blockers,flags):
    sid=source["id"]; p=source.get("publication")
    if not isinstance(p,dict): errors.append(sid+" publication record missing"); return
    status=p.get("status")
    allowed=("not_checked","no_notice_found","corrected","expression_of_concern","retracted","withdrawn","not_applicable")
    if status not in allowed: errors.append(sid+" invalid publication status"); return
    if status!="not_checked" and (not nonempty(p.get("evidence")) or not valid_date(p.get("checked_at"))):
        errors.append(sid+" publication evidence/date required")
    if status in ("corrected","expression_of_concern","retracted","withdrawn","not_applicable") and not nonempty(p.get("impact")):
        errors.append(sid+" publication impact required")
    if status in ("corrected","expression_of_concern","retracted","withdrawn"):
        flags.append({"source_id":sid,"status":status})
    if active_links and status=="not_checked": blockers.append(sid+" publication status not checked")
    if status in ("expression_of_concern","retracted","withdrawn") and any(l.get("role")!="study_object" for l in active_links):
        blockers.append(sid+" "+status+" cannot establish substantive support")

def validate_review(record,errors,blockers):
    r=record["review"]
    if r.get("status") not in ("pending","completed"): errors.append("review status invalid")
    if type(r.get("independent")) is not bool or type(r.get("coverage_checked")) is not bool: errors.append("review booleans invalid")
    if r.get("coverage_checked") is True and not nonempty(r.get("coverage_note")): errors.append("coverage note required")
    if r.get("status")!="completed": blockers.append("independent review pending"); return
    if not nonempty(r.get("reviewer")): errors.append("reviewer required")
    if r.get("independent") is not True: blockers.append("independent review not declared")
    if r.get("coverage_checked") is not True: blockers.append("coverage review not declared")
    if r.get("fingerprint")!=fingerprint(record): errors.append("review fingerprint stale or missing")

def audit(record):
    errors=[]; blockers=[]; flags=[]; rows=[]
    if not isinstance(record,dict):
        return {"record_consistent":False,"checked_delivery_eligible":False,"consistency_errors":["root must be object"],"delivery_blockers":[],"publication_flags":[],"rows":[],"scope_notice":NOTICE}
    if record.get("schema_version")!="0.1": errors.append("unsupported schema_version")
    if not isinstance(record.get("scope"),dict): errors.append("scope must be object")
    if not isinstance(record.get("sources"),list): errors.append("sources must be array")
    if not isinstance(record.get("claims"),list): errors.append("claims must be array")
    if not isinstance(record.get("review"),dict): errors.append("review must be object")
    if not errors:
        sources=record["sources"]; claims=record["claims"]
        validate_scope(record["scope"],sources,claims,errors,blockers)
        src_index=index_items(sources,"source",errors)
        claim_index=index_items(claims,"claim",errors)
        page_index={}
        for source in src_index.values():
            validate_metadata(source,errors,blockers)
            page_index[source["id"]]=source_pages(source,errors)
        for claim in claim_index.values(): validate_links(claim,src_index,page_index,errors,blockers,rows)
        if not any(c.get("action") in ("retain","revise") for c in claim_index.values()): blockers.append("no active claims")
        all_linked=set()
        active_links={sid:[] for sid in src_index}
        for c in claim_index.values():
            links=c.get("links")
            if not isinstance(links,list): continue
            for link in links:
                if not isinstance(link,dict) or not isinstance(link.get("source_id"),str): continue
                sid=link["source_id"]
                if sid not in src_index: continue
                all_linked.add(sid)
                if c.get("action") in ("retain","revise"): active_links[sid].append(link)
        for sid,source in src_index.items():
            if sid not in all_linked: blockers.append(sid+" unlinked source")
            validate_publication(source,active_links[sid],errors,blockers,flags)
        validate_review(record,errors,blockers)
    return {"record_consistent":not errors,"checked_delivery_eligible":not errors and not blockers,
            "consistency_errors":errors,"delivery_blockers":blockers,"publication_flags":flags,"rows":rows,"scope_notice":NOTICE}

def compare_snapshot(reference,provider,raw):
    result={"provider":provider,"status":"unverified_snapshot","differences":[],
            "identity_verified":False,"publication_status_verified":False,"publication_notice_hint":False,
            "scope_notice":"Offline comparison of supplied API-shaped JSON only; authenticity, freshness, publisher version, and notices are unverified."}
    if not validate_reference(reference):
        result["reason"]="invalid input reference"; return result
    try:
        if provider=="crossref":
            if raw["status"]!="ok": raise ValueError("non-ok response")
            m=raw["message"]
            authors=[a.get("name") or " ".join(filter(None,[a.get("given"),a.get("family")])) for a in m["author"]]
            record={"title":m["title"][0],"authors":authors,"year":m["issued"]["date-parts"][0][0],"doi":m["DOI"],
                    "venue":(m.get("container-title") or [None])[0],"publisher":m.get("publisher"),"volume":m.get("volume"),"issue":m.get("issue"),"page":m.get("page")}
            result["publication_notice_hint"]=bool(m.get("update-to") or m.get("updated-by"))
        elif provider=="datacite":
            m=raw["data"]["attributes"]
            if m.get("state") not in (None,"findable"): raise ValueError("not a findable metadata record")
            authors=[" ".join(filter(None,[a.get("givenName"),a.get("familyName")])) or a.get("name") for a in m["creators"]]
            record={"title":m["titles"][0]["title"],"authors":authors,"year":m["publicationYear"],"doi":m["doi"],"publisher":m.get("publisher")}
            result["publication_notice_hint"]=any(isinstance(x,dict) and x.get("relationType") in ("IsObsoletedBy","IsNewVersionOf","IsPreviousVersionOf") for x in m.get("relatedIdentifiers",[]))
        else: raise ValueError("unsupported provider")
        if not validate_reference(record): raise ValueError("missing or invalid metadata fields")
        result["record"]=record
        result["differences"]=compare_reference(reference,record)
        result["status"]="metadata_mismatch" if result["differences"] else "metadata_fields_match"
    except (KeyError,TypeError,ValueError,IndexError,AttributeError):
        result["reason"]="malformed, missing, or unavailable provider record"
    return result

MAX_BYTES=8*1024*1024
def read_record(path):
    if path=="-": raw=sys.stdin.buffer.read(MAX_BYTES+1)
    else:
        with open(path,"rb") as f: raw=f.read(MAX_BYTES+1)
    if len(raw)>MAX_BYTES: raise ValueError("input exceeds 8 MiB; split the audit into declared scopes")
    return parse_json(raw.decode("utf-8-sig"))

def csv_safe(value):
    if isinstance(value,str) and value.lstrip().startswith(("=","+","-","@")): return "'"+value
    if isinstance(value,str) and value.startswith(("\t","\r","\n")): return "'"+value
    return value

def report_csv(result):
    columns=["claim_id","source_id","pdf_page","printed_page","literal_quote","declared_support","page_sha256","claim_sha256","semantic_status"]
    buf=io.StringIO(newline="")
    writer=csv.DictWriter(buf,fieldnames=columns)
    writer.writeheader()
    for row in result["rows"]: writer.writerow({k:csv_safe(row.get(k)) for k in columns})
    return buf.getvalue()

def main(argv=None):
    ap=argparse.ArgumentParser(description=NOTICE)
    ap.add_argument("--version",action="version",version=VERSION)
    sub=ap.add_subparsers(dest="command",required=True)
    p=sub.add_parser("check",help="Validate local JSON evidence record"); p.add_argument("record"); p.add_argument("--require-ready",action="store_true"); p.add_argument("--format",choices=("json","csv"),default="json")
    p=sub.add_parser("fingerprint",help="Hash declared scope, claims and evidence excluding review"); p.add_argument("record")
    p=sub.add_parser("compare-metadata",help="Compare a local reference JSON with a supplied Crossref or DataCite JSON snapshot; no network")
    p.add_argument("provider",choices=("crossref","datacite")); p.add_argument("reference"); p.add_argument("response")
    a=ap.parse_args(argv)
    try:
        if a.command=="compare-metadata":
            if a.reference=="-" and a.response=="-": raise ValueError("only one input may be stdin")
            result=compare_snapshot(read_record(a.reference),a.provider,read_record(a.response))
            print(json.dumps(result,ensure_ascii=False,indent=2)); return 0 if result["status"]=="metadata_fields_match" else 2
        record=read_record(a.record)
        if a.command=="fingerprint":
            if not isinstance(record,dict): raise ValueError("root must be object")
            print(json.dumps({"content_fingerprint":fingerprint(record),"scope_notice":NOTICE},ensure_ascii=False)); return 0
        out=audit(record)
        if a.format=="csv": sys.stdout.write(report_csv(out))
        else: print(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False))
        return 2 if not out["record_consistent"] or (a.require_ready and not out["checked_delivery_eligible"]) else 0
    except (ValueError,TypeError,OSError,RecursionError,UnicodeError) as exc:
        print(json.dumps({"input_error":type(exc).__name__,"detail":str(exc),"scope_notice":NOTICE},ensure_ascii=False)); return 1

if __name__=="__main__": raise SystemExit(main())
