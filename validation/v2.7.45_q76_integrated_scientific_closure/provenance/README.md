# Workstream E — Evidence chain, independence, provenance

Engine: `../engines/ptum_q76_provenance.py`

| file | content |
|---|---|
| `../evidence/Q76_E1_CLAIM_INVENTORY.json` | 14 curated core claims + 319 extracted report lines |
| `../evidence/Q76_E2_INDEPENDENCE.json` | I0..I4 classes, shared artefacts, cross-imports |
| `../evidence/Q76_E3_HISTORICAL_VS_RECOVERY.json` | per-file state of Q73/Q74/Q75 evidence |
| `../evidence/Q76_E4_CHAIN_GRAPH.json` | 56-node chain graph |
| `../evidence/Q76_E5_REPRODUCIBILITY.json` | SHA256 of every evidence file, determinism, no RNG |
| `../SHA256SUMS` | the package manifest: 52 files, 52 OK |
| `../manifests/Q76_MANIFEST.json` | machine-readable manifest, agrees with SHA256SUMS |

## Per-file provenance classes

`ORIGINAL_BYTE_IDENTICAL` · `RECOVERED_BYTE_IDENTICAL` · `RECONSTRUCTED` ·
`REGENERATED` · `MISSING` · `UNVERIFIABLE`

The Q73/Q74 JSON evidence files are **MISSING** (snapshot truncation; `.gitignore`
line 40 is `*.json`).  Nothing was overwritten; the manifests still state the
original digests and the missing files are reported as missing.
