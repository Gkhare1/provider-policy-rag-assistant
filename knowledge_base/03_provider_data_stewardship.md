# Provider Data Stewardship Standard

*WestBrook Health (fictional organization). Owner: Data Governance Council. Version 1.4.*

## Purpose
This standard defines ownership, survivorship rules and quality expectations for provider data shared across systems.

## Survivorship rules
- NPI, legal name and specialty: credentialing system is the source of truth.
- Home department and employment status: HR system is the source of truth.
- Professional charges: billing system is the source of truth.

## Data stewards
Each provider data domain has a named data steward. The HR Data Steward owns employment attributes. The Credentialing Data Steward owns clinical identity attributes. The Revenue Cycle Data Steward owns billing attributes.

## Exception severity and service levels
| Severity | Example | Resolution target |
|---|---|---|
| Critical | Terminated in HR but active in billing | 2 business days |
| High | Credentialed provider missing from HR | 5 business days |
| Medium | Department mismatch between HR and credentialing | 10 business days |
| Low | Active in HR but not set up in billing | 30 days |

## Quality targets
The provider exception rate, defined as providers with at least one open exception divided by all providers in the provider master, must stay below 3%. Data quality results are reviewed weekly at the Provider Data Stewardship meeting.
