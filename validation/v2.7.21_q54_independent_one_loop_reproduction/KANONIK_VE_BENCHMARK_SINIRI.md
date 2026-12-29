# Kanonik PTUM Girdileri ve Benchmark Sınırı

> Bu belge, canonical PTUM ile koşullu benchmark'ı **ayrı** tutar. Q54'te hesaplanan `12`
> bir **PTUM katsayısı değildir**.

## 1. Kanonik girdiler — 16 kalem, bağımsız yeniden denetim

`main.tex`'te her kalem için **kanıt** arandı (tanım satırı, yokluk taraması veya sayısal değer);
hiçbir değer **uydurulmadı**.

| Durum | Sayı | Kalemler |
|---|---|---|
| **`SPECIFIED`** | **1** | `KC01` (`F_d` tanımı, `main.tex:2149–2155`) |
| `PARTIALLY_SPECIFIED` | **3** | `KC04` (`Y_d`, sembolik `main.tex:2255–2260`), `KC11`, `KC16` |
| `NOT_SPECIFIED` | **12** | `KC02`, `KC03`, `KC05`–`KC10`, `KC12`–`KC15` |

Eksik olanlar (özet): `C_d` boyutu/texture/değerleri, `Λ`, MS̄ operatör reçetesi, `d=4−2ε`
seçimi, `γ₅`/evanescent reçetesi, alan `Z`'leri, `CP(ψ)`, EOM/IBP tabanı, gauge fixing,
eşik eşleşmesi, diyagonal `Z`, farklı-bacak ADM konvansiyonu.

**Yokluk taraması (9 ifade):** `operator mixing`, `anomalous dimension`, `evanescent`, `NDR`,
`Fierz`, `Feynman gauge`, `regularization scheme`, `'t Hooft`, `mixing matrix` → **0 isabet**.

**Kanonik karar: `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`.**
Yani `C_d` ve `Y_d` sayısal olarak verilmeden katsayı bir **sayıya** çevrilemez; `Λ` ve `μ` de yok.

## 2. Benchmark varsayımları — BQ1…BQ10

| Kaynakta var mı? | Sayı | ID'ler |
|---|---|---|
| **Evet** (`yes`) | **2** | `BQ4` (operatör normalizasyonu `main.tex:2154–2155`), `BQ8` (`γ₅` şeması gerekmez) |
| Kısmen (`partial`) | **3** | `BQ3` (`Y_d`), `BQ5` (kütleler), `BQ7` (tek dim-5 operatör) |
| **Yok** (`no`) | **5** | `BQ1` (`d=4−2ε`/MS̄), `BQ2` (`C_d` 3×3), `BQ6` (karışım tanımı), `BQ9` (alan `Z`'leri), `BQ10` |

**Benchmark kararı: `CONDITIONAL_BENCHMARK_COMPUTED_NONZERO`.**

## 3. Kesin ayrım (JSON alanlarıyla)

| Alan | Değer |
|---|---|
| `benchmark_is_not_canonical` | **`true`** |
| `may_be_reported_as_ptum_result` | **`false`** |
| `numeric_coefficients_for_ptum` | **`0`** |
| `canonical_verdict` | `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` |
| `physics_completion_canonical_pct` | **`0.0`** |

Yani benchmark **tam olarak doğrulansa bile** kanonik karar **değişmez**. Benchmark varsayımları
kanonik girdiye **dönüştürülmez**.

## 4. Kanonik hale gelmesi için gerekenler

1. `C_d`'nin boyutu + en az bir sayısal değer (veya texture kuralı).
2. `Y_d`'nin sayısal değerleri (kanonik kaynakta sembolik).
3. `Λ` değeri (kanonikte serbest parametre, `main.tex:2360`).
4. Operatör renormalizasyon reçetesi + `μ` tanımı.
5. `γ₅`/evanescent reçetesi (dual/CP-tek operatör eklenirse zorunlu).
6. Alan `Z`'leri (`Z_ψ`, `Z_H`, `Z_f`) — tam `γ` için.
7. `CP(ψ)` tanımı — A1 karşıteriminin CP yorumu için.
8. EOM/IBP tabanı ve gauge fixing — karışımın tam olması için.
9. Diyagonal `Z` girdileri ve eşik eşleşmesi.
10. Farklı-bacak ADM konvansiyonu (Q53/Q54 ile aynı tanım).

## 5. Kapsam notu

Benchmark hattının sayısal sonucu (`552`, `12`, `|γ| = 24`) **koşullu** bir hesaplamadır ve
**PTUM katsayısı olarak raporlanamaz**; iki hat arasındaki sınır bu belgede ve
`Q54_CANONICAL_INPUTS.json` / `Q54_BENCHMARK_DECISION.json` dosyalarında makine-okunur biçimde
tutulur.
