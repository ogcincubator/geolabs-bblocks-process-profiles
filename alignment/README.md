# Alignment of the GeoLabs activity types with OSPD

This fork of `GeoLabs/bblocks-process-profiles` is a **downstream (implementer) register** of the
OSPD activity types (`ogcincubator/ospd-activity-types`), a demonstrator of a real-world architecture:

```
RIM (model) > generic activity types (ATR, parked) > ospd (project/domain types) > implementer types (GeoLabs)
```

The namespace `https://w3id.org/ogc/ospd/geolabs/` is used as if GeoLabs controlled it. It is a
pretence for the demonstrator, not a claim of ownership. This is the only register of the
two GeoLabs repositories that defines activity types and pushes them to the OSPD Fuseki
(`bblocks-generic-profiles` is not forked: it would only change references).

## What this fork does

1. **Remaps the generic activity types to the OSPD ones.** The 52 activity types of
   `bblocks-generic-profiles` are not defined here: every reference to
   `https://w3id.org/geolabs/ospd/generic-profiles/activity-type/<slug>` is rewritten to the OSPD
   IRI (`alignment.csv`, column `ospd_iri`). That includes the two family parents,
   `terrain-derivative` (now `GA030`) and `band-algebra` (now `GA008`), which are only ever used as
   parents of other generics, never as the type of a process.
2. **Defines the 58 process types** in the namespace `https://w3id.org/ogc/ospd/geolabs/activity-type/`
   as `<group>-<slug>` (e.g. `sqlmm-contains`), in one concept scheme (`.../activity-type/scheme`)
   and one `dcat:Catalog` (`.../catalog`). They are in
   `_sources/geolabs-activity-types/data.ttl`, which is written by
   `scripts/make_geolabs_activity_types.py` from each `examples/process-type.json`, and are
   pushed to the OSPD Fuseki (`sparql:` in `bblocks-config.yaml`) for Prez.
3. **Relates each process type to its OSPD parent**: `rdfs:subClassOf` (where the process implements a
   Implementation Profile) and `skos:broadMatch` (always: the OSPD types are in another concept scheme).
   `skos:broader` is not used: the shapes of this register forbid it on a process type. Parents of
   the 15 CWL processes attached to no profile come from `process-types.csv` (`proposed_parent`), taken
   from the OSPD types they replaced before the restructure of 2026-11-26.
4. **Records the old IRIs** of each process type (`geolabs.github.io/.../def/process-type/...` and
   `w3id.org/geolabs/ospd/process-profiles/process-type/...`) with `dcterms:replaces`. They are not
   defined anywhere. The legacy `sameAs` in the JSON-LD entries is left as GeoLabs wrote it.
5. **Imports `ospd-activity-types`** instead of the archived `activity-type-register`, and
   the shapes of `process-type` now accept an OSPD activity type as parent.

## Principle: downstream references upstream, never the reverse

In `ospd-activity-types` the `dcterms:replaces`, `skos:exactMatch` and `skos:closeMatch` statements
that pointed at `w3id.org/geolabs/...` IRIs (50 + 14 + 2 triples) were **removed** (commit `b60351b`).
The targets never resolved, and `replaces` implied the wrong relationship. They are recoverable from
that diff, and the rows of `alignment.csv` list where each one was (`removed_from_ospd`).

## Two alternatives for the 50 aligned generic types

**A. Remap (done here).** Do not define them; point every reference to the OSPD IRI.

**B. Define them under `/geolabs/`** (`proposed_geolabs_iri` in `alignment.csv`), each bound to its
OSPD type with `skos:closeMatch` (same level) or `skos:broadMatch`, as `relation_if_pivot` proposes. This
is what to do if the OSPD editor prefers GeoLabs to carry its own definitions.

### Pivoting from A to B

All the data is in the CSVs: (1) write a Turtle definition per row of `alignment.csv` (label, definition
and parent from the GeoLabs JSON-LD in `bblocks-generic-profiles`, plus the relation to `ospd_iri`) in a
new block next to `geolabs-activity-types`; (2) rewrite the references from `ospd_iri` to
`proposed_geolabs_iri`: point the `ospd_iri` column that `scripts/generate.py` reads
(`alignment/alignment.csv`) at the new IRIs and redo the replacement over `_sources` (`scripts/rewrite_iris.py` shows how it was done for A);
(3) record the previous IRIs with `dcterms:replaces`, as for the process types. No other data is needed.

## Reference check performed before the remap

The relations in `alignment.csv` come from comparing the definition, label and parent of each GeoLabs
type with the OSPD type that carried `dcterms:replaces` to it: 46 exact matches, 3 close, 1 broad (the
two parent-level concepts have `skos:closeMatch` to `GA008`/`GA030`). The non-exact ones lose a small
nuance when remapped: `catalogue-search` (GeoLabs narrower), `geometry-construction` ("or a spacing" in
OSPD), `spatial-model-conversion` (OSPD adds 3D solids), `raster-band-math` (the GeoLabs definition is the
OSPD `raster-band-math-multiband` one).

## Open points

- `raster-band-math` and `raster-band-math-multiband` overlap in GeoLabs' definitions (question for GeoLabs).
- The `<group>-<slug>` form of the process type IRIs is a proposal.
- `scripts/generate.py` was patched (namespace, parents, enum, `ospd_at()`), but **not re-run**: it needs
  the sibling checkouts and the workflow runs. The files in `_sources` were rewritten by regex from the
  same mapping, so a regeneration should give the same IRIs. Compare before trusting it.
- `activity-type-parents.ttl` (a data resource of the `process-type` block) holds the GeoLabs entity
  types of each parent, now keyed by OSPD IRI, for the shape that compares entity types. With
  `resources.data: true`, it is also pushed to the Fuseki, in its own graph.
- Block ids keep the prefix `ospd.process-profiles.` of the upstream register.
- **History of the entries.** The register actions of each process type keep GeoLabs' own text. The action `identifier-2026-11-17` therefore still describes the move from `geolabs.github.io/...` to the earlier `w3id.org/geolabs/ospd/process-profiles/process-type/...` IRI. The later move to the OSPD geolabs namespace (2026-11-27) is not recorded as an action: it is in the git history, with the old IRIs in `process-types.csv` and, in the data, `dcterms:replaces`.

## Files

| File | Content |
|---|---|
| `alignment.csv` | 52 generic activity types: old IRIs, OSPD IRI, decision, proposed `/geolabs/` IRI for alternative B, relation, evidence |
| `process-types.csv` | 58 process types: old IRIs, new IRI, label, definition, parent in OSPD |
