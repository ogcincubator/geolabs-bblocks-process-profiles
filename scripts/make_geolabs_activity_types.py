#!/usr/bin/env python3
"""Writes _sources/geolabs-activity-types/data.ttl: the GeoLabs catalog, its concept scheme and the
process types (one skos:Concept / acttype:ActivityType per _sources/*/*/examples/process-type.json),
for loading into the OSPD Prez/Fuseki. Each type is related to its OSPD parent with
skos:broadMatch (a different concept scheme; process types carry no skos:broader, see
_sources/process-type/shapes.shacl) and with rdfs:subClassOf. Legacy IRIs go in dcterms:replaces.
Run from the repository root; reads only the entries, so it can be re-run after generate.py."""
import csv, glob, json, re
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import DCTERMS, SKOS, XSD

ROOT = Path(__file__).resolve().parent.parent
NS = "https://w3id.org/ogc/ospd/geolabs/"
ACT = Namespace("https://w3id.org/ogc/rim/activity-type/")
RIM = Namespace("https://w3id.org/ogc/rim/")
DCAT = Namespace("http://www.w3.org/ns/dcat#")
OSPD_CATALOG = URIRef("https://w3id.org/ogc/ospd/catalog")
CATALOG, SCHEME = URIRef(NS + "catalog"), URIRef(NS + "activity-type/scheme")
GEOLABS_LEGACY = re.compile(r"/def/process-type/")

g = Graph()
for p, n in (("acttype", ACT), ("dcat", DCAT), ("dcterms", DCTERMS), ("rim", RIM), ("rdfs", RDFS), ("skos", SKOS),
             ("xsd", XSD), ("geolabs", Namespace(NS + "activity-type/")),
             ("ospd", Namespace("https://w3id.org/ogc/ospd/activity-type/"))):
    g.bind(p, n)

g.add((CATALOG, RDF.type, DCAT.Catalog))
g.add((CATALOG, DCTERMS.title, Literal("GeoLabs activity types", lang="en")))
g.add((CATALOG, DCTERMS.description, Literal(
    "The activity types of the GeoLabs process profiles: one type per deployed process, each specialising an OSPD activity type. "
    "A downstream (implementer) register of the OSPD activity types; the namespace is used here as if GeoLabs controlled it.", lang="en")))
g.add((CATALOG, DCTERMS.hasPart, SCHEME))
g.add((CATALOG, DCTERMS.isPartOf, OSPD_CATALOG))
g.add((SCHEME, RDF.type, SKOS.ConceptScheme))
g.add((SCHEME, DCTERMS.title, Literal("GeoLabs process types", lang="en")))
g.add((SCHEME, DCTERMS.description, Literal(
    "Activity types of the deployed processes of the OSPD 2026 reference workflows (W1 Algae Bloom, W2 KindGrove, W3 Water Bodies) "
    "and of the Geonovum testbed (SQL/MM, raster, terrain, point cloud, vector).", lang="en")))

# Parent proposed for the process types that are attached to no Implementation Profile (their entry
# specialises acttype:ActivityType only): alignment/process-types.csv, from the OSPD types they replaced.
PROPOSED = {f"{NS}activity-type/{r['group']}-{r['slug']}": r["proposed_parent"]
            for r in csv.DictReader(open(ROOT / "alignment/process-types.csv", newline=""))}

n = 0
for f in sorted(glob.glob(str(ROOT / "_sources/*/*/examples/process-type.json"))):
    e = json.loads(Path(f).read_text())
    s = URIRef(e["id"])
    n += 1
    for t in (SKOS.Concept, ACT.ActivityType):
        g.add((s, RDF.type, t))
    g.add((s, SKOS.prefLabel, Literal(e["prefLabel"], lang="en")))
    g.add((s, SKOS.definition, Literal(e["definition"], lang="en")))
    parent = URIRef(e["subClassOf"])
    if e["subClassOf"] != str(ACT.ActivityType):
        g.add((s, SKOS.broadMatch, parent))
    else:
        for p in filter(None, (x.strip() for x in PROPOSED.get(e["id"], "").split("|"))):
            g.add((s, SKOS.broadMatch, URIRef(p)))
    g.add((s, RDFS.subClassOf, parent))
    g.add((s, SKOS.inScheme, SCHEME))
    g.add((s, SKOS.topConceptOf, SCHEME))
    g.add((SCHEME, SKOS.hasTopConcept, s))
    for k in ("usedEntityType", "generatedEntityType"):
        for v in ([e[k]] if isinstance(e.get(k), str) else e.get(k) or []):
            g.add((s, ACT[k], URIRef(v)))
    legacy = e.get("sameAs")
    if legacy:
        g.add((s, DCTERMS.replaces, URIRef(legacy)))
        g.add((s, DCTERMS.replaces, URIRef(re.sub(r".*/def/process-type/([^/]+)/([^/]+)$",
              r"https://w3id.org/geolabs/ospd/process-profiles/process-type/\1/\2", legacy))))
    g.add((s, RIM.itemClass, URIRef(e["itemClass"])))
    g.add((s, RIM.objectIdentifier, Literal(e["id"], datatype=XSD.anyURI)))
    for k in ("validityStatus", "publicationStatus"):
        g.add((s, RIM[k], RIM[e[k]]))
out = ROOT / "_sources/geolabs-activity-types/data.ttl"
g.serialize(out, format="turtle")
print(n, "process types ->", out.relative_to(ROOT))
