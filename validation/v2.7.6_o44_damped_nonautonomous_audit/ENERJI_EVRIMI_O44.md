# O4.4 — A2: Enerji Evrimi, Belirlilik ve Lyapunov (Durum) Normu

**Kapsam.** `E_ψ = ½ψ̇² + ½m_eff²ψ²` için `dE_ψ/dt` türetimi, sönüm ile zamana bağlı kütle katkılarının
ayrılması, `m_eff² < 0` iken `E_ψ`'nin **pozitif belirli olmadığının** kanıtı, pozitif belirli bir norm
(Lyapunov fonksiyonu) tanımı ve bunun **fiziksel enerji olmadığının** açık beyanı.
Kaynak: `O44_A_DAMPING.json`, `O44_ENERGY.json`.

**Etiket:** türetmeler `MATHEMATICALLY_PROVEN`; ölçümler `NUMERICALLY_REPRODUCED`.

---

## 1. Türetme

`E_ψ` tanımı (kaynak `rho_psi`'nin kübik olmayan kısmı):

```
E_ψ = ½ ψ̇² + ½ m_eff²(Φ) ψ²
```

Zaman türevi, `ψ̈ = −3Hψ̇ − m_eff²ψ` (doğrusal) kullanılarak:

```
dE_ψ/dt = ψ̇ ψ̈ + ½ ṁ_eff² ψ² + m_eff² ψ ψ̇
        = ψ̇ (−3Hψ̇ − m_eff²ψ) + ½ ṁ_eff² ψ² + m_eff² ψ ψ̇
        = −3 H ψ̇²  +  ½ ṁ_eff² ψ²
```

Sembolik doğrulama (`symbolic_energy_evolution.linear`):

```
−3H ψ̇² + (1/2)(dm_eff²/dt) ψ²
```

Kuvartik terim korunduğunda (`ψ̈ = −3Hψ̇ − m_eff²ψ − λ_ψψ³`):

```
dE_ψ/dt = −3H ψ̇² + ½ ṁ_eff² ψ² − λ_ψ ψ³ ψ̇
```

**İki katkı ayrı ayrı:**

| Katkı | İfade | İşaret | Yorum |
|---|---|---|---|
| Sönüm | `−3Hψ̇²` | `≤ 0` (H > 0 için kesin negatif) | geri döndürülemez kayıp; Φ sektörüne de, ψ sektörüne de gitmez, genişlemeye gider |
| Değişim | `½ ṁ_eff² ψ²` | `sign(ṁ_eff²)` | **tek** sektörler-arası kanal (O4.3'ün `Q`'su) |

## 2. `E_ψ` pozitif belirli değildir

`m_eff² < 0` iken:

```
E_ψ = ½ψ̇² − ½|m_eff²|ψ²
```

Karşı örnek: `ψ̇ = 0`, `ψ ≠ 0` seçilirse `E_ψ = ½m_eff²ψ² < 0`. Dolayısıyla `E_ψ` **belirsiz** (indefinite)
bir kuadratik formdur; tachyonik fazda "enerji" olarak adlandırılamaz. `E_ψ < 0` ne korunmuş bir nicelik ne de
bir alt sınırdır.

Ölçüm (`O44_ENERGY.json`): temsili satırda (V₀ = 1e63, m_ψ = 1e13, λ = 0.01) `E_ψ`, muhasebe penceresinin
**%91.9**'unda negatiftir. Yani "negatif enerji" istisna değil, kuraldır.

## 3. Pozitif belirli norm (Lyapunov fonksiyonu) — ve fiziksel enerji olmadığı

Pozitif belirli, sabit `κ₀ > 0` ile tanımlı durum normu:

```
W(t) = κ₀² ψ² + ψ̇²  > 0   (ψ, ψ̇) ≠ (0,0) için
```

`v = (κ₀ψ, ψ̇)` yazılırsa `v̇ = B v`, `B = [[0, κ₀], [−m_eff²/κ₀, −3H]]`. `Ŵ = 2 vᵀ S v` ile
`S = (B + Bᵀ)/2`, ve `λ_max(S) = μ(κ₀)`:

```
μ(κ₀, H, m²) = ½ ( −3H + √( 9H² + (κ₀ − m²/κ₀)² ) )
```

**Grönwall (logaritmik norm) eşitsizliği** — her **sabit** `κ₀ > 0` için, keyfî `H(t)`, `m²(t)` ile:

```
Ŵ ≤ 2 μ(κ₀, t) W   ⟹   ‖v(t)‖ ≤ ‖v(0)‖ exp( ∫₀ᵗ μ(κ₀, t′) dt′ )
```

`κ₀` üzerinden infimum (`symbolic_log_norm`): durağan nokta `κ₀ = √|m²|` ve

* `m² < 0` için `inf_{κ₀} μ = ½(−3H + √(9H² + 4|m²|)) ≡ γ(H, |m²|)` — yani **sönümlü büyüme oranının
  kendisi** (`optimum_equals_gamma_for_m2_negative = True`);
* `m² > 0` için `inf_{κ₀} μ = 0` (`stable_branch_gives_zero = True`) — yani "ağırlıklı norm büyümez".

`κ₀`'nın **sabit** olması zorunludur: `κ₀ = κ₀(t)` seçilirse normun kendisi zamana bağlı olur ve `Ŵ`'ye ek bir
terim girer; bu durumda noktasal olarak optimal `∫γ dt` bir **kestirim** olur, teorem olmaz. Bu ayrım
`O44_METHODS.json` ve ana raporda ayrıca vurgulanır.

**Açık beyan.** `W` bir **durum normudur**, fiziksel enerji değildir. `m_eff² < 0` iken `W`, `E_ψ`'nin
mutlak değerine eşit değildir (`ψ̇ = 0` için `W = κ₀²ψ²`, `E_ψ = ½m_eff²ψ²`); `W` yalnızca `(ψ, ψ̇)`'nin
büyüklüğünü ölçer ve büyüme sınırlarını türetmek için kullanılır. Raporda hiçbir yerde `W`'nin büyümesi
"enerji kazancı" olarak okunmaz.

## 4. Wronskian karşılıklılığı

İki bağımsız çözüm `ψ₁, ψ₂` için `W_r = ψ₁ψ̇₂ − ψ₂ψ̇₁`:

```
dW_r/dt = −3 H W_r    ⟹    W_r = W_r(0) a^(−3)
```

Sembolik çıktı: `3(−ψ₁ψ̇₂ + ψ₂ψ̇₁)H`, `identity_holds = True`.

**Sonuç.** Bir çözüm `e^G` gibi büyürse, bağımsız ikincisi en az `e^(−G) a^(−3)` gibi söner: **ikinci bir
büyüyen mod yoktur**. Bu, "büyüme iki kanaldan mı geliyor?" sorusunu tek kanala indirger.

## 5. Enerji muhasebesi — sayısal kimlik doğrulaması

Muhasebe penceresi (`T_c = min(T, 6/γ_ref)`, tam pencerenin %4.9'u) üzerinde `ψ` denklemi, ek durum
değişkenleriyle (`∫3Hψ̇²dt`, `∫Q dt`) birlikte entegre edildi:

```
E_ψ(T_c) − E_ψ(0) = −3∫₀^{T_c} H ψ̇² dt + ∫₀^{T_c} Q dt
```

Ölçülen kalıntı: `4.9e+40` mutlak, ancak `|E_ψ|` ölçeğine göre **bağıl kalıntı `1.01e−13`**. Yani kimlik
entegrasyon doğruluğu mertebesinde sağlanır (`NUMERICALLY_REPRODUCED`).

Beş ayrı nicelik aynı satır için (V₀ = 1e63, m_ψ = 1e13, λ = 0.01):

| Nicelik | Değer | Pencere |
|---|---|---|
| genlik büyümesi `ln|ψ(T)|/|ψ(0)|` | **2.71** | muhasebe (6 e-kat) |
| durum normu büyümesi `ln‖v(T)‖/‖v(0)‖` | **2.98** | muhasebe |
| sektör enerjisi oranı `E_ψ(T)/E_ψ(0)` | **−2427** (negatif!) | muhasebe |
| genlik büyümesi (tam pencere, temel matris) | **134.35** | tam pencere |
| durum normu büyümesi (tam pencere) | **135.51** | tam pencere |
| `ψ̇` büyümesi (`ψ̇₀` tohumlu, tam pencere) | **105.15** | tam pencere |

Bu tablo O4.4'ün "beş nicelik birbirinin yerine geçmez" tezinin sayısal kanıtıdır: aynı satırda genlik
büyümesi 134 e-kat iken sektör enerjisi oranı **negatiftir** ve `ψ̇` büyümesi genliğinkinden 29 e-kat
küçüktür. `|ψ|` büyürken `E_ψ`'nin azaldığı aralık sayısı: **5185 / 6000**.

## 6. Varsayımlar ve geçerlilik

| Varsayım | İfade | Not |
|---|---|---|
| Doğrusal ψ | `λ_ψψ³` yok | kuvantik korunursa `−λ_ψψ³ψ̇` eklenir; `|ψ| < |ψ_min|` iken ihmal edilebilir |
| Sabit `κ₀` | Grönwall için zorunlu | zamana bağlı `κ₀` teoremi bozar |
| `H > 0` | sönüm işareti | `H < 0` (büzülen faz) için `−3Hψ̇² > 0` olur, sönüm **kaynak** olur |
| Reel katsayılar | `H, m_eff² ∈ ℝ` | kompleks kütle (yeni terim) kapsam dışı |
| `W` fiziksel enerji değil | norm | bkz. §3 |

**Karşı örnek (sınır).** `ψ̇ = 0`, `m_eff² < 0`, `ṁ_eff² = 0` durumunda `dE_ψ/dt = 0` ama `W` büyür; yani
"sabit negatif kütle" durumunda enerji aktarımı **tanım gereği sıfırdır** ama büyüme vardır. Bu, genlik
büyümesinden aktarım çıkarsamanın neden yasak olduğunun en yalın kanıtıdır.

## 7. Sonuç

1. `dE_ψ/dt = −3Hψ̇² + ½ṁ_eff²ψ²` (kuvartikle birlikte ek terim) — `MATHEMATICALLY_PROVEN`.
2. `E_ψ`, `m_eff² < 0` iken belirsizdir ve pencerenin %92'sinde negatiftir — "fiziksel enerji" değildir.
3. Pozitif belirli `W = κ₀²ψ² + ψ̇²` ve Grönwall üst sınırı geçerlidir; optimum `κ₀ = √|m²|` tam olarak
   `γ(H, |m²|)`'yi verir — `MATHEMATICALLY_PROVEN`. `W` fiziksel enerji **değildir**.
4. İkinci bir büyüyen mod yoktur (Wronskian `∝ a^(−3)`).
5. Enerji kimliği sayısal olarak `1e−13` bağıl doğrulukla sağlanır; beş nicelik birbirinden ayrışır.
