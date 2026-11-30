# Applications

New business applications used to test the party matching service. They hold no audit, so they have no documents or expected result.
Each application is an extract from the underwriting system, in the payload's own shape, so the request builder reads it unchanged.

| Folder | Applicant | Tests |
| --- | --- | --- |
| w24-cactus-corner-grocery | Cactus Corner Grocery LLC, Mesa, Arizona, applying for a policy from 1 January 2026 | A successor to W8's insured, which was cancelled, sent no audit records and was dissolved. The application says the applicant never operated under another name or at this address. The registry and the carrier's own book show the same address and the same officer |

Build the request and the expected response with:

```
python tools/matching_request.py applications/w24-cactus-corner-grocery/application.json full
python tools/matching_response.py applications/w24-cactus-corner-grocery
```
