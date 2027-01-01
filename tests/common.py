from copy import deepcopy
from scripts import audit
def example():
    return {
      "schema_version":"0.1",
      "scope":{"manuscript_version":"synthetic-v1","coverage":"complete","received_sources":1,"received_claims":1,"limitations":[]},
      "sources":[{"id":"S1","reference":{"title":"Synthetic field report","authors":["Example Author"],"year":2025,"doi":None,"identifier":"DEMO-001"},"metadata":{"status":"verified","source":"synthetic demonstration; not a real publication","checked_at":"2027-01-01","record":{"title":"Synthetic field report","authors":["Example Author"],"year":2025,"doi":None,"identifier":"DEMO-001"}},"version":"synthetic-v1","access":"excerpt","publication":{"status":"not_applicable","checked_at":"2027-01-01","evidence":"synthetic exercise","impact":"not a published work"},"pages":[{"pdf_page":1,"printed_page":"7","text":"Of the 24 survey respondents, 15 said the sign was easy to read. No resident survey was conducted."}]}],
      "claims":[{"id":"C1","location":"p.1 paragraph 1","text":"15 of 24 survey respondents said the sign was easy to read.","kind":"numeric","action":"retain","final_text":"15 of 24 survey respondents said the sign was easy to read.","links":[{"source_id":"S1","source_version":"synthetic-v1","pdf_page":1,"printed_page":"7","quote":"Of the 24 survey respondents, 15 said the sign was easy to read.","assessed_text":"15 of 24 survey respondents said the sign was easy to read.","role":"evidence","support":"supports","basis":"excerpt","rationale":"The respondent denominator and numerator are the same.","checked_at":"2027-01-01"}]}],
      "review":{"status":"pending","reviewer":None,"independent":False,"coverage_checked":False,"coverage_note":None,"fingerprint":None}
    }
def reviewed(x):
    x=deepcopy(x)
    x["review"]={"status":"completed","reviewer":"Synthetic reviewer (fixture only)","independent":True,"coverage_checked":True,"coverage_note":"Synthetic fixture has one declared claim; compared to fixture text.","fingerprint":audit.fingerprint(x)}
    return x
