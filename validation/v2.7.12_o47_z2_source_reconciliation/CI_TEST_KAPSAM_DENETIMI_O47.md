# O4.7 — O4.6 Testlerinin CI ve Test-Kapsam Denetimi

**Paket:** `validation/v2.7.12_o47_z2_source_reconciliation/`
**Makine çıktısı:** `O47_CI_TEST_ACCOUNTING.json`
**Kanıt dosyaları:** `raw/gh_run_52529033253.json`, `raw/gh_pr37_checks.json`, `raw/gh_pr36_state.json`, `raw/ci_log_fetch_error.txt`
**Workflow:** `.github/workflows/ptum-scientific-tests.yml` (sha256 raporda JSON'da)

> Temel kural: **yerel geçiş ≠ CI geçişi.** Bu raporda her iddia, kanıt düzeyiyle birlikte yazılır: DOĞRUDAN / DOLAYLI / KANITLANMADI.

---

## 1. Denetlenen nesne

| Öğe | Değer |
|---|---|
| Test dosyası | `tests/test_ptum_o46_admissibility.py` |
| `def test_` sayısı | **67** |
| Dosya sha256 | `78061826…44ac` |
| Toplama kökü içinde mi? | Evet, `tests/` altında |
| Repo geneli toplanan test | **1187** (yerel `pytest --collect-only -q tests`) |

---

## 2. CI workflow: komutlar ve iş kapıları

Workflow tek dosyadır; **12 iş** içerir.

- Regresyon komutu (satır 36): `python -m pytest -q tests` → **dizin düzeyinde** toplama, dosya/düğüm seçimi yok.
- Python 3.11, bağımlılıklar `requirements-ci.txt` (pytest, numpy, scipy, sympy, **mpmath** pinli), iş zaman aşımı 45 dk.
- `python-regression` işinin **iş düzeyinde `if:` koşulu yoktur** → her olayda çalışır. (Bu işin içinde `[FULL-SCAN]` geçen bir **adım** koşulu vardır; o, tarama adımı içindir, test adımını etkilemez. Bu ayrım önceki bir taslakta hatalı okunmuştur, düzeltilmiştir.)

| İş | Kapı | Bu run'da |
|---|---|---|
| `python-regression` | koşulsuz | success |
| `lattice-uv-cutoff-audit` | koşulsuz | success |
| `latex-build` | koşulsuz | success |
| `adiabatic-band-convergence-audit` | koşulsuz | success |
| `prethreshold-mode-grid-audit` | koşulsuz | success |
| `twofield-lattice-classical-smoke` | koşulsuz | success |
| `twofield-lattice-classical-convergence` | koşulsuz | success |
| `detect-bundled-archive` | koşulsuz | success |
| `full-waterfall-scan` | `ptum/full-scan-*` / `[FULL-SCAN]` / `workflow_dispatch` | **skipped** |
| `scan-convergence` | `ptum/convergence-*` / `[FULL-SCAN]` | **skipped** |
| `scan-full-grid-convergence` | `ptum/full-grid-convergence-*` / `[FULL-SCAN]` | **skipped** |
| `class-cobaya-archive-audit` | `needs.detect-bundled-archive.outputs.archive_present == 'true'` | **skipped** |

---

## 3. "8 pass / 4 skip" neye aittir?

**İŞ (job) sayımıdır, TEST sayımı değildir.** 12 iş = 8 success + 4 skipped (yukarıdaki tablo). Bu sayı, tek bir testin geçtiğini veya atlandığını **söylemez**.

`gh pr checks 37 → 8 pass` çıktısı da aynı iş düzeyi sayımıdır.

## 4. "1186 passed / 1 skipped" hangi kapsama aittir?

**Yerel (bu çalışma ortamı) tam dizin çalıştırmasıdır:** `python -m pytest -q tests` → 1187 toplanan test → **1186 passed, 1 skipped, 441 s**. Dizin `tests/` tamamıdır; O4.6 dosyası bu dizinin içindedir ama sayı **yalnızca O4.6'ya ait değildir**.

CI'nin kendi pytest özet satırı **bu ortamdan alınamamıştır** (§6). Bu nedenle CI için "1186 passed" **iddia edilmez**.

---

## 5. Test düzeyinde atlamalar (tam liste)

| # | Test | Neden | Kaynak | Yerelde tetiklendi mi? |
|---|---|---|---|---|
| 1 | `tests/test_ptum_consistency.py::…archive_inventory…` | `PTUM.zip` bu dalın izlenen ağacında yok; envanter işi atlanır | `tests/test_ptum_consistency.py:6182` | **Evet** (yereldeki tek skip) |
| 2 | `tests/test_ptum_v24_hadamard.py` (1 test) | `skipif(mp is None)` — mpmath yoksa | `:99` | Hayır (mpmath kurulu) |
| 3 | `tests/test_ptum_v25_hadamard_state.py` (1 test) | mpmath yoksa skip | `:62` | Hayır |
| 4 | `tests/test_ptum_v25_hadamard_state.py` (1 test) | mpmath yoksa skip | `:73` | Hayır |

`mpmath` `requirements-ci.txt` içinde pinlidir; bu nedenle 2–4 numaralı atlamaların CI'da **tetiklenmemesi beklenir** — bu bir **çıkarımdır**, log ile doğrulanmamıştır.

İş düzeyinde 4 atlama vardır (bkz. §2); bunlar test atlaması **değildir**.

---

## 6. Kanıt boşluğu: CI log gövdeleri erişilemez

| Deneme | Sonuç |
|---|---|
| `gh run view --job 162517406026 --log` | `EOF` |
| `gh api …/actions/jobs/162517406026/logs` | `EOF` |
| Yeniden deneme (3 kez) | `EOF` |

Neden: GitHub imzalı sonuç blob'u (`productionresultssa15.blob.core.windows.net`) bu çalışma ortamının dışa erişim listesinde **yoktur**. Ayrıntı: `raw/ci_log_fetch_error.txt`. **Tekrar denenmeyecektir.**

Sonuç: pytest'in toplama/geçme sayılarını gösteren **log satırı alıntılanamaz**. Job düzeyi sonuçlar ve `statusCheckRollup` alınabilir; log satırı alınamaz.

---

## 7. Zaman damgaları tutarsızdır — süre tabanlı çıkarım yapılmaz

`raw/gh_run_52529033253.json` anlık görüntüsünde:

- `python-regression`: başlangıç `13:18:21Z`, bitiş `13:18:26Z` → **5 s**. Oysa aynı komut yerelde **441 s** sürüyor.
- `latex-build`: başlangıç `13:18:33Z`, bitiş `13:18:26Z` → **bitiş, başlangıçtan önce**.
- `class-cobaya-archive-audit`: başlangıç `13:18:27Z`, bitiş `13:18:26Z` → aynı tutarsızlık.

Bu nedenle bu pakette **süre tabanlı hiçbir çıkarım yapılmamıştır** (`no_duration_claim = true`). Zaman damgaları kendi içinde tutarsız olduğundan "testler gerçekten koştu" iddiası yalnızca (i) workflow komutuna ve (ii) iş sonucuna dayanabilir; ikisi de dolaylı kanıttır.

---

## 8. Kanıt derecelendirmesi

| İddia | Düzey | Gerekçe |
|---|---|---|
| Workflow, `tests/` dizinini pytest ile topluyor | **DOĞRUDAN** | dosya okunur (satır 36) |
| O4.6 test dosyası toplama kökü içinde | **DOĞRUDAN** | yol `tests/…` |
| Bu run'da `python-regression` success | **DOĞRUDAN** | API anlık görüntüsü |
| Bu run'da 12 işin 8'i success, 4'ü skipped | **DOĞRUDAN** | API anlık görüntüsü |
| 67 testin CI'da **toplandığı** | **DOLAYLI** | komut + dosya konumu |
| 67 testin CI'da **geçtiği** | **DOLAYLI** | pytest hata sayısı > 0 olsaydı adım başarısız olurdu; job success |
| CI'da **tam sayı** (ör. "1186 passed") | **KANITLANMADI** | log yok, süre tutarsız |
| CI'da mpmath atlamalarının tetiklenmediği | **DOLAYLI** | pin dosyası |

**Genel:** DOLAYLI / ZAYIF–ORTA. "67 test CI'da koştu ve geçti" ifadesi bu pakette **kanıtlanmış** olarak değil, **dolaylı kanıta dayalı** olarak yazılır ve bundan sonra da böyle yazılmalıdır.

---

## 9. Invariant durumu (bu denetimde değişmedi)

| Öğe | Durum |
|---|---|
| PR #37 | **DRAFT**, OPEN |
| PR #36 | **OPEN**, birleştirilmemiş |
| Gate 5 / 6 / 9 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED**, v1.0 dondurulmuş, v1.1 açılmamış |

---

## Kapanış bloğu

**Tamamlananlar**
- Gerçek test dosyası ve 67 test fonksiyonu doğrulandı; CI komutu ve toplama kökü kaynaktan okundu.
- "8 pass / 4 skip" ifadesinin **iş düzeyi**, "1186/1" ifadesinin **yerel tam dizin** kapsamı olduğu ayrıştırıldı.
- Dört test-düzeyi atlama nedeniyle listelendi; log erişilemezliği ve zaman damgası tutarsızlığı belgelendi.

**Kalanlar**
- CI'nin kendi pytest özet satırı (log erişimi yok) — bu boşluk kapatılamaz; iddialar dolaylı kanıt düzeyinde kalır.

**Z₂ simetrisi kararı**
- Bu rapor kapsamı dışı (bkz. `Z2_VE_DEGISMEZ_ALT_UZAY_O47.md`).

**ψ = 0 değişmezliği kararı**
- Bu rapor kapsamı dışı.

**O4.6 kararının durumu**
- `CONDITIONAL_ON_Cf`; CI test kanıtı dolaylı düzeyde olup kararın **bilimsel** içeriğini değiştirmez.

**CI test kapsamı**
- 67 test, `tests/` dizin toplamasıyla CI'da **kuvvetle muhtemel** koşar; job success. **Log kanıtı yok**, süre verisi tutarsız, tam sayı kanıtlanmadı.

**Sonraki bilimsel araştırma sorusu**
- `Q47-CF-PROVENANCE` (CI ile ilgili değildir).

**Mühendislik/nümerik doğrulama olgunluğu: %89.5** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu puanı değildir. CI log boşluğu bu yüzden tam puan verilmemiştir.
