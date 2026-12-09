---
title: Unemployed
type: Risk factor
description: Published risk-factor entry in the alpha workbook.
sources:
- id: taxonomy-ods
  author: UK government
  resource: https://assets.publishing.service.gov.uk/media/6a4232fb3413112faed80d99/Taxonomy_of_Risk_Factors_v0.3__1_.ods
- id: taxonomy
  author: UK government
  resource: https://www.gov.uk/government/publications/taxonomy-of-vulnerability-risk-factors/taxonomy-of-risk-factors
x-vdf-sheet: Risk_Factors
x-vdf-row: 32
x-vdf-definition: Person of working age who is not in work, has looked for work within the past four weeks and is available
  to start within the next two weeks.
x-vdf-relationships:
- predicate: documentedIn
  target: taxonomy.md
  evidence: taxonomy-ods
- predicate: extendsFactor
  target: factors/not-in-work.md
  evidence: taxonomy-ods
- predicate: inCategory
  target: categories/financial.md
  evidence: taxonomy-ods
---

# Unemployed

The source label is **Unemployed**. See the **Risk_Factors** worksheet, row 32. The linked worksheet records any definition, category or parent supplied for this entry.

## Related records

- Is documented in [Taxonomy of risk factors](../taxonomy.md)
- Is a more specific factor than [Not in work](not-in-work.md)
- Is classified under [Financial](../categories/financial.md)

## Sources

- [Taxonomy of Risk Factors (ODS)](https://assets.publishing.service.gov.uk/media/6a4232fb3413112faed80d99/Taxonomy_of_Risk_Factors_v0.3__1_.ods)
- [Taxonomy of Risk Factors](https://www.gov.uk/government/publications/taxonomy-of-vulnerability-risk-factors/taxonomy-of-risk-factors)
