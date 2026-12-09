# Bundle acceptance for version 0.1.0

The [candidate manifest](../generated/manifest.json) identifies the precise Reader, YAML-LD, JSON-LD and RDF bytes. The [consumer lock](../research/consumer-lock.json) pins Explorer 0.9.2 at commit `5d8fc2e397ec6ed08692c3bc6294e92d731b0b4b`. The producer checks rebuild the bundle and check the profile, the workbook, all semantic assertions, the Reader facets and the full graph receipt.

## Read the worked question

Load the Reader JSON in Explorer, then select **Can an under-16 factor justify a referral?** The record links to the government workbook and model, and offers relationship inspection for **Under 16** and **Assess**. Selecting **Historical GitHub** in **Source family** highlights two records. Keeping that selection and reloading retains both. Clearing it restores the full 126 records. [Worked question](../source/walkthrough.md)

A machine reader can follow the two successive `extendsFactor` relationships from Under 16 to Under 21 and identify the separate Age classification and Assess reference. The supporting worksheet is recorded on the RDF subject. The reverse assertion is absent. So is a workbook parent for oxygen concentrator. The source comparison explains the different HTML hierarchy. [Source comparison](../research/sources.md)

The repeatable checks below use the pinned Explorer checkout and its installed JavaScript dependencies. Supply the full Reader URL, including the `bundle` parameter and the `#walkthrough.md` fragment. The browser check opens Google Chrome and checks the loaded response bytes against the manifest. The RDF check also accepts a path to a separately downloaded N-Quads file.

```sh
node scripts/check_reader.cjs "$EXPLORER" "$READER_URL"
uv run --project "$EXPLORER" --locked python scripts/check_walkthrough.py
```

The [full graph validation receipt](../research/full-graph-check.json) covers lossless replay of both SAVVI ontologies alongside the local profile graph.

On 9 December 2026 Chrome completed the local Reader journey against the pinned application build. The Reader response SHA-256 was `41bc88d74709d01e02d371f9b437472fcd0aae44ed405d1e6e64776295301c09`. A model-assisted inspection of the local source and RDF reproduced the two age relationships, the independent Age classification and the source-linked limits on a referral decision. The acceptance checks use public standards records throughout.
