# O4.1 §2 — ψ = 0 Çevresinde Tam Lineer Pertürbasyon Türetimi

**Paket:** `validation/v2.7.3_mathieu_floquet_audit/`
**JSON:** `O41_PSI_EQUATION_SCOPE.json`, `O41_LINEAR_STABILITY.json`
**Etiket:** denklem ve özdeğerler `MATHEMATICALLY_PROVEN`; zaman-bağımlı geçerlilik tartışması `DERIVED_WITH_APPROXIMATIONS`

Bu belge, O4.1 §2'nin tam türetimidir: ψ sektörünün denklemi kaynaktan yeniden kurulur, ψ = 0 çevresinde lineerleştirilir, zamana bağlı katsayılar ayrıştırılır, boyutsuz değişkenler tanımlanır ve büyüme/çürüme koşulları analitik olarak türetilir. **Yerel kararlılık, sonlu-süreli büyüme ve net enerji transferi** baştan sona ayrı kavramlar olarak tutulur.

---

## 1. Kaynaktan denklemin yeniden inşası

### 1.1 Kaynak satır

`ptum_task1_simulation.background_equations` (durum vektörü `y = [Φ, Φ̇, ψ, ψ̇]`) ψ-satırı:

```python
psi_ddot = -3 * H * psi_dot - m_eff_sq * psi - params.lambda_psi * psi ** 3
```

ile

```python
def meff_sq_psi(Phi, params):
    return params.m_psi**2 * (params.alpha * Phi**2 / params.E_th**2 - 1)

def hubble_rate(Phi, Phi_dot, psi, psi_dot, params):
    rho_total = rho_phi(Phi, Phi_dot, psi, params) + rho_psi(Phi, psi, psi_dot, params)
    ...
```

ve `alpha = 2` olduğundan `αΦ²/E_th² = Φ²/Φ_c²`. Dolayısıyla

```
ψ̈ = −3H ψ̇ − m_ψ²(Φ²/Φ_c² − 1) ψ − λ_ψ ψ³
ρ_ψ = ½ψ̇² + ½m_eff²(Φ)ψ² + ¼λ_ψψ⁴
ρ_Φ = ½Φ̇² + V_eff(Φ)
H   = √[(ρ_Φ + ρ_ψ)/3M_Pl²]
```

### 1.2 İki bağımsız doğrulama rotası

**(A) Türev rotası.** Gerçek sağ tarafın merkezi fark Jacobian'ı, `ψ_b = 0`'da üç noktada:

| Φ/Φ_c | J[ψ,ψ̇] | J[ψ̇,ψ] | J[ψ̇,ψ̇] | J[Φ,·ψ] | J[Φ̇,·ψ] | uyuşma |
|---|---|---|---|---|---|---|
| 0.99 | 1.0 | +1.98999999999998e24 | −9775257668.89013 | 0, 0 | 0, 0 | ✓ |
| 1.05 | 1.0 | −1.0249999999999963e25 | −10361533635.94448 | 0, 0 | 0, 0 | ✓ |
| 0.50 | 1.0 | +7.500000000000001e25 | −4954461390.929714 | 0, 0 | 0, 0 | ✓ |

Beklenen değerler: `J[ψ̇,ψ] = −m_eff²`, `J[ψ̇,ψ̇] = −3H`, `J[ψ,ψ̇] = 1`. Üçü de 1e-6 bağıl tolerans içinde sağlanır (`matches_linear_equation: true`, üç nokta).

**(B) Artık rotası (türevsiz).** Yeniden kurulan satır, kaynağın döndürdüğü değere **tam olarak** eşittir — `max_relative_residual = 0.0`, beş noktada (`ψ_b = 0, 1e12, −3e12, 5e12`, `ψ̇_b` dahil). Bu rota `ψ_b ≠ 0` bölgesini de kapsar ve hiçbir çıkarma yapmadığı için kayıp-önem sorunu yaşamaz.

**(Neden A rotası `ψ_b ≠ 0`'da kullanılmadı — kayıt).** `ψ_b = 1e12`'de `ψ̈`'nin baskın terimi `m_eff²ψ_b = 1.99e36`; float64'ün bu terimdeki çözünürlüğü `4.42e20`. Çözülmek istenen sinyal `3H·h = 9.78e15` (`h = 1e6`). Oran `2.2e-5 ≪ 1` ⇒ türev temsil edilemez, merkezi fark tam `0.0` döner. Bu, denklemin değil, 19 mertebe yayılan boyutlu bir artığın türevlenmesinin sınırıdır; rota B aynı içeriği kapsar.

### 1.3 ψ = 0 değişmezliği

`S = {ψ = ψ̇ = 0}` üzerinde:

```
dψ/dt  = ψ̇ = 0
dψ̇/dt = −3H·0 − m_eff²·0 − λ_ψ·0 = 0
```

Φ-satırları `ψ²` üzerinden bağlanır (`Φ̈ ∋ (α m_ψ²/E_th²)Φψ²`), yani `S`'te kaybolur; `H` de `ρ_ψ = 0` ile yalnız `ρ_Φ`'dir. Dolayısıyla `S` değişmezdir — her `(Φ, Φ̇)` ve her parametre noktası için. **Bu, komşu yörüngelerin yakınsadığı anlamına gelmez**; yalnızca tam sıfırın sıfır kaldığını söyler. Ölçüm: 14 noktada `ψ̈ = 0.0` tam.

**Model sınırı (kayıt):** `V_eff(0) = 0` olduğundan `Φ = 0, Φ̇ = 0` noktasında `ρ_total = 0` olur ve `hubble_rate` açıkça hata fırlatır. Modelin boşluğu sıfır enerji yoğunluğundadır; tamamen yerleşmiş bir `Φ` boş evren demektir. Bu, "yerleşmiş" dilinin geç-geçmişe doğru zorlanamayacağını gösterir.

---

## 2. Pertürbasyon açılımı

`ψ = ψ_b + δψ`, `ψ̇ = ψ̇_b + δψ̇` yazalım. `ψ_b ≡ 0` (sıfır-tohum kolu) veya genel bir arkaplan değeri olabilir. `δψ`'nin birinci mertebesi:

```
δψ̈ = −3[δH·ψ̇_b + H δψ̇] − [δm_eff²·ψ_b + m_eff² δψ] − 3λ_ψψ_b² δψ
```

`δm_eff² = 0` (yalnız `Φ`'ye bağlı, `ψ`'ye değil). Kalan `δH`:

```
δH = (∂H/∂ψ) δψ + (∂H/∂ψ̇) δψ̇ = [ (m_eff²ψ_b + λ_ψψ_b³) δψ + ψ̇_b δψ̇ ] / (6H M_Pl²)
```

### 2.1 Sıfır tohum çevresinde tam sonuç

`ψ_b = ψ̇_b = 0` koyulunca `δH = 0` **tam olarak** ve:

```
δψ̈ + 3H δψ̇ + m_eff²(Φ) δψ = 0
```

**Kritik nokta:** Hubble sürtünmesi lineer denkleme **dahildir** ve ihmal edilmemiştir; `δH` teriminin düşmesi bir ihmal değil, sıfır-tohum arkaplanında `ρ_ψ`'nin ikinci mertebe olmasının *kesin* sonucudur.

### 2.2 Sıfırdan farklı arkaplan

`ψ_b ≠ 0`'da denklem

```
δψ̈ + [3H + (3ψ̇_b²)/(6H M_Pl²)] δψ̇ + [m_eff² + 3λ_ψψ_b² + 3ψ̇_b(m_eff²ψ_b + λ_ψψ_b³)/(6H M_Pl²)] δψ = 0
```

olur. `3λ_ψψ_b²` terimi, kuyunun eğriliğinin arkaplan alanı tarafından kaydırılmasıdır; `H`-düzeltmeleri `M_Pl²` ile bastırılmıştır. Bu denklem **P01'in sıfır-tohum kolunda kullanılmaz**; yalnızca sıfır-tohum sonucunun hangi noktaya kadar "genel" olduğunu göstermek için yazılmıştır.

### 2.3 Operatör

```
L = d²/dt² + 3H d/dt + m_eff²(Φ(t)),      L δψ = 0
```

Homojen (`k = 0`) mod için. Genel eğri durumda `k²/a²` terimi eklenir; bu çözücüde böyle bir serbestlik derecesi **yoktur** (kayıt: `does_not_apply_to`).

---

## 3. Zamana bağlı katsayılar

`Φ(t)` çözücüde `Φ̈ + 3HΦ̇ + V_eff'(Φ) = (α m_ψ²/E_th²)Φψ²` ile evrilir; sıfır tohumda son terim yoktur ve `Φ` kendi kendine kapalıdır. `Φ_c` geçişinden sonra `Φ` kuyuya düşer ve salınır:

```
Φ(t) ≈ A_Φ sin(m_Φ t),   m_Φ² = 2λ_φV₀/M_Pl²
```

dolayısıyla

```
m_eff²(Φ(t)) = m_ψ²(A_Φ² sin²(m_Φt)/Φ_c² − 1) = ω̄² + Δω² cos 2m_Φt
```

`ω̄² = m_ψ²(ρ_A²/2 − 1)`, `Δω² = −m_ψ²ρ_A²/2`, `ρ_A = A_Φ/Φ_c`. Bu, §3'ün Mathieu formuna giriştir; burada yalnız katsayının **periyodik** olduğu ve periyodun `π/m_Φ` (yani `cos 2m_Φt`'nin periyodu) olduğu kaydedilir.

---

## 4. Boyutsuzlaştırma

Üç doğal ölçek vardır ve üçü de kullanılır:

| Değişken | Tanım | Kullanıldığı yer |
|---|---|---|
| `z = m_Φ t` | Mathieu zamanı | §3, `x'' + (a − 2q cos 2z)x = 0` |
| `τ = μ t`, `μ² = \|m_eff²(0.99Φ_c)\| = 0.0199 m_ψ²` | kodun değişkeni | `t = 20/μ`, `ψ₀² = μ²/λ_ψ` |
| `x = ψ/ψ₀` | alan | büyüme ölçeği |

`Φ`-denkleminde (`τ` ile):

```
x'' + (3H/μ) x' + (m_eff²/μ²) x = 0
```

Kodun kullandığı `μ` (`m_ψ` değil!) önemlidir: `μ = 0.1411 m_ψ` olduğu için `3H/μ` katsayısı `3H/m_ψ`'den 7 kat büyüktür — bu, §4'teki marj tartışmasının köküdür.

---

## 5. Büyüme ve çürüme koşulları

### 5.1 Dondurulmuş katsayı analizi

Katsayılar bir salınım boyunca yavaş değişiyorsa (geçerlilik: §4.3), her an için karakteristik polinom

```
λ² + 3Hλ + m_eff²(Φ) = 0   ⇒   λ± = ½(−3H ± √(9H² − 4m_eff²))
```

| Durum | Koşul | Kökler | Yorum |
|---|---|---|---|
| Yerel kararlı | `m_eff² > 0` (`\|Φ\| > Φ_c`) | ikisi de negatif | sönüm |
| Marjinal | `m_eff² = 0` (`\|Φ\| = Φ_c`) | `0`, `−3H` | sınır |
| Yerel kararsız | `m_eff² < 0` (`\|Φ\| < Φ_c`) | biri pozitif | büyüme |

Pozitif kök: `γ = ½(−3H + √(9H² + 4|m_eff²|))`, iki temiz limit:

```
|m_eff| ≫ H :   γ = |m_eff| − 3H/2 + O(H²/|m_eff|)        (underdamped / tachyon)
|m_eff| ≪ H :   γ = |m_eff|²/(3H) + O(|m_eff|⁴/H³)        (overdamped / Hubble-friction limited)
```

Ölçülen özdeğerler (m_ψ = 1e13, V₀ = 1e58 sabit):

| Φ/Φ_c | m_eff² (GeV²) | λ₊ (GeV) | λ₋ (GeV) | yerel |
|---|---|---|---|---|
| 1.05 | +1.025e25 | −4.936e9 | −4.936e9 | kararlı |
| 1.00 | 0 | 0 | −9.873e9 | marjinal |
| 0.90 | −1.900e25 | **+4.354e12** | −4.364e12 | kararsız |
| 0.50 | −7.500e25 | **+8.655e12** | −8.665e12 | kararsız |
| 0.00 | −1.000e26 | **+9.995e12** | −1.0005e13 | kararsız |

`Φ = 0.9Φ_c`'de `γ/|m_eff| = 4.354/4.359 = 0.999`; `Φ = 0`'da `9.995/10.0 = 0.9995`. Yani ızgaranın geçiş bölgesi underdamped rejimindedir — `γ ≈ |m_eff|` yaklaşımı iyi, ama **genel geçerli değil**: aşırı-sönümlü köşede (`m_ψ/H = 0.03`) `γ = m²/(3H)` olur ve `γ ≈ m` varsayımı 30 kat yanılır. Bu, O4'ün `G` hesabındaki C2 düzeltmesinin kaynağıdır.

### 5.2 Üç kavram — kesin ayrım

**(1) Yerel kararlılık.** Dondurulmuş lineerleştirmenin en büyük özdeğerinin işareti. Bir parametre noktasının evet/hayır özelliğidir; **içinde zaman yoktur**. `m_eff² < 0` olan her noktada yerel olarak kararsızdır — istisnasız, ızgarada 45/45.

**(2) Sonlu-süreli büyüme.** Pencere üzerinden birikmiş üs:

```
G = ∫_{t_i}^{t_f} γ(t) dt,      genlik ∝ e^{G}
```

`G` hem pencereye hem `Φ(t)`'ye bağlıdır. Yerel hız küçükken `G` büyük olabilir (uzun pencere) veya tersi. §4'teki `G ∈ [1.436, 141.8]` bu niceliktir.

**(3) Net enerji transferi.** Gerçekten ψ sektörüne geçen enerji:

```
Δρ_ψ = ρ_ψ(t_f) − ρ_ψ(t_i),      ρ_ψ = ½ψ̇² + ½m_eff²ψ² + ¼λ_ψψ⁴
```

Tohum, doyum ve geri-tepki ister; `|V_min| = m_ψ⁴/(4λ_ψ)` ile sınırlıdır. **Bir üs transfer değildir:** sıfırdan başlayan bir yükselteç, üssü `10³` de olsa sıfır enerji taşır. Bu üçü karıştırıldığında "pompa kararsızlık üretiyor ⇒ enerji aktarılıyor" gibi geçersiz bir çıkarım doğar; O4.1 bunu hiçbir yerde yapmaz.

---

## 6. Geçerlilik koşulları

| Yaklaşım | Koşul | Bu ızgarada |
|---|---|---|
| Dondurulmuş katsayı | `\|d ln m_eff²/dt\| ≪ \|m_eff\|` | underdamped köşede iyi; aşırı-sönümlü köşede `H` baskın olduğu için dejenere |
| Adiyabatik ortalama | `m_Φ ≫ \|m_eff\|` | ızgarada `m_Φ/m_ψ` 1e-3–1e3 arası: **her yerde sağlanmaz** |
| Periyodik katsayı | `\|d ln ρ_A/dt\| ≪ m_Φ` | `exp(−3πH/m_Φ) = 0.0229`/periyot ⇒ ≲ 1 salınım |
| `δH = 0` | `ψ_b = ψ̇_b = 0` | tam (ihmal değil) |
| Homojen `k = 0` | çözücüde `k` yok | tam |

---

## 7. Bu bölümün etiketleri

| Alt-sonuç | Etiket |
|---|---|
| ψ-denkleminin yeniden inşası (rota A) | `MATHEMATICALLY_PROVEN` |
| ψ-denkleminin yeniden inşası (rota B, artık = 0) | `MATHEMATICALLY_PROVEN` |
| ψ=0 değişmezliği | `MATHEMATICALLY_PROVEN` |
| Lineer operatör ve özdeğer formülü | `MATHEMATICALLY_PROVEN` |
| Blok-üçgensellik (`δH = 0`) | `MATHEMATICALLY_PROVEN` |
| Üç kavramın ayrımı | `MATHEMATICALLY_PROVEN` |
| Dondurulmuş-katsayı geçerliliği | `DERIVED_WITH_APPROXIMATIONS` |
| `ψ_b ≠ 0` genel denklemi | `ANALYTICALLY_DERIVED` (kullanılmadı, kayıt amaçlı) |
