# Evaluation artifacts and publication copies

`fixtures/` contains entirely synthetic offline contract examples. `results/`
contains historical IBM outputs and reviews for synthetic scenarios. Some records
are user-provided; others were retrieved through authenticated read-only APIs.
Each review describes its provenance and limits. Rejected outputs remain rejected.
No new inference or model-quality evaluation was performed for publication.

The application recorded-result viewer and backend regression tests depend on
selected `results/` files. Do not ignore or delete the whole directory. New raw
provider telemetry, credential exports and personal captures belong in ignored
`private/` or `.tools/`, not in this published evidence collection.

## Metadata redaction

[publication_manifest.json](publication_manifest.json) labels every historical
file changed for publication, lists its original and published SHA-256 hashes,
and identifies the metadata fields changed. These are publication derivatives,
not byte-for-byte originals. Unmodified originals remain in the original local
checkout, outside this repository's new history.

Changes omit absolute local attachment/capture paths and account-specific
instance/project IDs from metadata. Model requests, model/tool responses,
invocation IDs, source references, review conclusions, agent identity and
acceptance/rejection decisions are preserved. Hash references in affected review
copies are updated to the included published files; the manifest preserves the
original hashes separately. Hashes for private raw telemetry still identify
that private telemetry and do not imply that raw captures are included here.

Published UUIDs for agents, runs and invocations are correlation metadata, not
credentials or reusable authentication. The original architect baseline is
retained. Another IBM account needs its own target UUID and private credentials;
these historical records do not configure or authenticate a new environment.

A schema/source check does not prove source truth, semantic completeness or
client readiness. One API smoke case is not a broad benchmark, and observed
specialist participation is not an accepted consolidated report or readiness score.
