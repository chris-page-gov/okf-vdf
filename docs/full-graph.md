# Full graph materialisation

`scripts/materialise_full_graph.py` combines the repository's complete local
OKF dataset with the pinned Concept and Logical Model Turtle publisher files.
It writes the combined YAML-LD delivery file outside the repository. The
default is a sibling path; pass `--output` to choose an owner delivery folder.
The builder rejects output paths that resolve inside the repository.

The local OKF N-Quads input keeps its existing graph names and default-graph
metadata. The publisher files are added as separate named graphs:

- `urn:okf:vdf:publisher:concept:1.0.2`
- `urn:okf:vdf:publisher:logical:1.0.2`

The builder preserves publisher triples, including blank-node structures,
annotations and RDF lists. It does not merge publisher descriptions into the
local OKF graph. The publisher Turtle licence status is unconfirmed (the ODI
licence field is `Unknown`), so the combined graph stays in the owner delivery
location. The repository retains only the builder, this procedure and a
non-content receipt containing input/output hashes, graph identifiers, counts
and validation results. It does not retain publisher graph descriptions or
annotations in the receipt.

The builder requires the pinned Explorer checkout at commit
`5d8fc2e397ec6ed08692c3bc6294e92d731b0b4b` for its shared YAML-LD renderer and
URDNA2015 semantic reader. Run it in the associated Python environment. Set
these shell variables to local paths before using the examples:

```sh
EXPLORER=/path/to/pinned/okf-explorer
PYTHON="$EXPLORER/.venv/bin/python"
CONCEPT_TTL=/path/to/conceptmodel.ttl
LOGICAL_TTL=/path/to/logicalmodel.ttl
DELIVERY_DIR=/path/outside/this/repository
```

## Rebuild from local files

This uses the byte copies reviewed for the current source snapshot and the
current repository N-Quads:

```sh
"$PYTHON" scripts/materialise_full_graph.py \
  --explorer "$EXPLORER" \
  --from-files \
  --concept-turtle "$CONCEPT_TTL" \
  --logical-turtle "$LOGICAL_TTL" \
  --output "$DELIVERY_DIR/full-graph.yamlld"
```

The script verifies both Turtle files against their byte counts and SHA-256
values in `research/model-downloads.json`. The N-Quads bundle input defaults to
`generated/okf-bundle.nq`; use `--bundle-jsonld PATH` to supply the equivalent
JSON-LD input instead.

## Fetch publisher inputs

To fetch the two pinned publisher URLs directly and validate the returned
bytes against the same inventory:

```sh
"$PYTHON" scripts/materialise_full_graph.py \
  --explorer "$EXPLORER" \
  --fetch \
  --output "$DELIVERY_DIR/full-graph.yamlld"
```

## Check a saved delivery file

After materialising, replay the same inputs and verify the tracked receipt and
external delivery bytes without writing either file:

```sh
"$PYTHON" scripts/materialise_full_graph.py \
  --explorer "$EXPLORER" \
  --from-files \
  --concept-turtle "$CONCEPT_TTL" \
  --logical-turtle "$LOGICAL_TTL" \
  --output "$DELIVERY_DIR/full-graph.yamlld" \
  --check
```

The check verifies source hashes, exact deterministic output bytes, per-graph
RDF isomorphism, graph-specific canonical hashes and the canonical dataset
identity before and after the emitted YAML-LD is read again. It fails if the
local generated bundle changes; rebuild both the external delivery file and
`research/full-graph-check.json` after any such change. The receipt is
independent of the selected output destination, so the same receipt can check
byte-identical delivery copies in different external folders.

The receipt at `research/full-graph-check.json` is validation evidence only.
It does not establish publisher permission to redistribute, semantic
equivalence between the publisher models and the local graph, Explorer
acceptance of this particular bundle, or publication approval.
