"""Build or check the Vulnerabilities Data Standard evidence bundle with pinned Explorer tools."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit

from check_taxonomy import check_taxonomy
from jsonschema import Draft202012Validator, FormatChecker
from rdflib import Dataset, RDF, URIRef

ROOT = Path(__file__).resolve().parents[1]
NAMESPACE = "urn:okf:vdf:"
REVISION = "5d8fc2e397ec6ed08692c3bc6294e92d731b0b4b"
PROFILE = ROOT / "profiles/implementation.json"
SHARED = ROOT / "profiles/bundle-wiki/v1"


def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode()


def digest(data):
    return sha256(data).hexdigest()


def record_iri(route):
    return NAMESPACE + "record:" + route.removesuffix(".md")


def build(explorer, source):
    revision = subprocess.check_output(["git", "-C", explorer, "rev-parse", "HEAD"], text=True).strip()
    if revision != REVISION:
        raise ValueError(f"Expected Explorer commit {REVISION}, found {revision}")
    sys.path.insert(0, str(explorer / "scripts"))
    from check_okf_03_source import inspect_bundle
    from build_okf_bundle import semantic_assertion
    from okf_semantic import materialize_yaml_ld, normalize_json_ld, render_yaml_ld

    receipt, reader = inspect_bundle(source)
    if not receipt["core_conformant"] or not receipt["declares_okf_0_3"] or reader is None or receipt["warnings"]:
        raise ValueError(f"Invalid OKF 0.3 source: {receipt['errors']}, {receipt['warnings']}")
    profile = json.loads(PROFILE.read_text())
    check_taxonomy(reader["nodes"])
    allowed = profile["record_types"]
    predicates = profile["relationships"]
    families = {source_id: family for family, ids in profile["primary_source_families"].items() for source_id in ids}
    context = json.loads((SHARED / "semantic-context.jsonld").read_text())["@context"]
    context["RelationshipAssertion"] = {"@id": "okf:RelationshipAssertion", "@context": context["assertions"]["@context"]}
    validator = Draft202012Validator(json.loads((SHARED / "semantic-assertion.schema.json").read_text()), format_checker=FormatChecker())
    graph, relationships = [], []
    context.update(title="http://purl.org/dc/terms/title", description="http://purl.org/dc/terms/description", route="okf:route", okf_version="okf:coreVersion")
    seen = set()
    source_urls = set()
    for route, node in sorted(reader["nodes"].items()):
        fm = node["frontmatter"]
        if node["type"] not in allowed or not node["description"] or not node["title"] or not fm.get("sources"):
            raise ValueError(f"Incomplete or unrecognised record {route}")
        node["learning_facets"] = {
            "source_family": families[fm["sources"][0]["id"]],
            "evidence_role": node["type"],
        }
        sources = {}
        for ref in fm["sources"]:
            key, url = ref["id"], ref["resource"]
            parsed = urlsplit(url)
            if key in sources or parsed.scheme != "https" or not parsed.hostname or parsed.username or not ref.get("author"):
                raise ValueError(f"Invalid source reference on {route}")
            sources[key] = ref
            source_urls.add(url)
        subject = record_iri(route)
        entity = {"@id": subject, "@type": NAMESPACE + allowed[node["type"]],
                  "rdfs:label": {"@value": node["title"], "@language": "en-GB"},
                  "http://purl.org/dc/terms/description": {"@value": node["description"], "@language": "en-GB"},
                  "prov:wasDerivedFrom": [{"@id": ref["resource"]} for ref in sources.values()]}
        entity.update(title=node["title"], description=node["description"], route=route)
        if fm.get("x-vdf-sheet"):
            entity[NAMESPACE + "sourceSheet"] = fm["x-vdf-sheet"]
            entity[NAMESPACE + "sourceRow"] = fm["x-vdf-row"]
        if fm.get("x-vdf-definition"):
            entity["http://www.w3.org/2004/02/skos/core#definition"] = {"@value": fm["x-vdf-definition"], "@language": "en-GB"}
        if fm.get("x-vdf-publisher-iri"):
            entity["rdfs:seeAlso"] = {"@id": fm["x-vdf-publisher-iri"]}
        graph.append(entity)
        for index, rel in enumerate(fm.get("x-vdf-relationships", [])):
            kind, target, key = rel["predicate"], rel["target"], rel["evidence"]
            identity = [route, kind, target]
            if kind not in predicates or target not in reader["nodes"] or key not in sources or tuple(identity) in seen:
                raise ValueError(f"Invalid relationship on {route}: {identity}, evidence {key}")
            seen.add(tuple(identity))
            evidence = sources[key]
            predicate = NAMESPACE + kind
            entity.setdefault(predicate, []).append({"@id": record_iri(target)})
            label, inverse = predicates[kind]
            assertion_id = NAMESPACE + "assertion:" + digest(json_bytes(identity))
            row = {"id": assertion_id, "source": route, "target": target,
                   "source_route": route, "target_route": target,
                   "source_iri": subject, "target_iri": record_iri(target), "predicate": predicate,
                   "label": label, "inverse_label": inverse, "kind": label,
                   "assertion_status": "normalized", "assertion_scope": "real-world",
                   "authority": {"class": "derived", "label": "Independent OKF producer", "source": evidence["resource"]},
                   "derivation": NAMESPACE + "method:source-mapping", "observed_at": profile["observed_at"],
                   "evidence": [{"@id": assertion_id + ":evidence", "retrieved_at": profile["observed_at"],
                                 "type": "SourceLocator", "url": evidence["resource"], "label": evidence["author"],
                                 "source_artifact": route, "source_field": f"x-vdf-relationships[{index}]",
                                 "source_value_sha256": digest(json_bytes([rel, evidence])),
                                 "source_value_hash_canonicalization": "Sorted, indented UTF-8 JSON array with trailing line feed."}],
                   "rights": {"source": evidence["resource"], "assertion": "Independent mapping. Publisher terms apply to cited material."}}
            assertion = semantic_assertion(row)
            validator.validate(assertion)
            graph.append(assertion)
            relationships.append(row)
    if not relationships:
        raise ValueError("The profile requires at least one evidence-bearing relationship")
    document = {"@context": context, "@id": profile["id"], "title": "Vulnerabilities Data Standard evidence bundle",
                "okf_version": "0.3", "@graph": graph}
    yaml_ld = render_yaml_ld(document)
    materialised = materialize_yaml_ld(yaml_ld)
    if materialised.document != document:
        raise ValueError("YAML-LD round trip changed the graph")
    nquads = normalize_json_ld(json.loads(materialised.json_ld))
    dataset = Dataset().parse(data=nquads.decode(), format="nquads")
    direct = {(s, p, o) for kind in predicates for s, p, o, _ in dataset.quads((None, URIRef(NAMESPACE + kind), None, None))}
    expected = set()
    for row in relationships:
        triple = tuple(URIRef(row[k]) for k in ("source_iri", "predicate", "target_iri"))
        expected.add(triple)
        stmt = URIRef(row["id"])
        for p, o in zip((RDF.type, RDF.subject, RDF.predicate, RDF.object), (RDF.Statement, *triple)):
            if not any(dataset.quads((stmt, p, o, None))):
                raise ValueError(f"Missing RDF statement evidence on {stmt}")
    if expected != direct:
        raise ValueError("RDF direct relationships differ from the runtime index")
    pairs = {(r["source"], r["target"]) for r in relationships}
    reader["meta"]["learning_presentation"] = {
        "schema": "okf-learning-presentation.v1",
        "title": reader["meta"]["title"],
        "introduction": "Explore the alpha taxonomy, the SAVVI models and their sources.",
        "start_route": "walkthrough.md",
        "facets": [{"key": "source_family", "label": "Source family"},
                   {"key": "evidence_role", "label": "Evidence role"}],
        "groups": [{"title": "Explore the evidence", "description": "",
                    "routes": ["walkthrough.md", "taxonomy.md", "models.md", "historical-savvi.md"]}],
    }
    reader.update(bundle_id="okf-vdf", version=profile["version"], snapshot=receipt["source_inventory_sha256"],
                  edges=relationships + [e for e in reader["edges"] if (e["source"], e["target"]) not in pairs])
    files = {"okf-bundle.yamlld": yaml_ld.encode(), "okf-bundle.jsonld": materialised.json_ld.encode(),
             "okf-bundle.json": json_bytes(reader), "okf-relationships.json": json_bytes(relationships),
             "core-source-check.json": json_bytes(receipt), "okf-bundle.nq": nquads}
    manifest = {"schema": "vdf-evidence-manifest.v1", "okf_version": "0.3", "profile": profile["id"],
                "version": profile["version"], "producer": {"name": "okf-vdf", "version": profile["version"]},
                "snapshot": reader["snapshot"], "explorer_revision": revision,
                "concepts": len(reader["nodes"]), "assertions": len(relationships), "distinct_source_urls": len(source_urls),
                "rdf_sha256": digest(nquads), "artifacts": [{"path": name, "bytes": len(content), "sha256": digest(content)}
                                                  for name, content in sorted(files.items())]}
    files["manifest.json"] = json_bytes(manifest)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--explorer", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=ROOT / "source")
    parser.add_argument("--output", type=Path, default=ROOT / "generated")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = build(args.explorer.resolve(), args.source)
    if args.check:
        actual = {p.relative_to(args.output).as_posix(): p.read_bytes() for p in args.output.rglob("*") if p.is_file()}
        if files != actual:
            raise SystemExit("Generated bundle differs. Rebuild it from the authored Markdown.")
    else:
        args.output.mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            path = args.output / name
            path.write_bytes(content)
    print(files["manifest.json"].decode())


if __name__ == "__main__":
    main()
