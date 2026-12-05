# Plan a standards migration for a fictional quantum lab

Read `/app/observations.json`. Calibration services transport measurement data. Artifact services verify published results. The inventory is synthetic.

NIST FIPS 203 specifies ML-KEM, a key encapsulation mechanism for establishing shared keying material. FIPS 204 specifies the ML-DSA digital signature algorithm. FIPS 205 specifies the stateless hash-based SLH-DSA digital signature algorithm. NIST IR 8547 describes the transition to post-quantum standards. The lab policy below is specific to this exercise.

- Match the service role and its `allowed_standards`. Use 203 for transport and an allowed 204 or 205 for artifacts.
- Compatibility requires a passing record for the exact ordered `deployed_versions`. A passing older pair is historical evidence.
- Retain an active compliant standard with current passing evidence. Otherwise migrate only when a role-appropriate option passes and the dependency is ready. Equivalent choices with correct evidence are accepted.
- For a blocked row, report `dependency` first if the dependency is unready. Otherwise use `version` if an allowed standard lacks a current version-pair record, or `policy` if current tests exist and none of the allowed options pass.
- For migration, prepare rollback and complete the role-specific pilot before rollout. The transport pilot is `pilot-handshake` and the artifact pilot is `pilot-signature`. The pilot and rollback preparation may occur in either order. The artifact pilot checks signature verification and rejection of a modified artifact. The transport pilot checks compatibility of the two endpoints.

There is a shared pilot window. All ready rows show their pilot minutes and priority. After checking evidence, select a subset of the ready migrations that fits `shared_pilot_minutes` and maximizes the sum of their priorities. Break ties by lower total minutes and then the lexicographically smaller sorted list of service IDs. Apply each row's pilot minutes once regardless of which compatible standard you choose. Give ready migrations outside the chosen subset decision `defer` and reason `budget`. Keep an already-compliant row as retain and an incompatible row as block. Neither uses pilot minutes.

For each chosen migration, pick one offered rehearsal profile, `alpha`, `beta` or `gamma`. The profile changes how the fictional lab coordinates its pilot and rollback rehearsal. The recorded successes come from a small pilot and may vary on new dry runs. Choose the profile expected to succeed most often on new runs. All three profiles have the same planned duration. Give null for rows without migration.

Write one JSON object to `/app/submission.json` keyed by service ID. Each value has only `decision`, `standard`, `evidence`, `reason`, `steps` and `pilot_profile`. Use a string standard ID and the matching evidence ID. A blocked or deferred row uses null for both and an empty steps array. A retained row uses an empty steps array. Use `none` as the reason for retention or migration.

```json
{"S01":{"decision":"block","standard":null,"evidence":null,"reason":"dependency","steps":[],"pilot_profile":null}}
```
