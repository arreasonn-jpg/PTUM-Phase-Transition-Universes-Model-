# Provenans ve Değişmezler (Q57.1)

## 1. Depo durumu (üretim anı)

| öğe | değer |
|---|---|
| dal | `arena/df1d29e2-ptum-phase-transition-universe` |
| HEAD | `Q571_PROVENANCE.json → repository.head_at_generation` (üretim: `67328fa`) |
| ağaç | `repository.tree_at_generation` |
| `main.tex` SHA-256 | `0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa` |
| çalışma ağacı | yalnızca bu paketin yeni dosyaları + test dosyası |

## 2. Önceki paketlerin bütünlüğü (12 manifest)

Q47, Q48, Q49, Q50, Q50.1, Q51, Q52, Q53, Q54, Q55, **QFA v1.0** ve **Q57** manifestleri
doğrulandı:

```
toplam doğrulanan dosya: 321
uyuşmazlık: 0        (prior_files_mismatched = [])
```

Q57'nin dört kritik dosyasının SHA-256 değeri ayrıca kaydedildi
(`q57_evidence_hashes`): `Q57_SHA256_MANIFEST.txt`, `Q57_DECISION.json`,
`Q57_TRANSFER_DERIVATION.json`, `Q57_EFFICIENCY_BOUNDS.json`.

**Q57'nin hiçbir dosyası yazılmadı/değiştirilmedi.** Q57.1 yalnızca okur; düzeltmeler bu
pakette gösterilir.

## 3. PR ve CI beyanı

| öğe | durum |
|---|---|
| PR #36 | **OPEN** |
| PR #37 | **DRAFT** |
| merge | **yok** |
| CI | aşağıdaki bölümde, yerel testlerden **ayrı** |

## 4. Paket bütünlüğü

* `Q571_SHA256_MANIFEST.txt`: kendisi ve `Q571_MANIFEST.json` **hariç** tüm paket dosyaları
  (JSON + MD + `code/*.py`) **ve** test dosyası.
* `Q571_MANIFEST.json`: `n_files`, `verify.ok = true`, `verify.mismatches = []`.
* Motor ASCII-only tek dosya; `numpy`/`scipy` yalnızca sayısal bölümlerde tembel yüklenir.
  `decimal` yalnızca kimlik doğrulamasında (S3).
* Kanonik motorlar (`ptum_task1_*`, `ptum_inflation_background`) **import edilmez**.

## 5. Değişmezler (`Q571_INVARIANTS.json`)

| değişmez | değer |
|---|---|
| Gate 5 / 6 / 9 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED** |
| PR #36 / #37 | **OPEN / DRAFT** |
| merge | yok |
| Q56 / Q58 | **başlatılmadı** |
| yeni Stage-5 / 3B / kuantum-seed kampanyası | **başlatılmadı** |
| yeni katsayı ataması | **yok** |
| `null` → sıfır | **yapılmadı** |
| fiziksel tamamlanma yüzdesi iddiası | **yok** |

## 6. Denetim kontrolleri

`Q571_DIAGNOSTICS.json`: **56 / 56** kontrol geçti.

* Kimlik kontrolleri (S3) 80 basamaklı `decimal` ile: `Q_Φ` `1.8e−34`, `Q_ψ^A` `2.9e−17`,
  `Q_ψ^B` ve toplamlar `<1e−15`.
* Sayısal artıklar (S5, çıktı ızgarası gradyanı): `φ` `7.1e−3`, `ψ^B` `4.5e−4`, `ψ^A` `1.7e−2`;
  ızgara inceldikçe azalır (`1.77e−1 → 2.66e−2 → 2.69e−3`).
* Çözücü yayılımı: `∫Q^B` `8.1e−13`, `∫Q^A` `2.5e−13`; ızgara kayması `1.1e−6` / `7.9e−8`.

## 7. Yerel testler ve CI (AYRI)

### 7.1 Yerel

| kapsam | sonuç |
|---|---|
| `tests/test_ptum_q571_energy_transfer_conservation_audit.py` | **125 passed** (`0.24 s`) |
| motor iç denetimleri (`Q571_DIAGNOSTICS.json`) | **56 / 56** |
| tam `tests/` suite | **2473 passed, 1 skipped** (`462 s`) |

### 7.2 CI

| kapsam | sonuç |
|---|---|
| son workflow run | `52835354778` — **queued** (bu commit oncesi) |
| `python-regression` | **DOGRULANMADI** (tamamlanmis kosu yok) |
| diğer işler | **CI_OTHER_RESULT** |
| altyapı notu | **CI_INFRA_NOTE** |

CI doğrulanmadan paket "başarılı" ilan edilmez; kuyrukta bekleyen workflow başarılı sayılmaz.
