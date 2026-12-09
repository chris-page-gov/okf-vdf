"""Verify the checked-in VDF candidate with the producer and pinned Explorer tools."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--explorer", type=Path, required=True)
    args = parser.parse_args()
    explorer = args.explorer.resolve()
    manifest = read("generated/manifest.json")
    consumer = read("research/consumer-lock.json")["consumer"]
    if consumer["commit"] != manifest["explorer_revision"] or sha256((explorer / consumer["pnpm_lock_path"]).read_bytes()).hexdigest() != consumer["pnpm_lock_sha256"]:
        raise ValueError("The producer and consumer locks disagree")
    checks = [
        [ROOT / "scripts/build_bundle.py", "--explorer", explorer, "--check"],
        [ROOT / "scripts/check_walkthrough.py"],
        [explorer / "scripts/check_domain_profile.py", "research/domain-profile.yaml", "--equivalent", "research/domain-profile.json", "--repository-root", ROOT],
        [explorer / "scripts/check_foundry_facets.py", "research/domain-profile.json", "--bundle", "generated/okf-bundle.json"],
        [explorer / "scripts/okf_repository_bootstrap.py", ROOT, "--check-adoption", "--adopt-existing", "--with-tracking"],
        [explorer / "scripts/reconcile_okf_repositories.py", "--repo", ROOT, "--strict"],
        [explorer / "scripts/check_release_evidence_compatibility.py", "--profile", "profiles/compatibility.json", "--schema-dir", "profiles", "--manifest", "generated/manifest.json", "--scan-dir", "generated"],
    ]
    for cmd in checks:
        subprocess.run([sys.executable, *cmd], cwd=ROOT, check=True)
    Draft202012Validator(read("profiles/manifest.schema.json")).validate(manifest)
    full = read("research/full-graph-check.json")
    inputs = full["inputs"]
    dataset = full["dataset"]
    if inputs["local_okf_bundle"]["sha256"] != manifest["rdf_sha256"]:
        raise ValueError("Full graph receipt refers to a different OKF graph")
    inventory = ROOT / "research/model-downloads.json"
    if inputs["model_download_inventory"]["sha256"] != sha256(inventory.read_bytes()).hexdigest():
        raise ValueError("Full graph receipt refers to a different publisher inventory")
    for group in read("research/model-downloads.json"):
        turtle = next(file for file in group["files"] if file["path"].endswith(".ttl"))
        observed = inputs["publisher_turtle"][group["model"]]
        if (observed["url"], observed["input_sha256"], observed["bytes"]) != (turtle["url"], turtle["sha256"], turtle["bytes"]):
            raise ValueError("Full graph receipt differs from the pinned publisher source")
    if (dataset["graphs_before_yaml_ld_replay"] != dataset["graphs_after_yaml_ld_replay"]
            or dataset["canonical_dataset_identity_before_sha256"] != dataset["canonical_dataset_identity_after_sha256"]):
        raise ValueError("Full graph receipt records different RDF before and after replay")
    runtime = read("generated/okf-bundle.json")
    register_rows = read("research/source-register.json")
    registry = {r["id"]: r for r in register_rows}
    if len(registry) != len(register_rows):
        raise ValueError("The source register contains repeated identifiers")
    for route, node in runtime["nodes"].items():
        for ref in node["frontmatter"]["sources"]:
            entry = registry[ref["id"]]
            if (entry["url"], entry["publisher"]) != (ref["resource"], ref["author"]):
                raise ValueError(f"Source metadata differs on {route}")
    for line in (ROOT / "research/handoff.sha256").read_text().splitlines():
        digest, name = line.split(maxsplit=1)
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Handoff digest differs for {name}")
    print(f"Verified {manifest['concepts']} concepts and {manifest['assertions']} evidence-bearing relationships.")


if __name__ == "__main__":
    main()
