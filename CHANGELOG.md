# Changelog

PEBP Designer and PEBP Studio. Research use only, not for clinical use. Versions follow [semantic versioning](https://semver.org); before 1.0, a minor version may change design records and outputs.

## 0.1.1

The first release with downloads (0.1.0 was built but never published). Same features as 0.1.0, plus these fixes.

### Fixed

- Printed parts with self-intersecting triangles: the mold counters, working model, device master, chairside assembly and chairside tooling. Booleans now run in double precision, the mold parting surface is sunk 0.05 mm, and every printed part is cleaned before it is written as STL. The bench wire-jig groove is swept in pieces where its bend is tighter than half its section.
- Deep palatal vaults read as clefts. Each 1 mm band now has its own vault reference, capped 2.5 mm above the band's lateral top (project heuristic). Healthy term infants have a palatal depth of 9.2 ± 1.3 mm (Klingel et al. 2017, PLoS One 12:e0182728); the synthetic palate used to have a fixed 6 mm vault.

### Added

- `pebp synth --vault-height` and `--vault-width`, and a regression check that an 11 mm vault reads as a cleft only where there is one.
- `scripts/printability_check.py`, an optional check of 13 printed part types (watertight, manifold, no self-intersections, unchanged after STL reload). It needs the separate palatekit package and is not part of the regular checks.

### Known limits

- A cleft cut right through the synthetic palate (a gap rather than a groove) is not yet read as a cleft or as a scan hole.

## 0.1.0 (draft, superseded by 0.1.1 before publishing)

The first numbered release, and the first with downloads.

### Added

- **Downloads.** PEBP Studio frozen with its own Python for macOS (Apple silicon and Intel) and Windows x64, built by `.github/workflows/release.yml` and smoke-tested on synthetic scans before each release. Install steps in `docs/INSTALL.md`.
- A research-use-only notice on every Studio screen, in the downloads (`RESEARCH_USE_ONLY.txt`) and in `pebp --version`.
- `pebp --version`.
- `scripts/studio_check.py --exe PATH` runs the Studio server checks against a built download.

### Fixed

- Mold tooling STLs (working model, counters, flex counter) that were closed in memory but not after reload, where pieces touch along the shared parting surface. Each file is now written through a 1 µm unpinch, and the mold validation checks the files exactly as written, including the flex counter and the cradle.
- The wire groove is cut as wide as recorded (2 mm); before, it opened about 3 mm wide wherever its depth exceeded half its width.
- On Windows, writing the airway report and other files with Greek letters or arrows failed, because Python defaulted to cp1252. Every text file is now read and written as UTF-8, and the studio reads its build steps' output as UTF-8.
- Device STLs that were closed solids in memory but not after being written and read back. Cutters that lay exactly along a surface (the number dimples and wire groove on the flat faces of the no-cleft extension, and the tissue clip along the fitting surface) left pinched meshes. The cutters now stand 0.05 mm (dimples, groove) or 5 µm (tissue clip) off the surface, and QC checks the STL round trip for every written device.

### Included from the first public code drop

- Scan to design: landmarks, design frame, cleft block-out, base plate, and the published Tübingen standard extension (cleft and no-cleft variants) as the default baton.
- Three try-in prototypes, P1–P3, 2 mm apart; endoscopy fitting form; changes made by deforming the published baton; device registry (P, A, F, C).
- QC against the published Tübingen 2025 rules and the Bioengineering 2022 plate measurement scheme.
- Printed tooling for casting the final plate in cold-cure PMMA with its safety wire: four-piece mold, cradle, wire jig and demold simulation.
- A modular try-in kit, a two-visit chairside route and a per-patient catalog of modular versions (research routes, untested).
- PEBP Studio, the six-step clinician UI that runs on 127.0.0.1 only.
