---
title: SAVVI logical ontology
type: Publication
description: Exchange entities, their attributes and controlled values.
sources:
- id: logical-baseline
  author: SAVVI
  resource: https://www.digitalservicedesigner.com/dsdpublish/savvi-logical-model/1.0.2-baseline/
- id: logical-ttl
  author: SAVVI
  resource: https://www.digitalservicedesigner.com/dsdpublish/savvi-logical-model/1.0.2-baseline/logicalmodel.ttl
- id: govuk-model-html
  author: Government Digital Service, DSIT and DCMS
  resource: https://www.gov.uk/government/publications/data-models-for-vulnerability/data-models-for-vulnerability
x-vdf-relationships:
- predicate: includes
  target: code-lists.md
  evidence: logical-ttl
- predicate: describes
  target: xml-schema.md
  evidence: logical-baseline
---

# SAVVI logical ontology

The Turtle file contains 717 triples and 16 distinct class IRIs in the logical namespace. The publisher JSON has 17 entity entries and 23 relationship entries. Two entries are named Place. The Turtle version string is 1.0. Keep the representation and edition with any count or mapping.

## Related records

- Includes [Controlled values in the logical model](code-lists.md)
- Describes [Logical XML Schema](xml-schema.md)

## Sources

- [SAVVI logical model baseline](https://www.digitalservicedesigner.com/dsdpublish/savvi-logical-model/1.0.2-baseline/)
- [SAVVI logical model ontology](https://www.digitalservicedesigner.com/dsdpublish/savvi-logical-model/1.0.2-baseline/logicalmodel.ttl)
- [Data Models for Vulnerability (HTML)](https://www.gov.uk/government/publications/data-models-for-vulnerability/data-models-for-vulnerability)
