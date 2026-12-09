#!/usr/bin/env python3
"""Materialise and verify the VDF source dataset as local YAML-LD.

The combined graph is written to a delivery path outside this repository. The
repository receipt contains hashes, graph identifiers and counts only.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

from rdflib import BNode, Dataset, Graph, URIRef
from rdflib.compare import isomorphic, to_canonical_graph
from rdflib.term import Identifier
from ruamel.yaml import YAML


ROOT = Path(__file__).resolve().parents[1]
DOWNLOADS = ROOT / "research" / "model-downloads.json"
LOCAL_NQUADS = ROOT / "generated" / "okf-bundle.nq"
LOCAL_YAML_LD = ROOT / "generated" / "okf-bundle.yamlld"
RECEIPT = ROOT / "research" / "full-graph-check.json"
DEFAULT_OUTPUT = ROOT.parent / "okf-vdf-full-graph.yamlld"
EXPLORER_COMMIT = "5d8fc2e397ec6ed08692c3bc6294e92d731b0b4b"
GRAPH_IDS = {
    "concept": URIRef("urn:okf:vdf:publisher:concept:1.0.2"),
    "logical": URIRef("urn:okf:vdf:publisher:logical:1.0.2"),
}
RECEIPT_SCHEMA = "okf-vdf-full-graph-check.v1"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                   separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def model_inputs() -> dict[str, dict[str, Any]]:
    entries = json.loads(DOWNLOADS.read_text(encoding="utf-8"))
    result: dict[str, dict[str, Any]] = {}
    for model in entries:
        name = model.get("model")
        matches = [item for item in model.get("files", [])
                   if item.get("path") in {"conceptmodel.ttl", "logicalmodel.ttl"}]
        if name in {"concept", "logical"} and len(matches) == 1:
            result[name] = {**matches[0], "version": "1.0.2", "publisher_route": model["publisher_route"]}
    if set(result) != {"concept", "logical"}:
        raise ValueError("research/model-downloads.json must pin both Turtle inputs")
    return result


def read_input(mode: str, name: str, path: Path | None, metadata: dict[str, Any]) -> bytes:
    if mode == "files":
        if path is None:
            raise ValueError(f"--{name}-turtle is required with --from-files")
        data = path.read_bytes()
    else:
        request = Request(metadata["url"], headers={"User-Agent": "okf-vdf-full-graph/1.0"})
        with urlopen(request, timeout=30) as response:
            if response.status != 200:
                raise ValueError(f"download failed for {name}: HTTP {response.status}")
            data = response.read()
    if len(data) != metadata["bytes"]:
        raise ValueError(f"{name} Turtle byte count differs from pinned inventory")
    if sha256(data) != metadata["sha256"]:
        raise ValueError(f"{name} Turtle SHA-256 differs from pinned inventory")
    return data


def parse_local_bundle(dataset: Dataset, path: Path) -> None:
    if path.suffix.lower() == ".nq":
        dataset.parse(path.as_posix(), format="nquads")
    elif path.suffix.lower() in {".jsonld", ".json"}:
        dataset.parse(path.as_posix(), format="json-ld")
    else:
        raise ValueError("local bundle input must be N-Quads or JSON-LD")


def add_publisher_graph(dataset: Dataset, name: str, data: bytes) -> Graph:
    source = Graph()
    source.parse(data=data.decode("utf-8", errors="strict"), format="turtle")
    target = dataset.graph(GRAPH_IDS[name])
    for triple in source:
        target.add(triple)
    if len(target) != len(source):
        raise ValueError(f"adding {name} graph changed its triple count")
    if not isomorphic(source, target):
        raise ValueError(f"adding {name} graph changed its RDF graph")
    return source


def graph_digest(graph: Graph) -> str:
    canonical = to_canonical_graph(graph)
    lines = sorted(line for line in canonical.serialize(format="nt").splitlines() if line)
    return sha256(("\n".join(lines) + ("\n" if lines else "")).encode("utf-8"))


def graph_inventory(dataset: Dataset) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for graph in dataset.graphs():
        if not len(graph):
            continue
        identifier = str(graph.identifier)
        if identifier == "urn:x-rdflib:default":
            identifier = "@default"
        result[identifier] = {"triple_count": len(graph), "canonical_ntriples_sha256": graph_digest(graph)}
    return dict(sorted(result.items()))


def load_yaml_engine(explorer: Path) -> tuple[Any, dict[str, str]]:
    try:
        commit = subprocess.run(
            ["git", "-C", explorer.as_posix(), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError(f"could not verify Explorer checkout at {explorer}: {exc}") from exc
    if commit != EXPLORER_COMMIT:
        raise ValueError(f"Explorer checkout must be pinned to {EXPLORER_COMMIT}; found {commit}")
    module_path = explorer / "scripts"
    if module_path.as_posix() not in sys.path:
        sys.path.insert(0, module_path.as_posix())
    import okf_semantic  # type: ignore[import-not-found]

    semantic_path = module_path / "okf_semantic.py"
    return okf_semantic, {
        "commit": commit,
        "module_sha256": sha256(semantic_path.read_bytes()),
    }


def canonical_dataset_nquads(dataset: Dataset) -> bytes:
    from pyld import jsonld

    raw = dataset.serialize(format="nquads")
    value = jsonld.normalize(
        raw,
        options={
            "algorithm": "URDNA2015",
            "inputFormat": "application/n-quads",
            "format": "application/n-quads",
        },
    )
    if not isinstance(value, str):
        raise ValueError("URDNA2015 did not return canonical N-Quads")
    return value.encode("utf-8")


def render_dataset(dataset: Dataset, context: dict[str, Any], semantic: Any) -> tuple[str, dict[str, Any]]:
    from pyld import jsonld

    canonical_nquads = canonical_dataset_nquads(dataset)
    expanded = jsonld.from_rdf(canonical_nquads.decode("utf-8"), options={"format": "application/n-quads"})
    document = jsonld.compact(expanded, context, options={"compactArrays": False})
    if not isinstance(document, dict):
        raise ValueError("compact YAML-LD root must be a mapping")
    text = semantic.render_yaml_ld(document)
    materialized = semantic.materialize_yaml_ld(text, source="full-graph.yamlld")
    if materialized.normalized_graph_sha256 != sha256(canonical_nquads):
        raise ValueError("YAML-LD materialisation changed canonical RDF dataset identity")
    return text, {
        "algorithm": "URDNA2015",
        "media_type": "application/n-quads",
        "sha256": sha256(canonical_nquads),
        "statement_count": sum(bool(line) for line in canonical_nquads.decode("utf-8").splitlines()),
    }


def build(args: argparse.Namespace) -> tuple[dict[str, Any], bytes]:
    explorer = args.explorer.resolve()
    semantic, semantic_runtime = load_yaml_engine(explorer)
    pinned = model_inputs()
    publisher_bytes = {
        name: read_input(args.mode, name, getattr(args, f"{name}_turtle"), pinned[name])
        for name in ("concept", "logical")
    }
    dataset = Dataset()
    local_path = args.bundle.resolve()
    local_bytes = local_path.read_bytes()
    parse_local_bundle(dataset, local_path)
    if not len(dataset):
        raise ValueError("local OKF bundle contains no RDF statements")
    local_graphs = graph_inventory(dataset)
    publisher_graphs = {
        name: add_publisher_graph(dataset, name, publisher_bytes[name])
        for name in ("concept", "logical")
    }
    before = graph_inventory(dataset)
    local_yaml = YAML(typ="safe").load(LOCAL_YAML_LD.read_text(encoding="utf-8"))
    context = local_yaml.get("@context")
    if not isinstance(context, dict):
        raise ValueError("generated OKF YAML-LD has no inline @context mapping")
    output_text, identity = render_dataset(dataset, context, semantic)
    output_bytes = output_text.encode("utf-8")
    output_document = semantic.load_yaml_ld_text(output_text, source="full-graph.yamlld")
    replay = semantic.materialize_yaml_ld(output_text, source="full-graph.yamlld")
    if replay.normalized_graph_sha256 != identity["sha256"]:
        raise ValueError("replaying the emitted YAML-LD changed dataset identity")
    replay_dataset = Dataset()
    replay_dataset.parse(data=json.dumps(output_document, ensure_ascii=False), format="json-ld")
    after = graph_inventory(replay_dataset)
    if before != after:
        raise ValueError("per-graph canonical hashes or statement counts changed after YAML-LD replay")
    for identifier, graph in ((str(GRAPH_IDS[name]), graph) for name, graph in publisher_graphs.items()):
        if not isomorphic(graph, replay_dataset.graph(URIRef(identifier))):
            raise ValueError(f"publisher graph is not isomorphic after YAML-LD replay: {identifier}")
    for identifier in before:
        graph_id: Identifier = URIRef(identifier) if identifier != "@default" else replay_dataset.default_graph.identifier
        original_graph = dataset.default_graph if identifier == "@default" else dataset.graph(graph_id)
        replay_graph = replay_dataset.default_graph if identifier == "@default" else replay_dataset.graph(graph_id)
        if not isomorphic(original_graph, replay_graph):
            raise ValueError(f"graph is not isomorphic after YAML-LD replay: {identifier}")

    pyld_version = importlib.metadata.version("PyLD")
    receipt = {
        "schema": RECEIPT_SCHEMA,
        "validation_only": True,
        "content_policy": "No RDF content, labels, descriptions or annotations are stored in this receipt.",
        "runtime": {
            "python": platform.python_version(),
            "rdflib": importlib.metadata.version("rdflib"),
            "pyld": pyld_version,
            "explorer_commit": semantic_runtime["commit"],
            "okf_semantic_sha256": semantic_runtime["module_sha256"],
        },
        "inputs": {
            "local_okf_bundle": {
                "path": local_path.relative_to(ROOT).as_posix() if local_path.is_relative_to(ROOT) else local_path.as_posix(),
                "media_type": "application/n-quads" if local_path.suffix.lower() == ".nq" else "application/ld+json",
                "bytes": len(local_bytes),
                "sha256": sha256(local_bytes),
                "graphs_before_merge": local_graphs,
            },
            "publisher_turtle": {
                name: {
                    "url": pinned[name]["url"],
                    "publisher_route": pinned[name]["publisher_route"],
                    "publisher_sha256": pinned[name]["sha256"],
                    "input_sha256": sha256(publisher_bytes[name]),
                    "bytes": len(publisher_bytes[name]),
                    "named_graph": str(GRAPH_IDS[name]),
                    "triple_count": len(publisher_graphs[name]),
                }
                for name in ("concept", "logical")
            },
            "model_download_inventory": {
                "path": "research/model-downloads.json",
                "sha256": sha256(DOWNLOADS.read_bytes()),
            },
        },
        "dataset": {
            "graph_count": len(before),
            "statement_count": identity["statement_count"],
            "graphs_before_yaml_ld_replay": before,
            "graphs_after_yaml_ld_replay": after,
            "canonical_dataset_identity_before_sha256": identity["sha256"],
            "canonical_dataset_identity_after_sha256": replay.normalized_graph_sha256,
            "output_bytes": len(output_bytes),
            "output_sha256": sha256(output_bytes),
            "per_graph_isomorphism": "passed",
            "canonical_dataset_replay": "passed",
        },
    }
    return receipt, output_bytes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--from-files", action="store_true", help="use local publisher Turtle copies")
    source.add_argument("--fetch", action="store_true", help="fetch pinned Turtle URLs from research/model-downloads.json")
    parser.add_argument("--concept-turtle", type=Path, help="local conceptmodel.ttl copy")
    parser.add_argument("--logical-turtle", type=Path, help="local logicalmodel.ttl copy")
    bundle = parser.add_mutually_exclusive_group()
    bundle.add_argument("--bundle-nquads", type=Path, default=LOCAL_NQUADS)
    bundle.add_argument("--bundle-jsonld", type=Path)
    parser.add_argument("--explorer", type=Path, required=True, help="pinned Explorer checkout containing scripts/okf_semantic.py")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check", action="store_true", help="rebuild in memory and compare output and validation receipt without writing")
    args = parser.parse_args()
    args.mode = "files" if args.from_files else "fetch"
    if args.from_files and (args.concept_turtle is None or args.logical_turtle is None):
        parser.error("--from-files requires --concept-turtle and --logical-turtle")
    if args.bundle_jsonld:
        args.bundle = args.bundle_jsonld
    else:
        args.bundle = args.bundle_nquads
    try:
        output_path = args.output.expanduser().resolve()
        if output_path.is_relative_to(ROOT.resolve()):
            raise ValueError("delivery output must resolve outside the repository working tree")
        args.output = output_path
        receipt, output_bytes = build(args)
        if args.check:
            saved_receipt = json.loads(RECEIPT.read_text(encoding="utf-8"))
            saved_output = args.output.read_bytes()
            if saved_receipt != receipt:
                raise ValueError("recomputed validation receipt differs from research/full-graph-check.json")
            if saved_output != output_bytes:
                raise ValueError("delivery YAML-LD differs from deterministic rebuilt bytes")
            print("full graph check passed: output, publisher hashes, per-graph isomorphism and canonical dataset replay match")
            return 0
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(output_bytes)
        RECEIPT.write_bytes(canonical_json(receipt))
        print(f"wrote delivery YAML-LD: {args.output} ({len(output_bytes)} bytes, sha256 {sha256(output_bytes)})")
        print(f"wrote non-content validation receipt: {RECEIPT.relative_to(ROOT)}")
        return 0
    except Exception as exc:  # noqa: BLE001 - CLI reports a concise actionable failure.
        print(f"full graph materialisation failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
