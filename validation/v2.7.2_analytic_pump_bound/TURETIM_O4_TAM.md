# O4 — Tam Matematiksel Türetim

Bu belge her denklemi sırayla kurar ve **kaynağını** verir. Numaralandırma `(D1)`, `(D2)`… şeklindedir ve
diğer O4 belgeleri bu numaralara atıf yapar. Hiçbir sonuç yalnızca benzetme yoluyla devralınmaz.

---

## §1 Kaynak teori

### 1.1 Eylem ve işaret konvansiyonu — (D1)

```
S = ∫ d⁴x √(−g) [ M_Pl²R/2 − ½(∂Φ)² − ½(∂ψ)² − V_eff(Φ) − U_int(Φ,ψ) − ¼λ_ψψ⁴ ]           (D1)
```

- İşaret: **(−,+,+,+)**, uzaysal düz FRW. Kaynak: `ptum_task1_simulation.background_equations` docstring'i
  ve `hubble_rate` (pozitif `ρ` varsayımı), `M_PL = 2.435e18` GeV.
- **Doğrulama testi:** kinetik terimler kanonik (+½ işaretli), potansiyel `−V` olarak girer; `p = ½ϕ̇²−V`
  kodu (`pressure_phi`, `pressure_psi`) bu işaretle tutarlıdır. `ρ_ψ` içinde kuplaj terimi **bir kez**
  sayılır (`rho_psi` docstring: "the interaction potential is assigned once, to ψ").

### 1.2 Potansiyeller — (D2)

```
V_eff(Φ) = V₀ (1 − exp(−λ_φΦ²/(2M_Pl²)))                          [veff_phi]
m_eff²(Φ) = m_ψ² (α Φ²/E_th² − 1) = m_ψ² (Φ²/Φ_c² − 1)            [meff_sq_psi]
V_ψ(Φ,ψ) = ½m_eff²(Φ)ψ² + ¼λ_ψψ⁴
U_int = ½ (α m_ψ²/E_th²) Φ²ψ²                                      (D2)
α ≡ (E_th/Φ_c)²,  Φ_c = 0.9862280831209068 M_Pl
```

**Quartic etkileşimin tam biçimi budur:** `α m_ψ²Φ²ψ²/(2E_th²)` — ψ'de **çift kuvvet**, Φ'de **çift
kuvvet**, ayrıca `λ_ψψ⁴` kendi kendine etkileşim. Başka hiçbir quartic terim kodda yoktur
(`grep "psi\*\*4"` → yalnızca `psi_excitation_potential`, `rho_psi`, `pressure_psi`, `compute_quartic_*`).

### 1.3 Hareket denklemleri — (D3)

```
Φ̈ + 3HΦ̇ + dV_eff/dΦ + (α m_ψ²/E_th²) Φ ψ² = 0                     (D3a)
ψ̈ + 3Hψ̇ + m_eff²(Φ) ψ + λ_ψψ³ = 0                                 (D3b)
H² = (ρ_Φ + ρ_ψ)/(3M_Pl²)                                          (D3c)
ρ_Φ = ½Φ̇² + V_eff,  ρ_ψ = ½ψ̇² + ½m_eff²ψ² + ¼λ_ψψ⁴
```

**Bağımsız türetme kontrolü.** (D3a,b) `S`'den Euler–Lagrange ile: `∂_μ(√−g g^{μν}∂_νΦ) = −√−g ∂V/∂Φ`.
FRW'de `□Φ = Φ̈ + 3HΦ̇`. `∂V/∂Φ = dV_eff/dΦ + (αm_ψ²/E_th²)Φψ²` → (D3a) ✓. `∂V/∂ψ = m_eff²ψ + λ_ψψ³` →
(D3b) ✓. **Kodun kendisiyle karşılaştırma:** `background_equations` satırları birebir (D3a,b); `÷` işareti
farkı yok; `dveff_dphi` analitik türev: `2V₀λ_φΦ/M_Pl²·exp(−λ_φΦ²/2M_Pl²)` ✓.

### 1.4 Boyutlar

`[Φ]=[ψ]=GeV`, `[Φ̇]=GeV²`, `[V]=GeV⁴`, `[m]=GeV`, `[λ]=0`, `[α]=0`, `[H]=GeV`, `[t]=GeV⁻¹`. Tam tablo:
`BOYUT_ANALIZI_TABLOSU_O4.md`.

### 1.5 Yaklaşımlar ve ihmal edilen terimler

`VARSAYIMLAR_O4.md`'de 11 kalem. En kritik üçü: **homojen kesiklik** (k-modları yok), **klasik**
(`quantum_vacuum_seeded = False`), **geri tepme yok**.

---

## §2 Sıfır-tohum teoremi

### 2.1 İfade — (D4)

> `ψ(t) ≡ 0` ve `ψ̇(t) ≡ 0` olsun. O zaman (D3b)'nin sağ tarafı **her t ve her Φ(t), Φ̇(t)** için tam olarak
> sıfırdır; dolayısıyla `ψ ≡ 0` **tam bir çözümdür**.

### 2.2 Kanıt

(D3b)'nin sağ tarafı:

```
R_ψ = −3H ψ̇ − m_eff²(Φ) ψ − λ_ψψ³                                                  (D4a)
```

`ψ = ψ̇ = 0` konulunca **üç terim de** bağımsız olarak sıfırdır: birincisi `ψ̇` ile, ikincisi `ψ` ile,
üçüncüsü `ψ³` ile orantılıdır. `H` ve `m_eff²` içinde `ψ` yoktur (D3c'de `ρ_ψ(ψ=0)=0`). Dolayısıyla
`R_ψ ≡ 0`. Ayrıca `R_ψ`, `ψ`'ye göre **1. dereceden homojendir**: `R_ψ(cψ) = c R_ψ(ψ)`. **ψ'den bağımsız
toplamsal terim yoktur.** Bu, "küçük ama sıfır olmayan" bir tohumun büyüyeceği ama **tam sıfırın
büyümeyeceği** anlamına gelir; aradaki fark nitel değil, yapısaldır.

### 2.3 Kod üzerinde doğrulama

- 5 V₀ × 3 m_ψ × 4 Φ/Φ_c = **60 nokta**: `background_equations(...)[3] == 0.0` **tam olarak** (kayan nokta
  sıfırı, `1e-300` değil).
- Lineerlik: `ψ = 10⁻³⁰, 10⁻²⁰, 10⁻¹⁰` için `R_ψ/ψ` **tek bir değer** (göreli fark < 10⁻¹⁵).
- Depodaki tanıklar: `ptum_task1_scan` metadata'sı `zero_seed_rows_are_exact_classical_invariant_controls:
  True` ve `quantum_vacuum_seeded: False`; `PTUM_10_OF_10_ACCEPTANCE.md:1875` yüksek ölçekli taramanın
  iki sıfır-tohum satırını **"insufficient oscillation data"** olarak sınıflandırıyor — bu, teoremin sayısal
  gölgesidir (`Q = 0/0`).

### 2.4 Sonuç — (D4b)

```
W_pump(ψ_seed = 0) ≡ 0   (tam, tüm parametre uzayında)                             (D4b)
```

Bir **sınır** olarak: "pompanın teslim ettiği enerji ≤ W" ifadesinin en keskin hâli `W = 0`'dır ve bu bir
eşitsizlik değil **özdeşliktir**. Sıfır bir hacmi ayırt edemez.

---

## §3 Büyütme üssü ve sınırı

### 3.1 Lineerleştirilmiş denklem — (D5)

`ψ = ψ_b + δψ` yazıp (D3b)'yi lineerleştirirsek (`Φ` verili, arka plan olarak):

```
δψ̈ + 3Hδψ̇ + [m_eff²(Φ) + 3λ_ψψ_b²] δψ = 0                                        (D5)
```

**ψ_b = 0** (sıfır-tohum kolu, teorem gereği) durumunda `3λ_ψψ_b²` terimi **düşer** ve

```
δψ̈ + 3Hδψ̇ + m_eff²(Φ(t)) δψ = 0,   m_eff² = m_ψ²(Φ²/Φ_c² − 1)                    (D5')
```

kalır. **(D5')'in katsayısı zamanla değişir ama ψ'de homojendir**; bu yüzden (D4) ile çelişmez.

### 3.2 Sabit katsayı limiti — kesin kök (D6)

`m_eff² < 0` sabit iken `δψ ∝ e^{λt}`:

```
λ² + 3Hλ − m_eff² = 0   ⇒   λ = ½(−3H + √(9H² + 4m_eff²))                          (D6)
```

Limitler: `m ≫ H` → `λ ≈ m − 3H/2`; `m ≪ H` → `λ ≈ m²/(3H)` (aşırı sönümlü "yavaş tachyon").
**Doğrulama:** sentetik sayısal integrasyon, göreli fark 7.2×10⁻¹⁵ (`BAGIMSIZ_DOGRULAMA_O4.md` §2).

### 3.3 Zamanla değişen katsayı: sınır (D7)

`m_eff²(t) ∈ [−m_ψ², 0]` olduğundan ve (D6) `m_eff²`'de monoton olduğundan:

```
G ≡ ∫_{t₀}^{t₀+T} λ(m_eff(t), H(t)) dt  ≤  λ_max T,   λ_max = ½(−3H+√(9H²+4m_ψ²))   (D7)
```

Bu bir **eşitsizliktir**, dolayısıyla Φ(t) bilinmeden de geçerlidir. Alt sınır için `Φ`'nin 0'a yakın
kaldığı süre gerekir; ızgarada `Φ` en fazla birkaç `/m_Φ` içinde 0'a yaklaşır (bkz. §5), yani (D7) pratikte
**sıkıdır**.

### 3.4 Tohum gereksinimi — (D8)

`ψ_basin` hedef ölçek olmak üzere, lineer büyümenin onu yakalaması için

```
ψ_seed ≥ ψ_basin · e^{−G}                                                          (D8)
```

Izgarada `G = 1.44 … 141.8` ⇒ `e^{−G} = 1.2×10⁻⁶² … 0.238`. de Sitter tabanı `H/2π` ile karşılaştırma:
`ln(ψ_basin/ψ_floor) ≤ 5`, yani **marj ≥ 39 e-kat** (38 sınıfsal-geçerli nokta).

---

## §4 Kriter cebiri

### 4.1 Tanımlar (koddan)

```
Q    = λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩                      [compute_quartic_dominance]
R    = ⟨K⟩/(2⟨V4⟩),  K = ½ψ̇²,  V4 = ¼λ_ψψ⁴        [compute_quartic_virial_ratio]
V2   = ½m_eff²⟨ψ²⟩  (< 0),   ψ_min² = −m_eff²/λ_ψ
```

### 4.2 `Q`'nun sadeleşmesi — (D9)

```
Q = λ_ψ⟨ψ⁴⟩/(|m_eff²|⟨ψ²⟩) = λ_ψ⟨ψ⁴⟩/(λ_ψψ_min²⟨ψ²⟩) = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)            (D9)
```

**`λ_ψ` tamamen sadeleşir.** Sonuç: `Q` **kuplajdan bağımsızdır**; yalnızca genliğin o anki kuyuya oranını
ölçer. `ψ = ψ_min` ⇒ **Q = 1** (her parametrede). `Q = 2⟨V4⟩/⟨|V2|⟩` (kodun kendi yorumu).

### 4.3 Virial bağıntısı — (D10)

Zamandan bağımsız potansiyelde ve periyodik harekette `⟨ψ̇²⟩ = ⟨ψ ∂V/∂ψ⟩`:

```
⟨ψ̇²⟩ = 2⟨V2⟩ + 4⟨V4⟩   ⇒   ⟨K⟩ = ⟨V2⟩ + 2⟨V4⟩                                      (D10)
```

### 4.4 `R_vir` kimliği — (D11)

```
R = ⟨K⟩/(2⟨V4⟩) = (⟨V2⟩ + 2⟨V4⟩)/(2⟨V4⟩) = 1 + ⟨V2⟩/(2⟨V4⟩) = 1 − 1/Q               (D11)
```

çünkü `|V2|/⟨V4⟩ = 2/Q` (D9'dan). **T3 (`|R−1|<0.10`) ⟺ `1/Q < 0.10` ⟺ `Q > 10`.**

### 4.5 `w_exc` kimliği — (D12)

```
⟨p⟩ = ⟨K⟩ − ⟨V_exc⟩ = (⟨V2⟩+2⟨V4⟩) − (⟨V2⟩+⟨V4⟩) = ⟨V4⟩
⟨ρ⟩ = ⟨K⟩ + ⟨V_exc⟩ = 2⟨V2⟩ + 3⟨V4⟩
w   = ⟨V4⟩/(3⟨V4⟩ + 2⟨V2⟩) = 1/(3 − 4/Q)                                            (D12)
```

**T2 (`|w−1/3|<0.05`) ⟺ `Q > 4/(3 − 1/(1/3+0.05)) = 10.2222…`.**

### 4.6 Sonuç — kriterler bağımsız değil

`T3 ⟺ Q>10`, `T2 ⟺ Q>10.22`, `T1 ⟺ Q>2` ⇒ **T2 ⟹ T1 ve T3 ⟹ T1**; T2 ile T3 arasındaki fark %2.
Üç kriter, **tek** bir niceliğin (`Q`) üç kez yazımıdır. Ayrıntı ve sonuçları: `P01_ESIK_DENETIMI_O4.md`.

---

## §5 Mathieu indirgemesi

### 5.1 Katsayının periyodikliği — (D13)

Φ salınımı harmonik yaklaşımda `Φ(t) = A_Φ sin(m_Φ t)` (`m_Φ² = 2λ_φV₀/M_Pl²`). O zaman

```
ω_ψ²(t) = m_ψ²(Φ²/Φ_c² − 1) = m_ψ²[ (ρ_A²/2)(1 − cos 2m_Φt) − 1 ],   ρ_A ≡ A_Φ/Φ_c
        = ω̄² (1 + h cos 2m_Φ t),   ω̄² = m_ψ²(ρ_A²/2 − 1),   h = −(ρ_A²/2)/(ρ_A²/2 − 1)   (D13)
```

**Pompa frekansı `2m_Φ`'dır**, `m_Φ` değil — çünkü `ω_ψ²` `Φ²` taşır.

### 5.2 Mathieu formu — (D14)

`z = m_Φ t` ile `x'' + (a − 2q cos 2z)x = 0`:

```
a = ω̄²/m_Φ² = (m_ψ/m_Φ)² (ρ_A²/2 − 1)
q = −(m_ψ/2m_Φ)² ρ_A²                                                              (D14)
```

### 5.3 Genlik: enerji korunumu — (D15)

Geçişin serbest bıraktığı enerji `V_eff(Φ_c)`; bu enerji Φ salınımına gider: `½m_Φ²A_Φ² = V_eff(Φ_c)` ⇒

```
ρ_A = √(2V_eff(Φ_c))/(m_ΦΦ_c)                                                      (D15)
```

Sayısal: `ρ_A = 0.995156` — ve bu değer **V₀'dan bağımsızdır** (her ikisi de `∝√V₀/M_Pl`), ızgaranın
45 noktasında **birebir aynı**.

### 5.4 `a`'nın işareti — sonuç (D16)

`a ≥ 0 ⟺ ρ_A ≥ √2`. Elimizde `ρ_A = 0.9952 < 1.4142` ⇒ **`a < 0` (45/45 nokta; `a = −7.5×10¹² … −7.5×10⁻⁵`)**.
Asal rezonans için gereken genlik `ρ_A = √(2(1+(m_Φ/m_ψ)²))` = **1.4142 … 116.2**; açık **≥ 0.419**
(yani **%42 daha genlik = 2.02× daha enerji**).

**Yorum:** `a<0` bölgesi Mathieu kararlılık diyagramının **tachyonik şerididir**; orada büyüme band yapısı
değil, §3'teki negatif kütle büyümesidir. "Geniş rezonans / dar rezonans" ayrımı `a>0` ve `|q|` küçük
varsayar; burada **boş** bir ayrımdır (çözülmüş değil, konu dışı).

### 5.5 Lamé indirgemesi neden yok — (D17)

Literatürdeki Lamé formu `y'' + [A − 2q cn²(z,1/√2)]y = 0`, yani katsayı bir **eliptik kosinüs**tir ve
arka planın kendisi quartic osilatördür. Burada katsayı `Φ²` üzerinden **düz kosinüs**tür (D13) ve arka
plan `Φ`'nin potansiyeli exponansiyeldir. **Form tutmuyor**; benzetmeyle hiçbir sonuç devralınmadı.

---

## §6 Adyabatik sönüm yasası

### 6.1 Değişmez — (D18)

Minimum çevresinde genlik `A ≪ ψ_min`, `ω² = 2λ_ψψ_min²` ⇒ `ω ∝ ψ_min`. Adyabatik değişmez `J = E/ω`:

```
E ≈ ½ω²A² = λ_ψψ_min²A²,  J = E/ω ∝ ψ_minA² = sabit  ⇒  A ∝ ψ_min^{−1/2}            (D18)
```

### 6.2 `Q`'nun sönümü — (D19)

`Q = (1+3(A/ψ_min)²)/(1+½(A/ψ_min)²) ≈ 1 + 2.5(A/ψ_min)²`, ve (D18) ile

```
Q − 1 ∝ ψ_min^{−3}                                                                 (D19)
```

**Anlamı:** kuyu derinleştikçe uyarılma **hızla silinir**. Yayımlanmış `5ψ₀` satırı: `A/ψ_min ≈ 5` başlangıç
⇒ statik tahmin `Q ≈ 25`; kuyu bu pencerede ≈1.4× derinleşir ⇒ `25/1.4³ ≈ 9`; ölçülen **10.65** —
aynı mertebe (`O4_SEED_CONTROL.json`). Ölçekleme yasası, geçerlilik alanının **dışındaki** bir satırı bile
doğru mertebede yakalıyor.

---

## §7 Enerji tavanı

### 7.1 Kuyu derinliği — (D20)

```
V_min(Φ) = −(m_eff²)²/(4λ_ψ) ≤ m_ψ⁴/(4λ_ψ)                                        (D20)
```

### 7.2 Arka plana oran — (D21)

```
|V_min|/ρ_Φ ,  ρ_Φ = 3H²M_Pl²                                                      (D21)
```

Izgarada `1.3×10⁻¹⁹ … 1.3×10⁸`. **1'i aştığı 14 nokta** vardır ve o noktalarda ψ vakum enerjisi tek başına
arka plandan büyüktür; yani küçük geri-tepme varsayımı **zaten çökmüştür**. Sonuç: enerjik olarak anlamlı
transfer yalnızca modelin tutarsız olduğu yerde mümkündür.

---

## §8 Ölçek hiyerarşisi (ızgara üzerinde)

| Nicelik | Aralık | Not |
|---|---|---|
| `H_c` | `1.04×10⁸ … 3.29×10¹²` GeV | `√(V_eff(Φ_c)/3M_Pl²)` |
| `m_Φ` | `2.60×10⁸ … 8.21×10¹²` GeV | `√(2λ_φV₀)/M_Pl` |
| `H_c/m_Φ` | **0.4007 (sabit)** | `√((1−e^{−x})/(6λ_φ))`; **V₀'dan bağımsız** |
| `m_ψ/H_c` | `0.0304 … 9.61×10⁶` | pompayı belirleyen tek oran |
| `μ = √|m_eff²(0.99Φ_c)|` | `0.1411 m_ψ` | kodun tanımı |
| `G` | `1.44 … 141.8` e-kat | `λ_max·T` |
| kampanya / Φ periyodu | `5.9×10⁻⁶ … 1853` | köşeye göre "tek geçiş" ya da "1853 geçiş" |
| kampanya / Hubble zamanı | `0.0015 … 46.7` | |
| `ρ_A` | `0.9952 (sabit)` | (D15) |

**Yapısal gözlem:** `H_c/m_Φ`'nin V₀'dan bağımsız olması, "V₀ merdiveni"nin Φ dinamiğini taramadığını,
yalnızca `m_ψ/H` oranını kaydırdığını gösterir. Yani 5 noktalı V₀ merdiveni **1 parametreli bir ailedir**.
