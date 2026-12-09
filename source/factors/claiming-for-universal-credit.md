---
title: Claiming for Universal Credit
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
x-vdf-row: 30
x-vdf-definition: Adult has made a claim for Universal Credit which is currently in payment.
x-vdf-relationships:
- predicate: documentedIn
  target: taxonomy.md
  evidence: taxonomy-ods
- predicate: extendsFactor
  target: factors/in-receipt-of-means-tested-benefits.md
  evidence: taxonomy-ods
- predicate: inCategory
  target: categories/financial.md
  evidence: taxonomy-ods
---

# Claiming for Universal Credit

The source label is **Claiming for Universal Credit**. See the **Risk_Factors** worksheet, row 30. The linked worksheet records any definition, category or parent supplied for this entry.

## Related records

- Is documented in [Taxonomy of risk factors](../taxonomy.md)
- Is a more specific factor than [In receipt of means-tested benefits](in-receipt-of-means-tested-benefits.md)
- Is classified under [Financial](../categories/financial.md)

## Sources

- [Taxonomy of Risk Factors (ODS)](https://assets.publishing.service.gov.uk/media/6a4232fb3413112faed80d99/Taxonomy_of_Risk_Factors_v0.3__1_.ods)
- [Taxonomy of Risk Factors](https://www.gov.uk/government/publications/taxonomy-of-vulnerability-risk-factors/taxonomy-of-risk-factors)
