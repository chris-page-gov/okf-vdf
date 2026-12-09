---
title: Can an under-16 factor justify a referral?
type: Practice example
description: Trace the taxonomy hierarchy, then identify the additional decision evidence a referral needs.
sources:
- id: taxonomy
  author: UK government
  resource: https://www.gov.uk/government/publications/taxonomy-of-vulnerability-risk-factors/taxonomy-of-risk-factors
- id: taxonomy-ods
  author: UK government
  resource: https://assets.publishing.service.gov.uk/media/6a4232fb3413112faed80d99/Taxonomy_of_Risk_Factors_v0.3__1_.ods
- id: govuk-model-html
  author: Government Digital Service, DSIT and DCMS
  resource: https://www.gov.uk/government/publications/data-models-for-vulnerability/data-models-for-vulnerability
x-vdf-relationships:
- predicate: illustrates
  target: factors/under-16.md
  evidence: taxonomy-ods
- predicate: illustrates
  target: phases/assess.md
  evidence: govuk-model-html
- predicate: illustrates
  target: taxonomy.md
  evidence: taxonomy
---

# Can an under-16 factor justify a referral?

A council analyst finds an under-16 flag in a proposed exchange. Which other taxonomy terms follow, and what evidence would support a referral?

```mermaid
flowchart LR
    U16["Under 16"] -->|extends| U18["Under 18"]
    U18 -->|extends| U21["Under 21"]
    U16 -->|classified under| A["Age"]
```

The spreadsheet gives the two successive broader factors. The published rule makes the implication travel from the narrower factor to the broader one. Age is a category for organising terms. The reverse inference fails: an under-21 flag alone cannot establish that a person is under 16.

To decide on a referral, the model adds purpose, assessment, an identified need and a service. The age observation alone establishes neither need nor eligibility. A decision to share personal information needs its own governance evidence.

**Representation check.** The HTML nests oxygen concentrator under medical dependence on utilities. The corresponding workbook row leaves the Extends cell empty. The local graph represents the workbook’s explicit cells and keeps the HTML observation here for comparison.

## Related records

- Illustrates [Under 16](factors/under-16.md)
- Illustrates [Assess](phases/assess.md)
- Illustrates [Taxonomy of risk factors](taxonomy.md)

## Sources

- [Taxonomy of Risk Factors](https://www.gov.uk/government/publications/taxonomy-of-vulnerability-risk-factors/taxonomy-of-risk-factors)
- [Taxonomy of Risk Factors (ODS)](https://assets.publishing.service.gov.uk/media/6a4232fb3413112faed80d99/Taxonomy_of_Risk_Factors_v0.3__1_.ods)
- [Data Models for Vulnerability (HTML)](https://www.gov.uk/government/publications/data-models-for-vulnerability/data-models-for-vulnerability)
