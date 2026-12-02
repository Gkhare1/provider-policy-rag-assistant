# NPI Data Standards

*Westbrook Health (fictional organization). Owner: Data Governance Council.*

## Format
An NPI is a 10-digit number with no letters, spaces or dashes. The last digit is a check digit calculated with the Luhn algorithm using the prefix 80840.

## Storage
All systems must store the NPI as a 10-character text field, not as a number, so that formatting is preserved. Dashes or spaces entered by users must be removed during data staging.

## Matching
NPI is the primary key for matching providers across HR, credentialing and billing. Records without a valid NPI are routed to the HR Data Steward for correction and are excluded from automated matching until fixed.

## Registry validation
NPIs are validated monthly against the federal NPPES registry. Deactivated NPIs are flagged as High severity exceptions.
