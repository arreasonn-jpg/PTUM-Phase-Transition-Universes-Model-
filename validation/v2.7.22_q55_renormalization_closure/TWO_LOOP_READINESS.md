# İki-İlmek Hazırlığı: Topolojiler, Alt-Divergence'lar, Eksik Girdiler

> Kapsam: **hiçbir iki-ilmek genliği hesaplanmadı** ve **hiçbir iki-ilmek katsayısı ilan
> edilmedi**. Bu belge yalnızca topoloji/gereksinim düzeyindedir; benchmark hattına aittir.

## 1. Sayım kuralı

Dış içerik `ψ + 4H`, tek `F_d` eklemesi. Bacak/döngü muhasebesi:

```
n_f = n_I + n_Y                                        (fermiyon propagatörü)
n_H = (n_I + n_Y + 4 n_λ − 4) / 2                      (Higgs propagatörü)
V   = n_I + n_Y + n_λ
L   = n_f + n_H − V + 1 = 2
```

`n_I = 1` için `L = 2` çözümü **tek bir aile** verir: `n_Y + 2n_λ = 5`.

## 2. Sınıflar (3)

| ID | `n_Y` | `n_λ` | `n_f` | `n_H` | `V` | `L` | `λ_H` kanalı |
|---|---|---|---|---|---|---|---|
| `T2-5-0` | 5 | 0 | 6 | 1 | 6 | 2 | ✗ (yalnızca Yukawa zinciri) |
| `T2-3-1` | 3 | 1 | 4 | 2 | 5 | 2 | ✅ |
| `T2-1-2` | 1 | 2 | 2 | 3 | 4 | 2 | ✅ |

**Uyarı (dürüstlük):** bu bir **bacak/döngü sayımıdır**; her sınıfın çekilebilir bir diyagram
olarak gerçekleşmesi ayrıca denetlenmelidir. Hiçbir genlik hesaplanmadı.

## 3. Alt-divergence envanteri (8)

| ID | nesne | gereken | zorunlu | durum |
|---|---|---|---|---|
| SD1 | ψ öz-enerjisi | `Z_ψ` | ✅ | girdi yok (`g_ψH` yok) |
| SD2 | Higgs öz-enerjisi | `Z_H` | ✅ | `λ_H` değeri yok |
| SD3 | `Q_L`, `d_R` öz-enerjileri | `Z_Q`, `Z_d` | ✅ | Yukawa değerleri yok |
| SD4 | Yukawa verteks düzeltmesi | `Z_y` | ✅ | `y_d` yok |
| SD5 | Higgs 4-nokta (`λ_H` koşusu) | `Z_{λ_H}` | ✅ | `λ_H` yok |
| SD6 | `F_d → A1` bir-ilmek | `Z_{F_dA1}` | ✗ (girdi) | benchmark'ta **12** |
| SD7 | A1 diyagonal bir-ilmek | `Z_{A1A1}` | ✅ | hesaplanmadı |
| SD8 | örtüşen iki-ilmek diverjansı | iki-ilmek `Z` | ✅ | hesaplanmadı |

## 4. Subtraction gereksinimi

```
Γ⁽²⁾_R sonlu olmalı:  1/ε² ve 1/ε katsayıları bir-ilmek Z'lerle TAM iptal edilmeli
örtüşen diverjanslar:  iki-ilmek Z'si (R*) gerekir
```

Q55 bu gereksinimi **listeledi**; hiçbir iptal **yapılmadı**.

## 5. Gauge ve flavour etkileri (niteliksel)

* **Gauge:** iki-ilmekte gauge boson + **ghost** döngüleri girer; gauge-fixing parametresi ve
  ghost sektörü kanonik metinde **yok** → hesaplama yapılamaz.
* **Flavour:** iz yapısı `tr[C_d Y Y† Y Y† …]` biçiminde **uzar**; yeni indeks kontraksiyonları
  gerekir. Sayısal değer **yok**, hesap **yapılmadı**.

## 6. Eksik girdiler (10)

1. `λ_H` sayısal değeri 2. `g_s`, `g`, `g'` 3. `Y_d` sayısal 4. `g_ψH`
5. `Z_ψ, Z_H, Z_Q, Z_d` 6. `Z_{λ_H}`, `Z_y` 7. `μ` 8. MS̄ operatörel şema
9. gauge-fixing + ghost 10. `γ₅`/evanescent reçetesi.

## 7. Karar

**`TWO_LOOP_NOT_READY`** — katsayı `null` (**0 değil**). D1 çözüldüğü için *kavramsal* engel
kalmadı; engel **girdi**dir. iki-ilmek hesabına geçilmesi için önce `Q56` kapsamında kanonik
şema ve alan `Z`'leri tanımlanmalıdır.

## 8. Kapsam notu

Bu belge **koşullu benchmark** hattına aittir; kanonik PTUM için hiçbir iki-ilmek niceliği
üretilmemiştir. `numeric_coefficients_for_ptum = 0`.
