"""Replay the worked question against the released RDF graph and its source locators."""

from pathlib import Path
import sys

from rdflib import Dataset, Namespace, RDF, URIRef
from rdflib.namespace import PROV

VDF = Namespace("urn:okf:vdf:")
RECORD = Namespace("urn:okf:vdf:record:")


def verify(path):
    dataset = Dataset().parse(path, format="nquads")
    graph = dataset.graph(VDF["profile:v1"])
    u16, u18, u21 = (RECORD[f"factors/under-{age}"] for age in (16, 18, 21))
    expected = [
        (u16, VDF.extendsFactor, u18),
        (u18, VDF.extendsFactor, u21),
        (u16, VDF.inCategory, RECORD["categories/age"]),
        (RECORD.walkthrough, VDF.illustrates, RECORD["phases/assess"]),
    ]
    for subject, predicate, target in expected:
        if (subject, predicate, target) not in graph:
            raise ValueError(f"Missing published relationship: {subject} {predicate} {target}")
        statements = {s for s in graph.subjects(RDF.subject, subject)
                      if (s, RDF.predicate, predicate) in graph and (s, RDF.object, target) in graph}
        if len(statements) != 1 or not any(graph.objects(subject, PROV.wasDerivedFrom)):
            raise ValueError(f"Missing evidence for {subject} {predicate} {target}")
    workbook = next((o for o in graph.objects(u16, PROV.wasDerivedFrom)
                     if isinstance(o, URIRef) and str(o).endswith(".ods")), None)
    if not workbook or (u21, VDF.extendsFactor, u16) in graph or list(graph.objects(RECORD["factors/oxygen-concentrator"], VDF.extendsFactor)):
        raise ValueError("The published workbook provenance or the negative controls failed")
    print("Verified Under 16 → Under 18 → Under 21, Age, Assess, workbook provenance and both negative controls.")


if __name__ == "__main__":
    verify(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "generated/okf-bundle.nq")
