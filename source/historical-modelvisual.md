---
title: The ModelVisual repository
type: Historical repository
description: A companion tool produced diagrams and tabular views from five model inputs.
sources:
- id: modelvisual
  author: iStandUK
  resource: https://github.com/iStandUK/ModelVisual/blob/2255048c25d750871c6a32ad665cae3d6b3b54a7/README.md
- id: modelvisual-runner
  author: iStandUK
  resource: https://github.com/iStandUK/ModelVisual/blob/2255048c25d750871c6a32ad665cae3d6b3b54a7/runAll.py
- id: savvi-tree
  author: iStandUK
  resource: https://github.com/iStandUK/SAVVI/tree/48bbf1d8f4b68ab705cc0896372f820ac942c1ca
x-vdf-relationships:
- predicate: illustrates
  target: historical-savvi.md
  evidence: modelvisual
---

# The ModelVisual repository

The master-branch commit of 21 February 2021 contains 110 tracked files. The generator reads five working CSVs. Two archived sets sit alongside them. The output includes 54 graph files and 21 tabular output files. Four pairs of working tables agree after comparison by named columns and removal of blank records and surrounding whitespace. The logical pair differs in three description cells. Both repositories lack a declared reuse licence.

## Related records

- Illustrates [The 2021 SAVVI repository](historical-savvi.md)

## Sources

- [Model Visual](https://github.com/iStandUK/ModelVisual/blob/2255048c25d750871c6a32ad665cae3d6b3b54a7/README.md)
- [Model Visual generator entry point](https://github.com/iStandUK/ModelVisual/blob/2255048c25d750871c6a32ad665cae3d6b3b54a7/runAll.py)
- [iStandUK/SAVVI immutable tree](https://github.com/iStandUK/SAVVI/tree/48bbf1d8f4b68ab705cc0896372f820ac942c1ca)
