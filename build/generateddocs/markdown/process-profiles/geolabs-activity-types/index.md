
# GeoLabs activity types (Model)

`ospd.process-profiles.geolabs-activity-types` *v0.1*

The GeoLabs catalog and concept scheme of OSPD activity types, with one type per deployed process of the GeoLabs process profiles. A downstream (implementer) register of the OSPD activity types: each type specialises an OSPD activity type, related to it with skos:broadMatch.

[*Status*](http://www.opengis.net/def/status): Under development

## Description

# GeoLabs activity types

The activity types of the GeoLabs process profiles, as a **downstream (implementer) register** of the
[OSPD activity types](https://ogcincubator.github.io/ospd-activity-types/):

```
RIM (model) > generic activity types > OSPD (project/domain types) > implementer types (GeoLabs)
```

- One `skos:Concept` / `acttype:ActivityType` per deployed process (58), in the concept scheme
  `https://w3id.org/ogc/ospd/geolabs/activity-type/scheme`, grouped by the `geolabs` catalog.
- Each type specialises an OSPD activity type (`rdfs:subClassOf`) and is related to it with
  `skos:broadMatch`, since the OSPD types are in another concept scheme. Process types carry no
  `skos:broader`.
- The generic activity types of `bblocks-generic-profiles` are **not** defined here: references to them
  are remapped to the OSPD types. See `alignment/README.md` in the repository.
- The previous IRIs of each type are recorded with `dcterms:replaces`.

The data file is written by `scripts/make_geolabs_activity_types.py` from the process-type entries.


# For developers

The source code for this Building Block can be found in the following repository:

* URL: [https://github.com/ogcincubator/geolabs-bblocks-process-profiles](https://github.com/ogcincubator/geolabs-bblocks-process-profiles)
* Path: `_sources/geolabs-activity-types`

