# Enerji Aktarım Denkleminin Türetimi (Q57)

## 1. Enerji yoğunlukları ve basınçlar

```
ρ_Φ = Φ̇²/2 + V_eff(Φ)                      p_Φ = Φ̇²/2 - V_eff(Φ)
ρ_ψ = ψ̇²/2 + ½m_eff²(Φ)ψ² + (λ_ψ/4)ψ⁴       p_ψ = ψ̇²/2 - [½m_eff²(Φ)ψ² + (λ_ψ/4)ψ⁴]   (Hilbert sektörü)
ρ_ψ,exc = ψ̇²/2 + U(ψ),  U = V_act - V_min(Φ)                                          (main.tex:691)
```

Sektör ayrımı kanoniktir: `U_Φψ` ve `U_ψH` **ψ tensörüne** atanır (main.tex:2530-2540);
`U_Y` SM tensörüne atanır. Bu atama keyfî bir **kayıt tutma** seçimidir, fiziği değiştirmez.

## 2. Süreklilik denklemleri ve işaret konvansiyonu

`∇_μ T_i^{μν} = Q_i^ν`, `Σ_i Q_i^ν = 0` (main.tex:1948-1965). Homojen FRW'da

```
ρ̇_i + 3H(ρ_i + p_i) = Q_i^0
```

**(-,+,+,+)** imzada `∇⁰φ = -φ̇` (main.tex:2603, çapa A15) olduğu için kontravaryant
bileşenden zaman bileşenine geçişte **bir eksi işareti** doğar:

```
Q_ψ^ν = -α m_ψ² (Φ/E_th²) ψ² ∂^νΦ        (main.tex:2565)
Q_ψ^0 = -α m_ψ² (Φ/E_th²) ψ² (∂^0Φ) = +α m_ψ² (Φ/E_th²) ψ² Φ̇ · (-1)·(-1) = +C_A Φ ψ² Φ̇
```

Bu adım sayısal olarak doğrulandı: `contravariant_to_time_max_rel = 0.0`
(`Q57_TRANSFER_DERIVATION.json`). Yanlış yapılırsa işaret ters çıkar ve "Φ → ψ pozitif aktarım"
gibi **hatalı** bir sonuç üretilir. Kanonik metin bunu açıkça uyarır (main.tex:2688-2691).

## 3. Bağımsız türetim (Euler–Lagrange + zincir kuralı)

ψ denklemi `ψ̈ + 3Hψ̇ + ∂V_act/∂ψ = 0`, `∂V_act/∂ψ = m_eff²ψ + λ_ψψ³`:

```
ρ̇_ψ = ψ̇ψ̈ + (∂V_act/∂ψ)ψ̇ + (∂V_act/∂Φ)Φ̇
     = ψ̇(-3Hψ̇) + C_A Φ ψ² Φ̇
⇒ ρ̇_ψ + 3H(ρ_ψ+p_ψ) = +C_A Φ ψ² Φ̇ = Q_ψ^0            (ρ_ψ+p_ψ = ψ̇²)
```

Φ için aynı işlem `⇒ ρ̇_Φ + 3H(ρ_Φ+p_Φ) = -Q_ψ^0 = Q_Φ^0`.

**Doğrulama (makine):** rastgele 24 durumda zincir kuralı artığı `4.2e-16` (ψ) ve `9.7e-16` (Φ);
toplam korunum artığı sonlu farkla `2.6e-8` (S3). Simülasyonlarda zincir kuralı artığı `≤2.7e-16`.

## 4. Toplam korunum ve korunumlu yapı

`Q_Φ^0 + Q_ψ^0 = 0` **özdeş** olarak sağlanır. Yani Φ–ψ arasındaki aktarım **korunumlu** bir
kütle-karışım akımıdır; dissipatif bir bozunma değildir. Kapalı iki-alan sistemi için

```
d/dt(ρ_Φ+ρ_ψ) + 3H(ρ_Φ+ρ_ψ+p_Φ+p_ψ) = 0
```

sayısal olarak doğrulandı.

## 5. Uyarma (excitations) kaydırması

`V_min(Φ) = -[max(-m_eff²,0)]²/(4λ_ψ)` için `Q_ψ,exc^0 = Q_ψ^0 - V̇_min`, ve kapalı form:

```
Q_ψ,exc^0 = C_A Φ Φ̇ (ψ² + m_eff²/λ_ψ) = C_A Φ Φ̇ (ψ² - ψ_0,loc²),   ψ_0,loc² = |m_eff²|/λ_ψ
```

* ψ anlık minimumu izliyorsa kaynak **tam sıfırdır** (main.tex:2549 ile uyumlu; kapalı form testi
  `8.2e-16`).
* ψ=0 ve m_eff²<0 iken bu kaynak **sıfır değildir** (`-V̇_min ≠ 0`): kuyu derinleştikçe referans
  noktası kayar. Bu bir **kayıt tutma** etkisidir, fiziksel aktarım değildir. Sayısal olarak
  ψ=0 koşusunda `∫Q_ψ^0 dt = 0` iken `∫Q_ψ,exc dt = +2.49e52 GeV⁴` görülür — iki konvansiyonun
  farkı budur ve **karıştırılmamalıdır**.

## 6. ψ=0 değişmez alt-manifoldu

ψ=0 ⇒ ∂V_act/∂ψ = 0 ⇒ ψ̈ = 0 ⇒ ψ(t) ≡ 0 ⇒ `Q_ψ^0 ≡ 0` **ve** Φ denkleminin çapraz terimi
`C_AΦψ² = 0`. Kanonik metin aynı ifadeyi verir: "zero-field solution remains an exact classical
solution even after the effective mass changes sign" (main.tex:720, çapa A23).

Sonuç: **doğal eşik-sonrası başlangıç koşulunda kanal tam olarak etkisizdir.** Bu, QFA'nın
`TRIVIAL_ZERO_SEED_INVARIANT` bulgusunun aktarım tarafındaki karşılığıdır.

## 7. İşaret kuralı

`ψ ≠ 0` için `sign(Q_ψ^0) = sign(ΦΦ̇)` (24 rastgele durumda doğrulandı):

* Φ > 0 ve Φ̇ < 0 (kanonik yokuş) ⇒ **Q_ψ^0 < 0**: ψ sektörü enerji **kaybeder**.
* ΦΦ̇ > 0 (fuel tırmanırken veya Φ < 0, Φ̇ < 0) ⇒ Q_ψ^0 > 0.

Kanonik yokuş boyunca Φ monoton azaldığı için kanal **Φ → ψ yönünde çalışmaz**. Kanonik metin:
"It must not be described as positive energy transfer into the proxy sector" (main.tex:2688).

## 8. Boyut kontrolü

`[U_Φψ] = 0+2-2+2·1+2·1 = 4` ✔ ; `[m_eff²]=2` ✔ ; `[Q^0] = 0+2-2+1+2+2 = 5` ✔ (main.tex:2350 ile uyumlu).
