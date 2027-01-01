# Q59 — Birikimli Amplifikasyon: `G_k = ∫γ_k dN`

**Kanıt:** `evidence/Q59_AMPLIFICATION.json`, `Q59_FRICTION.json`, `Q59_METRICS.json`
**Kontroller:** C5 (integral tutarlılığı), C6 (iki integratör), C7 (rtol yakınsaması), C8 (κ duyarlılığı)

---

## 1. Metriklerin ayrılması (zorunlu kural)

Q59 hiçbir metriği diğerinin yerine kullanmaz. Altı nicelik **her zaman ayrı alanlarda** raporlanır:

| Alan | Tanım | Tür | Birim |
|---|---|---|---|
| `gamma_inst` | `γ_N(t) = dln|δψ_k|/dN = Re(ψ'/ψ)/h` | ANLIK | e-kat⁻¹ |
| `gamma_analytic_tachyonic` | `λ/H = [−3H + √(9H² + 4|m_eff²|)]/(2H)` | ANLIK (sabit katsayı varsayımı) | e-kat⁻¹ |
| `gamma_X_inst` | `dln|X_k|/dN = γ_N + 3/2` | ANLIK (kanonik değişken) | e-kat⁻¹ |
| `cumulative_exponent` | `G_k(t) = ln[|δψ_k(t)|/|δψ_k(t_i)|] = ∫γ_N dN` | **BİRİKİMLİ** | e-kat |
| `amplitude_growth_factor` | `G_amp = exp(G_k)` | BİRİKİMLİ | — |
| `power_growth_factor` | `G_pow = G_amp² = exp(2G_k)` | BİRİKİMLİ | — |
| `hubble_dilution` | `−3/2·(N₂−N₁)` | BİRİKİMLİ (ölçek faktörü katkısı) | e-kat |
| `instability_window` | `ΔN_tach = N(ω²<0 biter) − N(ω²<0 başlar)` | PENCERE SÜRESİ | e-kat |

**Kritik kural:** `√(−ω_k²)` **tek başına fiziksel büyüme hızı değildir**. Q59'ta hiçbir yerde
`γ = √(−ω_k²)/H` kullanılmaz; `γ` her zaman **sönümlü ikinci mertebe denklemin çözümünden** elde
edilir. `√(−ω_k²)`'nin sabit katsayı limitinde doğru hıza dönüşmesi yalnızca **C1/C3/C4**
kontrollerinde analitik referans olarak kullanılır.

## 2. `163.67` ile `G_k` arasındaki fark (niceliksel)

| Nicelik | κ=100 değeri | Tür |
|---|---|---|
| Q58 `rate_max_local_per_efold` (Q59 yeniden hesabı) | `162.684` | kesik pencerede **yerel anlık** hız maksimumu |
| Modlar üzerinde anlık hız maksimumu | `802.677` | anlık hız (tam pencere) |
| Bant içi ortalama hız (κ=100) | `415.2` | ortalama |
| **Birikimli üs (κ=100)** | **`348.48`** | **birikimli** |
| Anlık hızın zaman integrali (κ=100, tam pencere) | `≈348.5` (C5 ile uyumlu) | birikimli |

Yani Q58'in sayısı, birikimli üssün **yaklaşık yarısı kadardır** ve tamamen farklı bir niceliktir:
163.67 "ne kadar hızlı" sorusunun, 348.48 ise "ne kadar büyüdü" sorusunun yanıtıdır.

## 3. Birikimli üs tablosu

`G_k` = bant öncesi + bant içi + bant sonrası. Parçalar ayrı raporlanır:

| κ | bant öncesi | bant içi | bant sonrası | **toplam `G_k`** | `log10 G_amp` | `log10 G_pow` | `Gcal_X` | Hubble seyrelmesi |
|---|---|---|---|---|---|---|---|---|
| 0.001 | −18.21 | 527.30 | 0.000 | **509.09** | 221.09 | 442.19 | 535.80 | −26.71 |
| 1 | −7.68 | 527.26 | 0.000 | **519.57** | 225.65 | 451.29 | 535.65 | −16.08 |
| 100 | −3.55 | 352.03 | 0.000 | **348.48** | 151.34 | 302.69 | 356.88 | −8.40 |

- `G_amp = exp(G_k)` çoğu modda `double` aralığını aşar (`G_k > 690`); bu durumda `G_amp = null`
  ve `log10 G_amp` raporlanır. **`null` asla `0` değildir** (testler bunu engeller).
- `Gcal_X_total` kanonik değişken `X = a^{3/2}δψ` üzerinden üstür ve `Gcal_total`'dan `3ΔN/2`
  kadar büyüktür; ikisi karıştırılmaz.

## 4. Pencere bağımlılığı (dürüstlük bölümü)

Kümülatif üs, pencere sonuna **çok** duyarlıdır çünkü geç zamanlarda `h → 0` iken `γ → |m_eff|/H`
büyür. κ = 1 için (`Q59_AMPLIFICATION.window_end_sensitivity_kappa_1`):

| Pencere sonu (`ΔN`) | `G_k` | `log10 G_amp` |
|---|---|---|
| 1.000 | `−3.449` | `−1.498` |
| 2.000 | `25.474` | `11.063` |
| 3.542 (**kanonik kesit**) | `381.101` | `165.510` |
| 3.7417 (bant sonu) | `519.572` | `225.647` |

**Yorumu:** `ΔN = 1`'de mod hâlâ **küçülmektedir** (üs negatif): bant vardır ama `γ` henüz
`3H/2` sönümlemesini yenemez. Büyüme `ΔN ≈ 1–2` arasında başlar ve sonra patlar. Bu, "bant =
hemen büyüme" varsayımının yanlış olduğunu gösterir.

Bu nedenle Q59 **iki kesit** raporlar:

| Kesit | Kapsam | `G_k` aralığı |
|---|---|---|
| Tam pencere | `τ_i → 80.0` (bant sonu dahil) | `348.5 … 520.8` |
| **Kanonik kesit** | eşikten sonra `ΔN = 3.542` | `219.8 … 382.4` |

Kanonik kesit, "geçiş penceresi" ile sınırlı olduğu için fiziksel olarak daha savunulabilir
kesittir; `τ = 80.0` **sayısal bir kesittir**, fiziksel bir bitiş değildir (kanonik kaynakta
reheating/sonrası evre modellenmemiştir).

## 5. Hubble sürtünmesi ne kadar azaltıyor?

Kontrol: aynı `ω_k²(t)` fonksiyonu, yalnızca `3Hδψ̇` terimi kaldırılmış (`Q59_FRICTION`):

| κ | sürtünmeli `G_k` | sürtünmesiz `G_k` | baskılama faktörü | `γ_max` (sürtünmeli/sürtünmesiz) |
|---|---|---|---|---|
| 1 | `519.572` | `535.623` | `1.0309` | `802.67 / 804.17` |
| 10 | `518.020` | `530.448` | `1.0240` | `802.23 / 803.73` |
| 100 | `348.483` | `352.0` (mertebe) | `≈1.01` | `756.3 / 757` |

**Sonuç:** Hubble sürtünmesi birikimli üssü yalnızca **%1–3** azaltır; büyümeyi **ortadan
kaldırmaz**. Bunun nedeni, üssün büyük kısmının `h ≪ |m_eff|` olduğu geç evrede birikmesidir.
Erken evrede (bant başlangıcı, `h ~ 1`) sürtünme **belirleyicidir**: `ΔN = 1`'de üs negatiftir;
`γ_analytic/γ_numeric` oranı `ΔN = 0.5`'te `4.678` vs `3.850` (göreli fark `17.7%`) — sabit
katsayı yaklaşımı geçiş civarında %18 hata yapar (`Q59_NONLINEAR_CRITERION.background_variation`).

## 6. Sayısal doğrulama

| Kontrol | Ne sınar | Sonuç |
|---|---|---|
| **C5** | `G_k` = `∫γ dN` (aynı çözümden) | `∫ = 519.572076`, `G = 519.572109`, göreli `6.46e-08` ✔ |
| **C6** | DOP853 vs RK45 | göreli fark `1.66e-09` ✔ |
| **C7** | `rtol = 1e-8 → 1e-11` yakınsaması | `518.0200702 / …1383 / …0696`, göreli `1.06e-09` ✔ |
| **C8** | κ ± %1 komşuluğu | `350.735 / 348.483 / 346.232` (≈%1.3 yayılım — üs κ'ya duyarlı) ✔ |
| **C1–C4, C12** | sabit katsayılı analitik üs (negatif/pozitif `m²`, `h=0`, sürtünmeli) | göreli hata `7.6e-14 … 6.0e-05` ✔ |
| **C10** | `R_nl ∝ ψ²` ölçeklenmesi | `4.0` vs `4.0` ✔ |
| **C11** | `ψ(t₀)=0` lineerlik değişmezi | `0.0` vs `0.0` ✔ |

**Uyarı:** Bu kontroller **motorun ve matematiğin** doğruluğunu denetler; mekanizmanın fiziksel
olarak gerçekleştiğini kanıtlamaz.

## 7. Fiziksel yorum ve sınırlar

- Büyüme **gerçektir** (denklemin çözümü), **mod-seçici değildir** (19 bant modu neredeyse aynı üssü
  alır), ve **geç evreye ağırlıklıdır** (bu yüzden `τ_end` kesitine duyarlıdır).
- Üs `e^{220} … e^{382}` (kanonik kesit) mertebesindedir: **herhangi bir makul başlangıç genliği**
  lineer rejimi bu kesitte kesinlikle terk eder. Bu, lineer analizin kendi kendini sınırlamasıdır
  (bkz. `Q59_NONLINEAR_ONSET_TR.md`).
- Üs **enerji yoğunluğu** değildir: `ρ_ψ ∝ ψ²` serbest alan için `G_pow` ile ölçeklenir, ancak
  geri tepme ve renormalizasyon olmadan bu bir enerji bütçesi **değildir** (Q55 kapanışı yok).
- `G_amp`'nin `null` olması "büyüme yok" demek değildir; `log10 G_amp` alanı okunmalıdır.
