# Kurtarma Arama Kaydı —8 Özgün Pre-loss JSON + ALL17 + Blob'lar (Faz 0I, 2026-12-23)

Arama kapsamı ve sonuçları. **Kural:** bulunamayan özgün kanıt "kurtarıldı" olarak sunulmaz.

## A. Sekiz özgün pre-loss JSON

**Hash kayıtları (tam, LOCAL manifestten okundu — `reports/SHA256SUMS_2026-12-18.txt`, `f1132881…`):**

| # | Dosya | Özgün (pre-loss) SHA256 | Kurtarma durumu |
|---|---|---|---|
| 1 | `quench_start_1p10.summary.json` | `ebb47610aa2191d25d16d57ecfbeb256193b290b8cf1ef33fb3021018bd2bbd9` | **NOT_FOUND_IN_SEARCHED_SOURCES** (özgün içerik) + **HASH_ONLY** (kayıt) + mevcut = **REGENERATED_CANONICAL** (`9ada298d`) + **LINEAGE_UNRESOLVED** (tarihsel köken) |
| 2 | `quench_velocity_-0p1.summary.json` | `1a969bf2c32cb7b0c359376a6d5e695f3e896451e42bb110f4cbdee738dc562e` | aynı |
| 3 | `resolution_N12.summary.json` | `9b79480947e7f762dd8163ae9bea426ea534a69b3f6093709da7cfa73fbfe8ef` | aynı |
| 4 | `resolution_N16.summary.json` | `d2ba0d8b67580f76490dc2cbf65c05a6a09855480ec7ad6f6a6f218d046b524c` | aynı |
| 5 | `resolution_N8.summary.json` | `c2fa25a0c019563659a59da0991ba55e8bae79c8f7e17b3d5d39fe7171a774fa` | aynı |
| 6 | `seed_12.summary.json` | `0e2999a0f9bb4e5bf837fca1ccfc8ed1111024ce32c74f66253ab3f876584fdd` | aynı |
| 7 | `seed_13.summary.json` | `4b967a4cfaca5f4d42ae268b06c38a9dd6d00deeaa415797b220652021d48951` | aynı |
| 8 | `stage1_pilot_summary.json` | `56e41b616d121514e65d1b61139efae741f6601094cab22b866f5dd90ca524e2` | aynı |

**Aranan kaynaklar ve sonuç:**

| Kaynak | Yöntem | Sonuç |
|---|---|---|
| Git commit geçmişi (tüm35 dal, `git log --all -- path`) |8 path sorgusu | **Yalnız `9ada298d`** (yeniden-üretim); özgün ekleme commiti **YOK**; main'de0 commit |
| Git object DB içerik taraması | `git cat-file --batch-all-objects` → **2261 blob** tamamı sha256 ile pre-loss8'e tarandı | **EŞLEŞME YOK** |
| Ulaşılabilir branch/tag'ler |35 ref + tag (yok) | eşleşme yok |
| CI artifact kayıtları | `actions/artifacts` tüm sayfalar (1153 kayıt) ad-düzeyi | Stage-1/kz/summary adında artifact **YOK** (tüm adlar `ptum-*` bilim iş akışları) |
| Workflow runs |12-02…12-18 penceresi dahil enumerate | özgün JSON'lara ait run/log **YOK** (kz Stage-1 yerel çalıştırması; CI iş akışları G-fazına ait) |
| Çalışma alanı (worktree) | `find` + manifest | JSON dosyaları worktree'de hiç yok (baştan böyle) |
| Repo dışı arşivler | `PTUM_AUDIT_OUTPUT/`, `/tmp/`, silinen Faz0A yedeği (batch-1 kayıtları) | içerik yok |
| Önceki manifest/audit raporları | LOCAL manifest (hash kayıtları ✓), PRE_LOSS manifest (8 JSON satırı İÇERMEZ), kanonik manifest (yeniden-üretim hash'leri) | özgün içerik **yalnız hash düzeyinde** |

**Hüküm:** `ORIGINAL_RECOVERED` = **HİÇBİRİ için geçerli değil.**8/8 = **NOT_FOUND_IN_SEARCHED_SOURCES** + **HASH_ONLY** + **REGENERATED_CANONICAL** + **LINEAGE_UNRESOLVED**. Kanonik JSON'lar özgünlerin byte-eşdeğeri olarak **kabul edilemez**.

## B. ALL17 manifest

- **Bilinen kayıt:** kısmi hash öneki `1f9c4364…` (Faz0A koruma kaydı; tam64-hane değer elimizde YOK).
- **Arananlar:** tüm35 dalda dosya-adı geçmişi (`git log --all --diff-filter=A` → tüm zamanlarda eklenmiş `ALL17|SHA256SUMS|MANIFEST` adları: yalnız `PTUM_LIBRARY_MANIFEST.md`, `reports/SHA256SUMS_2026-12-18.txt{,_CLASSES.md,_PRE_LOSS.txt}`, `reports/kz_stage4/SHA256SUMS`, `class_patch/patched_files.sha256` — **ALL17 adlı dosya hiç commit edilmemiş**); tüm DB blob içerik taraması (`1f9c4364` öneki): **EŞLEŞME YOK**; worktree/rapor/arşiv dosya araması: **YOK**.
- **Hüküm:** **NOT_FOUND_IN_SEARCHED_SOURCES** + **HASH_ONLY** (kısmi `1f9c4364…`). Özgün kapsamı doğrulanmadan yeniden oluşturulmuş **gösterilmez** (binding).

## C. Üç tarihsel git blob'u (§2B)

| Blob ID | İçerik | DB durumu | Doğrulama |
|---|---|---|---|
| `e19fa0ea1b84623dc0d9ed395ec68fd41958350c` | Plan (legacy) | **MEVCUT — unreachable** | `git hash-object` worktree plan = blob ID ✓; blob sha256 = `d22e82f7…` ✓ (dışa aktarım `legacy_git_blobs/`) |
| `04a1ec22bc36a362f835bbd943ba7ca03a1ddd13` | KZ Stage-1 script (legacy) | **MEVCUT — unreachable** | hash-object worktree kz = blob ID ✓; blob sha256 = `b6b57572…` ✓ |
| `5f5de8b4a48b68b1dc87e4f53f8a5065daf2e6c7` | ACCEPTANCE (legacy) | **MEVCUT — unreachable** | hash-object worktree ACCEPTANCE = blob ID ✓; blob sha256 = `56be3754…` ✓ |

**Hüküm:** üçü de **RECOVERED** (DB'de doğrulandı + dışa aktarıldı + worktree ile içerik eşitliği VERIFIED). Önceki "unreachable" kaydı günceldir; nesneler mevcutmuş gibi sunulmak yerine **şimdi gerçekten mevcut ve doğrulanmış**tır.

*— son —*
