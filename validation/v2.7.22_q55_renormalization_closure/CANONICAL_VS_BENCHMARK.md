# Kanonik PTUM ve Koşullu Benchmark Sınırı (Q55)

> Bu belge iki hattı **ayrı** tutar. Q55'te hesaplanan hiçbir şey **PTUM katsayısı değildir**.

## 1. Renormalizasyon girdileri (16 kalem)

| girdi | kanonikte var mı? | kanıt |
|---|---|---|
| `Z_ψ` değeri | ❌ | metinde alan renormalizasyonu yok |
| `Z_H` değeri | ❌ | `λ_H` sayısal değeri yok |
| `Z_{λ_H}` | ❌ | `main.tex:2250` yalnızca tanım |
| `λ_H` sayısal değeri | ❌ | yalnızca işareti/pozitifliği var |
| `μ` renorm. ölçeği | ❌ | `main.tex:5543` "no renormalization scale" |
| MS̄ operatörel şema | ❌ | metinde yok |
| `γ₅`/evanescent reçetesi | ❌ | metinde yok |
| `Z`–γ işaret ilişkisi | ✅ | Q55 S4'te **türetildi** (sema değil, cebir) |
| `g_s`, `g`, `g'` | ❌ | `main.tex:2361` "remain free parameters" |
| `y_d`, `C_d` sayısal | ❌ / kısmi | sembolik |
| `Λ` | ❌ | serbest parametre |
| gauge-fixing parametresi | ❌ | yok |
| ghost sektörü | ❌ | yok |
| EOM/IBP tabanı | ❌ | yok |
| diyagonal `Z` girdileri | ❌ | yok |
| iki-ilmek subtraction şeması | ❌ | yok |

**Kanonik olarak mevcut: 1 kalem** (yalnızca *cebirsel* `Z`–γ ilişkisi; bunun için `μ` gerekmez).

## 2. Yokluk taraması (12 ifade, hepsi 0 isabet)

`operator mixing`, `anomalous dimension`, `evanescent`, `NDR`, `Fierz`, `Feynman gauge`,
`regularization scheme`, `'t Hooft`, `mixing matrix`, `wavefunction renormalization`,
`running mass`, `field renormalization`, `beta function`, `renormalization group`,
`scheme dependence` → **hepsi 0**.

**Bağlamlı ifadeler (metinde geçer ama tanım vermez):** `counterterm` (15×, skaler/CW
bağlamında), `operator renormalization` (1×, tanım yok), `renormalization scale` (3×, 5543'te
ölçeğin **yokluğunu** söyler). Hiçbiri dim-5 sektörü için şema **tanımlamaz**.

## 3. Benchmark varsayımları (10)

| ID | varsayım | kanonikte |
|---|---|---|
| BQ55-1 | `d = 4−2ε`, MS̄ benzeri kutup çıkarımı | yok |
| BQ55-2 | `C_d` 3×3 karmaşık, en az bir girdi ≠ 0 | yok |
| BQ55-3 | `Y_d` 3×3 karmaşık ≠ 0 | kısmi |
| BQ55-4 | operatör normalizasyonu `main.tex:2154–2155` ile aynı | **var** |
| BQ55-5 | fermiyon kütleleri ≠ 0 (IR regülatör) | kısmi |
| BQ55-6 | karışım = `ψH⁴` kutbunun A1'e soğurulması | yok |
| BQ55-7 | `ψ+4H` içeriğinde tek dim-5 operatör A1 | kısmi |
| BQ55-8 | `γ₅` şeması gerekmez | **var** |
| BQ55-9 | alan `Z`'leri genliğe katılmaz | yok |
| BQ55-10 | `O_0 = ZO_R` ve `γ = −2Δ` | yok (**Q55'te türetildi**) |

Sayım: **2 var / 3 kısmi / 5 yok**.

## 4. Kararlar

| | |
|---|---|
| **Kanonik** | `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` (**değişmedi**) |
| **Benchmark** | `CONDITIONAL_BENCHMARK_COMPUTED_NONZERO` |
| **Bir-ilmek kapanış** | `CLOSED_CONDITIONALLY` (yalnızca benchmark hattı) |
| **İki-ilmek** | `TWO_LOOP_NOT_READY` |
| `numeric_coefficients_for_ptum` | **0** |
| `may_be_reported_as_ptum_result` | **`false`** |
| fiziksel tamamlanma | **%0.0** |

## 5. Kanonik hale gelmesi için gerekenler

1. `λ_H` sayısal değeri (veya açıkça ilan edilmiş bir benchmark).
2. `g_s`, `g`, `g'`, `y_d`, `C_d` sayısal değerleri.
3. MS̄ şeması + `μ` tanımı.
4. `γ₅`/evanescent reçetesi (iki-ilmek ve üçgensel anomali riski için).
5. gauge-fixing + ghost sektörü.
6. `Z_ψ`, `Z_H`, `Z_{λ_H}` bir-ilmek hesabı.
7. diyagonal `Z` girdileri ve eşik eşleşmesi.

## 6. Kapsam notu

Bu belgedeki hiçbir sayı PTUM katsayısı değildir; koşullu benchmark tam olarak doğrulansa bile
kanonik karar **değişmez**.
