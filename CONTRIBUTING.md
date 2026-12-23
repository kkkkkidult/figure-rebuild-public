# Contributing

Thanks for helping improve this independent prototype.

## Scope

Contributions should improve safe, faithful reconstruction of scientific figures. Do not invent scientific content or weaken explicit review gates for uncertain labels, arrows, charges, or chemical notation.

## Independence and provenance

- Submit only work you have the right to contribute.
- Do not copy code, prose, schemas, tests, or assets from projects unless their license permits the use and required notices are included.
- Describe the origin and license of added dependencies and assets in `THIRD_PARTY_NOTICES.md`.
- Do not submit private figures, user documents, credentials, machine-specific paths, or generated outputs derived from confidential material.
- Prefer newly created synthetic figures for tests. Provide a small expected-result description and explain what each test proves.

## Changes

- Keep the project status and capability claims accurate. Do not claim an automated feature until it exists and has repeatable tests.
- Keep raw OCR, proposed corrections, and confirmed values distinct.
- Preserve conservative behavior when image evidence is ambiguous.
- Explain user-visible behavior, limitations, and any new dependency.

## Validation

Before proposing a change:

1. Run the relevant local checks and report the exact command and result.
2. Include positive and negative cases where practical; test that ambiguous chemical notation is not silently rewritten.
3. Inspect generated PPT output when the change affects rendering. State clearly if the rendered page was not visually inspected.
4. Confirm that the working tree contains no private input files, generated PPTs, secrets, or temporary test output.

## Pull requests

Describe the problem, approach, evidence, known limitations, and any license or attribution changes. A passing test does not by itself prove scientific correctness or visual fidelity.
