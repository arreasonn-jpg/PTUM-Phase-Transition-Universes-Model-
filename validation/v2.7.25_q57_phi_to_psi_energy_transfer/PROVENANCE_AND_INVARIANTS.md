# Provenans ve Değişmezler (Q57)

## 1. Depo durumu

| öğe | değer |
|---|---|
| dal | `arena/df1d29e2-ptum-phase-transition-universe` |
| HEAD (üretim anı) | `Q57_PROVENANCE.json → repository.head_at_generation` |
| ağaç | `repository.tree_at_generation` |
| `main.tex` SHA-256 | `tex_sha256` (test ile doğrulanır) |
| çalışma ağacı | yalnızca bu paketin yeni dosyaları + test dosyası |

## 2. PR ve CI beyanı

| öğe | durum |
|---|---|
| PR #36 | **OPEN** (birleştirilmedi) |
| PR #37 | **DRAFT** |
| merge | **yok** |
| Actions altyapısı | çalışıyor |
| CI uyarısı | "altyapı çalışıyor" ≠ "bu paketin testleri geçti"; workflow sonucu **ayrıca** raporlanır |

## 3. Önceki paketlerin bütünlüğü (11 manifest)

Q47, Q48, Q49, Q50, Q50.1, Q51, Q52, Q53, Q54, Q55 ve **QFA v1.0** manifestleri doğrulandı:

```
toplam doğrulanan dosya: 283
uyuşmazlık: 0        (mismatched_packages = [])
```

Q47–Q55 ve QFA paketlerine **dokunulmadı**; hiçbir ham kanıt üzerine yazılmadı
(`no_overwrite_of_raw_evidence = true`).

## 4. Kanonik kaynak çapaları

35 çapa (`Q57_SOURCE_ANCHORS.json`), her biri `main.tex` üzerinde ±2 satır penceresinde
token kontrolüyle doğrulanmış (`all_tokens_ok = true`). En kritik üç çapa:

| çapa | satır | ifade |
|---|---|---|
| A08 | 2481 | `U_Φψ = (αm_ψ²/(2E_th²))Φ²ψ²` |
| A13/A14 | 2584/2586 | `Q_ψ^0 = -Q_Φ^0 = +(αm_ψ²/E_th²)Φψ²Φ̇` |
| A15 | 2603 | `∇⁰φ = -φ̇` işaret konvansiyonu |

## 5. Paket bütünlüğü

* `Q57_SHA256_MANIFEST.txt`: kendisi ve `Q57_MANIFEST.json` **hariç** tüm paket dosyaları
  (JSON + MD + kod) **ve** test dosyası.
* `Q57_MANIFEST.json`: `ok = true`, `mismatches = []`.
* Modül **ASCII-only**, tek dosya, standart kütüphane ile import edilebilir; `numpy`/`scipy`
  yalnızca sayısal bölümlerde tembel olarak yüklenir. Kanonik motorları
  (`ptum_task1_*`, `ptum_inflation_background`) **import etmez**.

## 6. Değişmezler (`Q57_INVARIANTS.json`)

| değişmez | değer |
|---|---|
| Gate 5 / 6 / 9 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED** |
| PR #36 / #37 | **OPEN / DRAFT** |
| merge | yok |
| yeni Stage-5 / 3B / kuantum seed kampanyası | **başlatılmadı** |
| Q56 | **başlatılmadı** |
| yeni katsayı ataması | **yok** |
| "null" → sıfır | **yapılmadı** |
| fiziksel tamamlanma yüzdesi iddiası | **yok** |

## 7. Yerel testler ve CI (AYRI raporlanır)

### 7.1 Yerel

| kapsam | sonuç |
|---|---|
| `tests/test_ptum_q57_phi_to_psi_energy_transfer.py` | **159 gecti, 0 basarisiz** (0.3 s) |
| motor iç denetimleri (`Q57_DIAGNOSTICS.json`) | **64 / 64 geçti** |
| tam `tests/` suite | **2348 gecti, 1 atlandi, 0 basarisiz** (433.6 s) |
| ortam | `/tmp/q56venv` (pytest, numpy, scipy); Q57 testleri **stdlib-only** |

### 7.2 CI

| kapsam | sonuç |
|---|---|
| workflow run | **52833479399** (head `0b394a8`) → **`cancelled`**; **52835085395** (head `fd0ba36`) → `queued` |
| `python-regression` | **HİÇ ÇALIŞMADI** (`queued` → `cancelled`); sonuç YOK |
| diğer işler | 8 iş `queued`; 3 iş (`scan-*`, `full-waterfall-scan`) `skipped` |
| runner/altyapı hatası | bu workflow'un **beş** ardışık koşusu (`52799926532`, `52814491756`, `52823261020`, `52833479399`) iş başlamadan **`cancelled`** oldu; son koşu hâlâ `queued` |

CI doğrulanmadan paket "başarılı" ilan edilmez; kuyrukta bekleyen bir workflow başarılı sayılmaz.
