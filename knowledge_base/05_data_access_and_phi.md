# Data Access and PHI Policy for Analytics

*Westbrook Health (fictional organization). Owner: Privacy Office. Version 4.1.*

## Minimum necessary
Analytics users may access only the minimum protected health information (PHI) needed for their role. Access is granted through role-based security groups approved by the data owner.

## Provider data versus patient data
Provider attributes such as NPI, name, department and specialty are not PHI. Patient names, medical record numbers, dates of birth and diagnoses are PHI and require approved access.

## De-identification
Datasets shared outside the analytics team must be de-identified using the HIPAA Safe Harbor method, which removes 18 identifiers including names, full dates and medical record numbers.

## AI tools
PHI must never be entered into external AI tools or public large language models. Approved internal AI assistants must log prompts and must redact identifiers before sending text to a model.

## Access reviews
Data owners review user access every 6 months. Access is removed within 1 business day of a user's termination.
