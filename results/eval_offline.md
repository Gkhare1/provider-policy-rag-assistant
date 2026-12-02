# Evaluation results (offline)

| Metric | Result |
|---|---|
| Retrieval hit@1 | 91% (20/22) |
| Retrieval hit@3 | 100% (22/22) |
| Retrieval MRR | 0.95 |
| Answer key-fact accuracy | 90% (18/20) |
| Answered when in scope | 100% (22/22) |
| Refused when out of scope | 100% (4/4) |
| Identifiers redacted | 100% (2/2) |

## Misses

- **Q09** How is active faculty headcount counted?  
  → Headcount is counted by NPI, so a provider with two appointments is counted once. [Provider Metric Definitions § Active faculty headcount]
- **Q16** How should NPIs be stored in our systems?  
  → NPIs are validated monthly against the federal NPPES registry. [NPI Data Standards § Registry validation] Deactivated NPIs are flagged as High severity exceptions. [NPI Data Standards § Registry validation]
