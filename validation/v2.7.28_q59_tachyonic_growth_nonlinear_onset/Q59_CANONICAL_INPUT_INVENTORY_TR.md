# Q59 — Kanonik Girdi Envanteri

**Kanıt:** `evidence/Q59_INPUT_INVENTORY.json` (16 satır)
**Politika:** Kanonik kaynakta olmayan girdi **doldurulmaz**; `null` ve `0` **ayrıdır**; eksik
parametre `NOT_SPECIFIED_IN_CANONICAL_SOURCE` / `NOT_SPECIFIED` olarak etiketlenir.

---

## 1. Envanter tablosu

| # | Girdi | Değer | Kategori | Kaynak |
|---|---|---|---|---|
| 1 | `α` | `1.733993e-05` | `DERIVABLE` | `main.tex:1478-1483` |
| 2 | `E_th` | `1e16 GeV` | `CANONICAL_NUMERICALLY_SPECIFIED` | `main.tex:1481` |
| 3 | `m_ψ` | `1e13 GeV` | `CANONICAL_NUMERICALLY_SPECIFIED` | `main.tex:840` |
| 4 | `λ_ψ` | `0.1` | `CANONICAL_NUMERICALLY_SPECIFIED` | `main.tex:841` |
| 5 | `λ_Φ` | `0.02` | `CANONICAL_NUMERICALLY_SPECIFIED` | `main.tex:162` |
| 6 | `V_0` | `1e64 GeV⁴` | `CANONICAL_NUMERICALLY_SPECIFIED` | `main.tex:950` |
| 7 | `Φ_i/M_Pl` | `10.715` | `CANONICAL_NUMERICALLY_SPECIFIED` | `main.tex:1622` |
| 8 | `μ` (tanısal prob) | `1.410674e12 GeV` | `CONDITIONALLY_ASSUMED` | QFA/Q57/Q57.1/Q58 ile aynı |
| 9 | `κ` tanımı | `(k/a_c)/μ` | `CONDITIONALLY_ASSUMED` | `main.tex:777-787` |
| 10 | `r_start` (adiyabatik başlangıç) | `100` | `CONDITIONALLY_ASSUMED` | Q58 seçimi |
| 11 | Arka plan bitiş `τ` | `80.0` | `CONDITIONALLY_ASSUMED` | **sayısal kesit**; kanonik bitiş **yok** |
| 12 | `ψ` başlangıç genliği | `null` | `NOT_SPECIFIED` | kanonik kaynakta yok |
| 13 | `ψ` sektörü renormalizasyon şeması | `null` | `NOT_SPECIFIED` | Q55 kapanışı eksik |
| 14 | `Λ` (`ψ`–SM bağlaşımı) | `null` | `NOT_SPECIFIED` | kanonik kaynakta yok |
| 15 | `n_k` | `null` | `NOT_COMPUTABLE` | S12 (kuantum limitleri) |
| 16 | Geri tepme | `null` | `NOT_COMPUTABLE` | S12 (5 koşuldan 0'ı) |

**Kategori sayımı:** `CANONICAL_NUMERICALLY_SPECIFIED = 6`, `CONDITIONALLY_ASSUMED = 4`,
`DERIVABLE = 1`, `NOT_SPECIFIED = 3`, `NOT_COMPUTABLE = 2`.

## 2. Türetilen sabitler (girdi değil, sonuç)

| Nicelik | İfade | Değer |
|---|---|---|
| `c` | `αm_ψ²/(2E_th²)` | `8.669964978297253e-12` |
| `Φ_c` | `E_th/√α` | `2.401465382399408e18 GeV` |
| `μ` | `m_ψ√(1−Φ_i²)` (referans prob) | `1.4106735979665894e12 GeV` |
| `ψ_0` | `μ/√λ_ψ` | `4.460941604639096e12 GeV` |
| `ψ_nl` (`R_nl=1`) | `√(|m_eff²|/λ_ψ)` | `3.603e12 GeV` |

## 3. `CONDITIONALLY_ASSUMED` girdilerin gerekçesi

- **`μ`:** Kanonik kaynakta `μ` **tanımlı değildir**. QFA/Q57/Q57.1/Q58 zinciriyle **aynı** tanısal
  prob kullanıldı; bu bir **seçimdir** ve tüm boyutsuz sayılar `μ`'ye göre ölçeklenir. `μ`
  değişirse `κ`, `τ`, `h` değerleri değişir; **oranlar** (`k/(aH)`, `G_k`) ise değişmez.
- **`κ` tanımı:** `(k/a_c)/μ`. `a_c`'nin mutlak normalizasyonu kanonik kaynakta yoktur →
  yalnızca **oranlar** fiziksel olarak tanımlıdır.
- **`r_start = 100`:** Adiyabatik başlangıç kuralı (`ω/h ≥ 100`, `ω² > 0`, banttan önce). Q58'in
  seçimi korundu; `κ = 1000` için bu kural hiçbir zamanda sağlanmaz → `NO_MEASURABLE_WINDOW`.
- **`τ_end = 80.0`:** Bu **fiziksel bir bitiş değildir**; integrasyonun sayısal kesitidir. Kanonik
  kaynakta reheating/sonrası evre modellenmediği için "gerçek" bitiş yoktur. Kümülatif üs bu
  kesite duyarlı olduğundan **kanonik kesit** (`ΔN = 3.542`) ayrıca raporlanır.

## 4. Envanterin sonucu

`INSUFFICIENT_CANONICAL_INPUTS` — 16 girdiden **5**'i (`NOT_SPECIFIED` + `NOT_COMPUTABLE`) kanonik
olarak **mevcut değildir** ve bunların **hiçbiri** varsayımla doldurulmamıştır. Bu, Q59'un
`INITIAL_AMPLITUDE_NOT_SPECIFIED`, `QUANTUM_PRODUCTION_NOT_COMPUTABLE` ve
`BACKREACTION_NOT_COMPUTABLE` durumlarının **doğrudan** nedenidir.

**Yeni katsayı atanmadı:** Q59 hiçbir genişletme önerisinde yeni katsayı **tanımlamadı**; eksik
kanonik parametreler olduğu gibi raporlandı.
