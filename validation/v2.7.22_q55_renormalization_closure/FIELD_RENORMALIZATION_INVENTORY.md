# Alan Renormalizasyonu Envanteri

> Kapsam: envanter **koşullu benchmark** ve kanonik hat için ayrı ayrı tutuldu.
> **Hesaplanmamış hiçbir `Z` elemanı 0 olarak kaydedilmedi.**

## 1. İlke

`Z` elemanları yalnızca şu zincir tamamlandığında hesaplanabilir:

```
etkileşim vertexleri (sayısal coupling) + şema (MS-bar) + μ + alan içerikli döngüler
```

Kanonik kaynakta bunların **hiçbiri** yok. Bu nedenle her kalem `value = null`,
`is_zero = false`, gerekçeli olarak kaydedildi.

## 2. Envanter (15 kalem)

| ID | nesne | gereken etkileşimler | değer | durum |
|---|---|---|---|---|
| `Z_ψ` | ψ alan güçlendirmesi | `g_ψH`, `F_d` eklemesi | **null** | hesaplanmadı |
| `Z_H` | Higgs alan güçlendirmesi | `λ_H`, `y_d`, `g`, `g'`, `g_s` | **null** | hesaplanmadı |
| `Z_Q` | `Q_L` alan güçlendirmesi | `y_u`, `y_d`, `g_s`, `g`, `g'` | **null** | hesaplanmadı |
| `Z_d` | `d_R` alan güçlendirmesi | `y_d`, `g_s`, `g'` | **null** | hesaplanmadı |
| `Z_u` | `u_R` alan güçlendirmesi | `y_u`, `g_s`, `g'` | **null** | hesaplanmadı |
| `Z_l` | `L`, `e_R` | `y_e`, `g`, `g'` | **null** | hesaplanmadı |
| `Z_{g_s}` | güçlü coupling | `g_s` | **null** | hesaplanmadı |
| `Z_g` | SU(2) coupling | `g` | **null** | hesaplanmadı |
| `Z_{g'}` | U(1) coupling | `g'` | **null** | hesaplanmadı |
| `Z_{λ_H}` | Higgs kuartik | `λ_H` | **null** | hesaplanmadı |
| `Z_{μ_H²}` | Higgs kütle parametresi | `μ_H²`, `λ_H` | **null** | hesaplanmadı |
| `Z_{A1A1}` | A1 diyagonal | `ψ`, `H`, `λ_H` | **null** | hesaplanmadı |
| `Z_{F_dF_d}` | `F_d` diyagonal | `y_d`, `g_s` | **null** | hesaplanmadı |
| `Z_{F_d→A1}` | karışım girdisi | `y_d`, `C_d` | **null** (kanonik) / `12` (benchmark) | yalnızca koşullu benchmark |
| `μ` | renorm. ölçeği | — | **null** | kanonikte tanımsız |

**Sonuç:** `n_computed = 0`, `n_null = 15`, `no_zero_substitution = true`.

## 3. Kanonikte eksik olan girdiler

`C_d`, `Y_d` (sayısal), `λ_H`, `g_s`, `g`, `g'`, `g_ψH`, `Λ`, `μ`, MS̄ şeması — hiçbiri kanonik
kaynakta yok (`main.tex:2360–2361` "remain free parameters").

## 4. Benchmark envanteri (ayrı tutuldu)

Koşullu benchmark için **bile** alan `Z`'leri hesaplanmadı: benchmark varsayımları (BQ55-1…10)
yalnızca **karışım kanalını** sabitler (`Z_{F_d→A1} = 12`), alan güçlendirmesini **değil**.
Bu nedenle tam anormal boyut

```
γ_tam = γ_karışım + γ_alan (Z_ψ, Z_H katkıları)
```

**yazılamaz**; `γ = +24/(16π²)ReT` ifadesi **yalnızca karışım katkısıdır** ve bunu her yerde
böyle etiketlemek zorunludur.

## 5. İki-ilmek için ne değişir

İki-ilmekte alan `Z`'leri **zorunlu alt-kütük** olur (`Z_ψ`, `Z_H`, `Z_{λ_H}`), çünkü `1/ε²`
kutupları bu `Z`'lerle iptal edilmelidir. Bugün bunlar `null` olduğu için iki-ilmek katsayısı
**hesaplanamaz** (bkz. `TWO_LOOP_READINESS.md`).

## 6. Kapsam notu

Bu envanter **hiçbir sayısal PTUM değeri üretmez**; koşullu benchmark dışında hiçbir `Z`
kullanılamaz. `numeric_coefficients_for_ptum = 0`.
