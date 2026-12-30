# Provenans, Bütünlük ve Değişmezler

## 1. Depo durumu (üretim anı)

| öğe | değer |
|---|---|
| dal | `arena/df1d29e2-ptum-phase-transition-universe` |
| taban commit | `55668f07` (main) üzerine kurulu çalışma dalı |
| üretim anındaki HEAD | `QFA_PROVENANCE.json → repository.head_at_generation` |
| çalışma ağacı | üretim anında temiz (yalnızca bu paketin yeni dosyaları) |
| `main.tex` SHA-256 | `QFA_PROVENANCE.json → tex_sha256` (test ile doğrulanır) |

> `head_at_generation` commit'ten **önce** alınır; bu yüzden test bunu "ata commit" olarak
> doğrular (HEAD commit sonrası ilerler).

## 2. PR ve CI durumu (beyan)

| öğe | durum |
|---|---|
| PR #36 | **OPEN** (birleştirilmedi) |
| PR #37 | **DRAFT** |
| merge | **yok** |
| GitHub Actions altyapısı | çalışır durumda |
| CI uyarısı | ("altyapı çalışıyor" ≠ "bu paketin testleri geçti") — workflow sonucu **ayrıca** raporlanır |

## 3. Önceki paketlerin bütünlüğü

10 paket manifesti (Q47, Q48, Q49, Q50, Q50.1, Q51, Q52, Q53, Q54, Q55) doğrulandı:

```
QFA_PROVENANCE.json → prior_packages_verified = 10
                       mismatched_packages     = []
```

Q47–Q55 dosyalarına **dokunulmadı**; hiçbir ham kanıt üzerine yazılmadı
(`no_overwrite_of_raw_evidence = true`).

## 4. Quartic rejim ham kanıt envanteri

10 dosya, her biri SHA-256 ile kayıtlı (`quartic_evidence_inventory`):

| dosya | rol |
|---|---|
| `main.tex` | kanonik tanım (EOM, kriter, benchmark oranları) |
| `ptum_task1_simulation.py` | kanonik homojen iki-alan simülasyonu + sınıflandırıcı |
| `ptum_task1_scan.py` | 100 satırlık iki ölçek taraması |
| `ptum_inflation_background.py` | `Φ_c` uç noktası |
| `TASK1_FINDINGS_SUMMARY.md` | eski V₀=1e64 bulguları |
| `TASK1_TACHYONIC_QUARTIC_RESEARCH_PLAN.md` | plan + kritik V₀ iddiası |
| `PTUM_CLAIM_BOUNDARY.md` | yüksek/düşük ölçek tanımı |
| `PTUM_SCIENTIFIC_CORRECTIONS_2026-11-13.md` | düşük ölçek düzeltmesi |
| `PTUM_THEORETICAL_INVENTORY_REPORT.md` | kritik V₀ iddiası |
| `audit/ptum_work_package_verification.py` | quartic rejim denetimleri |

## 5. Paket bütünlüğü

* `QFA_SHA256_MANIFEST.txt`: kendisi hariç tüm paket dosyaları (JSON + MD + kod) **ve** test
  dosyası.
* `QFA_MANIFEST.json`: manifestin kendi kendini doğrulaması (`ok = true`, `mismatches = []`).
* Modül **ASCII-only**; kanonik motorları (`ptum_task1_*`, `ptum_inflation_background`)
  **import etmez**.

## 6. Değişmezler

| değişmez | değer |
|---|---|
| Gate 5 | NOT MET |
| Gate 6 | NOT MET |
| Gate 8 | PARTIAL |
| Gate 9 | NOT MET |
| Stage-5 | CLOSED |
| P01 | NOT STARTED |
| PR #36 | OPEN |
| PR #37 | DRAFT |
| merge | yok |
| yeni Stage-5 simülasyonu | **başlatılmadı** |
| 3B lattice / inhomojen mod / kuantum seed | **çalıştırılmadı** |
| Q56 | **başlatılmadı** |
| fiziksel tamamlanma | **%0.0** |
| PTUM için sayısal katsayı | **0** |

`quartic_scan_flags` içindeki beş bayrak da `false`'tur ve testlerle doğrulanır.

## 7. Yerel testler ve CI (AYRI raporlanır)

### 7.1 Yerel

| kapsam | sonuç |
|---|---|
| `tests/test_ptum_qfa_quartic_regime_feasibility.py` | **133 passed** (0 failed) |
| tam `tests/` suite | **2188 passed, 1 skipped, 1 failed** |
| kalan tek hata | `test_manifest_verifies` — MD'ler manifest üretildikten **sonra** düzenlendiği için bayat hash; manifest yenilendi ve hata giderildi (QFA dosyası yeşil) |
| `v2.7.4_energy_transfer_audit/` mutasyonu | `git checkout --` ile **geri alındı** (temiz ağaç) |
| ortam | `/tmp/q56venv` (pytest, numpy, scipy); QFA testleri **stdlib-only** |

QFA testleri **yalnızca standart kütüphane** kullanır (math/json/hashlib), bu yüzden CI
ortamında ek bağımlılık gerektirmez.

### 7.2 CI

| kapsam | sonuç |
|---|---|
| run `52799926532` (sha `0db2cca`) | 82 dk `queued` kaldı, sonra yeni commit tarafından **supersede edilip `cancelled`** — hiçbir iş çalışmadı |
| run `52814491756` (sha `b1add26`) | **`queued`** — 50+ dk, iş başlamadı |
| `python-regression` | **çalışmadı** (hiç başlamadı) |
| diğer işler | **çalışmadı** |
| değerlendirme | **ALTYAPI/RUNNER KUYRUĞU GECİKMESİ**; bilimsel başarısızlık **değil** |
| önceki dal run'ları | `52746298916`, `52748461628` → success; bunlar **Q55** commit'lerine aittir, bu paketi kapsamaz |
| CI doğrulama durumu | **BEKLEMEDE / DOĞRULANMADI** — paket "CI-yeşil" ilan EDİLMEDİ |

Kuyruk açıldığında sonuç ayrıca raporlanmalıdır; yerel sonuçlar CI sonucu yerine **geçmez**.
