# Kanıt Envanteri — Faz 0E23 Dosyası (Faz0I yeniden doğrulaması, 2026-12-23 11:24 UTC)

**Sonuç:23/23 PRESENT ve hash-doğrulandı (güncel doğrulanmış sonuç).** Bilinen özgün hash'lere sahip16 dosyanın tamamı birebir eşit;7 dosyanın hash'i ilk kez bu envantere kaydedildi (önceki batch-1 kayıtlarıyla tutarlı). Kaynak: worktree `sha256sum`, HEAD `55668f07…`.

Durum sözlüğü: `LEGACY_WORKTREE_PRESENT` / `CANONICAL_PRESENT` (ref `13eb089`) / `BYTE_EQUAL` (iki uç eşit) / `BYTE_DIFFERENT` / `MISSING` / `RECONSTRUCTED` / `UNRESOLVED`.

| # | Dosya (worktree yolu) | SHA256 (tam) | Boyut | Worktree | Kanonik `13eb089` | Durum |
|---|---|---|---|---|---|---|
| 1 | `FINAL_SUMMARY.md` | `b4d2468aa2830f69da05248f30f6bad97e6a9485db9e3a69399913f09b804f6c` | 10.648 | VAR | VAR (aynı hash) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 2 | `PTUM_10_OF_10_ACCEPTANCE.md` | `56be3754839d75b93eeaab5c8b69aafc80f2af9fadc046d63ec35cba84010a8b` | 263.386 | VAR | VAR (`290a5afe…`) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_DIFFERENT** (21 satır) |
| 3 | `PTUM_CLAIM_BOUNDARY.md` | `187f5557776cbd38e73e5884110f832cad214a994a0e6e0a77d67cb061e3c723` | 158.516 | VAR | VAR (`76bb27c8…`) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_DIFFERENT** (11 satır) |
| 4 | `PTUM_GATE5_3D_NETWORK_EXPERIMENT_PLAN_2026-12-18.md` | `d22e82f77f8f1edaa75e54e8a61792b274272f5eb7faae7b9f405ad90c19de3c` | 11.979 | VAR | VAR (`2b734ee0…`) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_DIFFERENT** (141 satır) |
| 5 | `ptum_bias_scan.py` | `4a74b7e2647c733c1153c6241dab6d5fdc34dbc587e8ec28518b6a3e676cdfb6` | 10.535 | VAR | (kontrol edilmedi — worktree kanıtı esas) | LEGACY_WORKTREE_PRESENT |
| 6 | `ptum_domain_wall_bias.py` | `130a6911482a7dbd5a8c656dbb0b2e3e362a663fe8efc77898e4ca2b19e1dc6e` | 4.264 | VAR | — | LEGACY_WORKTREE_PRESENT |
| 7 | `ptum_explicit_breaking.py` | `c0019f7c857ee6b89b7c2606f116c958da14ec343c2c879043dc9c27c2518ccd` | 17.485 | VAR | — | LEGACY_WORKTREE_PRESENT |
| 8 | `ptum_gate5_closure.py` | `e18143005c84accb54a3fa12926e276a3f344ba9b568efe7525a9a3e57f5d640` | 21.025 | VAR | — | LEGACY_WORKTREE_PRESENT |
| 9 | `ptum_gate5_consistency_audit.py` | `f7b5f8620b823e24f7409e78cd7529e4772a0d65738bc25e18921c4d47b20e94` | 18.039 | VAR | — | LEGACY_WORKTREE_PRESENT |
| 10 | `ptum_gate5_kz_stage1.py` | `b6b57572343732e987983e0ac55b37ce994c88de2dc76b16bcdd48603c65f019` | 40.488 | VAR | VAR (`67cc59bb…`) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_DIFFERENT** (15 satır) |
| 11 | `reports/PTUM_EPSILON_TO_DELTA_V_CONVERSION_CHECK_2026-12-18.md` | `05431001e89fd17641583320a3c830d95b9059e87e0f7a45982b304d4d5a004f` | 5.320 | VAR | — | LEGACY_WORKTREE_PRESENT |
| 12 | `reports/PTUM_GATE5_KZ_STAGE1_2026-12-18.md` | `358c899ddf13bd324e7a6e41722c68e5a3adc613d0d71e56d70e0556f6c55f59` | 9.077 | VAR | VAR (aynı hash) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 13 | `reports/SHA256SUMS_2026-12-18.txt` (LOCAL) | `f1132881623e18cdaa3f5921a77e0bed61823c988c6b4bd41343bb4b873e3885` | 3.100 | VAR | VAR (farklı belge: `138567ea…`) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_DIFFERENT** (29 vs213 hash satırı — karşılaştırma §manifests) |
| 14 | `reports/kz_stage1/quench_start_1p10.npz` | `4680c0d3601ca0a0a5f7e11805ffccbd1938b8a36a48dd3657e2a0ba9138e780` | 1.107.923 | VAR | VAR (manifest+ağaç) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 15 | `reports/kz_stage1/quench_velocity_-0p1.npz` | `7d2e10b4402bb91ab8483a1669cb1b234aed5633cb3a20c3a6aa4c84db8e1527` | 1.099.873 | VAR | VAR | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 16 | `reports/kz_stage1/resolution_N12.npz` | `ca9e26d79295c6e8487875868caf5a43172927a89ff38db8b6bf97edd26edf97` | 1.104.434 | VAR | VAR | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 17 | `reports/kz_stage1/resolution_N16.npz` | `3c9ebd5ca721375f969405adfef63f2db637f216ddb10f32d0a4c84bd35f602c` | 2.596.026 | VAR | VAR | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 18 | `reports/kz_stage1/resolution_N8.npz` | `1ac3947b1bc9e7dc5081216a5552873633f80c78b0cd7eef70edcafa78d69170` | 333.314 | VAR | VAR | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 19 | `reports/kz_stage1/seed_12.npz` | `d2778375bf4b8c2779762d72d1f86f045e58a9ae945aa874ebc6e2111766154a` | 1.099.406 | VAR | VAR | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 20 | `reports/kz_stage1/seed_13.npz` | `5fff52f5993ef28168bf9437debca1d81dfa23eaf40bfd5030c60cf430ee58f7` | 1.101.080 | VAR | VAR | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_EQUAL** |
| 21 | `reports/ptum_gate5_consistency_audit.json` | `3faca1f4cd50a9d90478522abc462c14687318f548df6240113f0e7c4ff6fb58` | 6.243 | VAR | — | LEGACY_WORKTREE_PRESENT |
| 22 | `tests/test_ptum_gate5_consistency_audit.py` | `349f350448fc59399eec2438f258a1726e5415487727b083dfb93f4c56e595b5` | 13.078 | VAR | — | LEGACY_WORKTREE_PRESENT |
| 23 | `tests/test_ptum_gate5_kz_stage1.py` | `5883cb65d66cf0e6c3a56f3f8ca77720e603dc244f370f714440bbfbc44ffc0c` | 11.356 | VAR | VAR (`29053782…`) | LEGACY_WORKTREE_PRESENT + CANONICAL_PRESENT + **BYTE_DIFFERENT** (92 satır) |

**Notlar:**
- Faz0E'deki23/23 hash eşleşmesi **bugün yeniden doğrulandı** → güncel doğrulanmış sonuç olarak kullanılabilir.
- `RECONSTRUCTED` etiketi bu23 dosyanın HİÇBİRİNE uygulanmaz (hepsi özgün worktree kanıtı); işaret yalnız Faz0G.3 rapor zincirine uygulanandır (§RECONSTRUCTED_FILES.md).
- `UNRESOLVED` = NPZ/JSON **üretici sürümü** (içerik kimliği değil — bkz. lineage matrisi).
- Arşiv kopyaları: `legacy_evidence/` altında birebir (kaynak-hedef hash eşitliği41/41 doğrulandı).
- **Faz0I tamamlama notu:** tabloda kanonik-"—" olan8 satır (#5–#9, #11, #21, #22) için de kanonik uç ayrıca ölçüldü → **8/8 CANONICAL_PRESENT + BYTE_EQUAL** (gh contents @13eb089). Böylece23/23 CANONICAL_PRESENT:17 BYTE_EQUAL +6 BYTE_DIFFERENT (ACCEPTANCE/CB/plan/kz/test/LOCAL-manifest).
