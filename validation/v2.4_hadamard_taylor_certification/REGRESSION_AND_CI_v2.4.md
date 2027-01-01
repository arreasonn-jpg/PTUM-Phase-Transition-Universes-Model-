# PTUM v2.4 — regression and CI

Generated 2026-12-26T00:14:29Z at commit `5d280e835784b92436505cabaa14d5d136a11d96`.

## Local suite

| item | value |
| --- | --- |
| tests collected | 590 |
| passed | 589 |
| skipped | 1 |
| failed | 0 |
| v2.4 tests | 17 |

The test count is bookkeeping. It is not a source of maturity credit and it is not evidence
for any physical statement; see §10 of the report.

## Integrity of the sealed packages

| package | manifest | files checked | mismatches | untouched |
| --- | --- | --- | --- | --- |
| v2.1 | present=True | 36 | 0 | True |
| v2.2 | present=True | 16 | 0 | True |
| v2.3 | present=True | 10 | 0 | True |

Byte-for-byte verification of every previous manifest: **all three untouched**.

- v2.2 manifest digest: `8680509ecdcd1c017b7c33d0742d9d10b2267b31217fac974988cc111739f376`
- v2.3 manifest digest: `9231e299d48ef5febbb437c13bdd1eb118105a06cd80ba8f3c31c84022d7331b`

## CI

The workflow runs the full suite on push. The run id for this commit is recorded in the pull
request and in the session log; nothing in this package is called sealed before that run
finishes green. PR #37 remains a draft and PR #36 remains open and unmerged.

