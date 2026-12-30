# Kanonik Quartic Rejim Tanımı (main.tex'ten yeniden çıkarım)

> Kapsam: yalnızca **kanonik kaynak** (main.tex). Yeni fizik eklenmedi; her tanım kaynak
> satırına bağlandı. Yeni işaretlenen iki tanısal nicelik `PROPOSED_DIAGNOSTIC` etiketlidir.

## 1. ψ alanının hareket denklemi

`main.tex:639` (`eq:psi_eom_full`):

```
psi_ddot + 3 H psi_dot - mu^2 psi + lambda_psi psi^3 = 0
```

Homojen alan, FRW, SM kaynağı ihmal varsayımlarıyla.

## 2. Potansiyelin ilgili terimleri

`main.tex:616–632`:

```
V_act(psi) = 1/2 m_eff^2 psi^2 + lambda_psi/4 psi^4 ,   m_eff^2 = -mu^2 < 0 ,  lambda_psi > 0
psi_0^2 = mu^2 / lambda_psi ,      V_min = -mu^4/(4 lambda_psi)
U(psi) = V_act - V_min = lambda_psi/4 (psi^2 - psi_0^2)^2 >= 0
```

Minimum civarı: `m_osc^2 = U''(±psi_0) = 2 mu^2` (`main.tex:659`).

## 3. Quartic rejim kriteri (kanonik)

`main.tex:672–678` (`eq:quartic_dominance_condition`):

```
lambda_psi psi^4 >> mu^2 psi^2   <=>   |psi| >> psi_0        (baskınlık)
omega >> H                                                    (hızlı salınım)
```

`main.tex:682–693`: `⟨ψ̇²⟩ = 4⟨U⟩` ⟹ `⟨p⟩ = ⟨ρ⟩/3`, `⟨ρ⟩ ∝ a⁻⁴`;
`w_ψ = (ψ̇²/2 − U)/(ψ̇²/2 + U)`.

`main.tex:829–836` dört geçerlilik koşulu: (i) örneklenen yörünge boyunca quartik baskınlık,
(ii) `ω ≫ H`, (iii) enerji transferi/rescattering küçük, (iv) perturbation düzeyinde kapanış.

**Aktivasyonun yalnızca potansiyelde quartik terim bulunmasına bağlanmadığı** açıkça not edilir:
`main.tex` quartik rejimi *koşullu bir kapanış* olarak sunar (`main.tex:702–712`).

## 4. Aktivasyon başlangıç/bitiş kriterleri

| | tanım | durum |
|---|---|---|
| başlangıç | `m_eff² < 0` (Φ eşiğin altına iner) **ve** ψ sıfırdan farklı hale gelir | kanonik dizi |
| bitiş | `ω ≤ H` (donmuş) veya `|ψ| ≤ ψ_0` (quartik baskınlığın kaybı) | **PROPOSED_DIAGNOSTIC** |

## 5. Boyutsuzlaştırma (QFA türetimi)

```
x = psi/psi_0 ,  tau = mu t ,  h = H/mu ,  ' = d/dtau
x'' + 3 h x' - x + x^3 = 0
```

`lambda_psi psi_0^2 = mu^2` olduğu için **λ_ψ denklemden elenir**: rejim yalnızca `h` ve
başlangıç koşulları `(x₀, v₀)` ile belirlenir. Enerji birimi `λ_ψψ₀⁴/4`:

```
U~ = (x^2 - 1)^2 ,   V4~ = x^4 ,   |V2|~ = 2 x^2 ,   K~ = 2 x'^2
E~ = 2 x'^2 + (x^2-1)^2   (h=0'da korunur)
x_max^2 = 1 + sqrt((x0^2-1)^2 + 2 v0^2)
```

## 6. Tanısal nicelikler ve etiketleri

| nicelik | tanım | etiket |
|---|---|---|
| `Q` | `λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩ = ⟨x⁴⟩/⟨x²⟩` | **CANONICAL_CLASSIFIER** (ptum_task1 ile aynı) |
| `R₄` | `⟨V4⟩/(⟨V4⟩+⟨|V2|⟩) = Q/(Q+2)`; `R₄>1/2 ⟺ Q>2` | DERIVED_FROM_CANONICAL |
| `R₂` | `1 − R₄` | DERIVED_FROM_CANONICAL |
| `H/ω` | `ω = π/Δτ` (yarım çevrim); eşik `0.1` | CANONICAL_CLASSIFIER (eşik **numerik seçim**) |
| `w` | `(K~−U~)/(K~+U~)` yarım çevrim ortalaması | CANONICAL |
| `R_vir` | `⟨x'²⟩/⟨x⁴⟩` (quartic osilatörde 1) | CANONICAL |
| quartik süre | `R₄>1/2` **ve** `H/ω<0.1` kesintisiz süre (τ biriminde) | **PROPOSED_DIAGNOSTIC** |
| aktivasyon duyarlılığı | sınıflandırmanın `(x₀,v₀,h)` pertürbasyonlarına tepkisi | **PROPOSED_DIAGNOSTIC** |

## 7. Quadratic vs quartik göreli büyüklük

```
V4/|V2| = x^2 / 2      ->  x = 1'de 0.5 ;  x = √2'de 1 (R₄ = 1/2) ;  x = 5'te 12.5
```

Yani quartik baskınlık `x > √2` demektir; `x ≈ 1` (minimum civarı) tamamen kuadratiktir ve
`⟨w⟩ ≈ 0`.

## 8. Hubble sönümünün rolü

`3H/(2μ)` **tek başına** rejimi belirlemez; ama `ω ~ μ` mertebesinde olduğundan
`3H/(2μ) > 1` pratikte salınımın yokluğu demektir. Kanonik değerler:
`3H_c/(2μ) = 4.286` (yüksek ölçek), `4.29×10⁻⁴` (düşük ölçek kontrolü).

## 9. Threshold-matched koşullar

`main.tex:371`: `Φ_c = E_th/√α`; `Φ_c` türetilmiş değeri `0.9862280831209068 M_Pl`
(`ptum_inflation_background`, `ε_H = 1`). Eşik sonrası doğal durum: `ψ = 0`, `ψ̇ = 0`
(klasik invariant) — kuantum vakum seed'i **değildir** (`quantum_vacuum_seeded=false`).

## 10. İddia edilmeyenler

* quartik rejimin otomatik olduğu,
* inhomojen/kuantum dinamiğin çözüldüğü,
* proxy-fluid kapanışının kanıtlandığı.
