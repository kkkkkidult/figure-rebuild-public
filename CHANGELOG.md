# Changelog

## 0.4.0 — 2026-12-23

- Require a local image and a separate, source-bound reviewed inventory for both command-line entry points. Old unbound input stops instead of silently reusing a previous figure. Pure geometry functions remain unguarded.
- Compare object IDs, reviewed fields, ordered vertices, endpoint IDs, line styles and text runs before producing a plan. Support dashed lines without arrowheads; keep hollow branches distinct.
- Add replacement regression tests. Pillow is required for decoding. No automatic OCR, saved-slide verification or rendering is claimed.

## 0.3.1 — 2026-12-22

- Require saved-output review for direction, path inventory and source text, including scientific baseline formatting and documented original-crop exceptions.
- Treat any failed or unverifiable check as a draft-only result; report visual review separately. These are workflow requirements, not a PPTX inspection script.

## 0.3.0 — 2026-12-22

- Compile reviewed directional paths, segmented curves and hollow arrows into point coordinates.
- Export UTF-16 baseline ranges for native text, with explicit review required on every input. No inference or embedded presentation renderer.
- Add synthetic tests for crossing, reversed paths, invalid geometry, formatting offsets and review gates.

## 0.2.0 — 2026-12-22

- Add offline, uniform pixel-to-point mapping for annotated regions, centered with optional page inset.
- Reject invalid rectangles and duplicate IDs. Test synthetic landscape, portrait and fractional cases.
- Detection, notation, connectors and presentation writing remain outside this module.

## 0.1.0 — 2026-12-22

- Establish the independent document-only prototype for rebuilding research figures as editable PowerPoint.
- Define conservative review rules for low-resolution text, chemical notation, arrows, protected image crops, and delivery reporting.
- Add public project, license, third-party notice, and contribution documentation.
- No OCR, image analysis, or PPTX generation code is included in this release.
