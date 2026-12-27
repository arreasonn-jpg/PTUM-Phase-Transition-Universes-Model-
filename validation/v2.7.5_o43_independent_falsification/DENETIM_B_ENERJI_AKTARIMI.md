# DENETİM B — Enerji aktarım terimi

**Paket:** O4.3 — Bağımsız Matematiksel Çürütme Denetimi
**Denetlenen iddia:** `Q = ½ (dm_eff²/dt) ψ²`, sektör sürekliliği, işaret/akış yönü, eşdeğerlik
**Kod:** `code/ptum_o43_independent.py` → `symbolic_lagrangian_rows`, `symbolic_continuity`,
`symbolic_shifted_convention`, `audit_b()` (JSON: `O43_ENERGY.json`)

**Bağımsızlık kuralı:** Etki (aksiyon) doğrudan yazılmış, Euler–Lagrange satırları `sympy` ile bu dosyada
türetilmiştir. O4.2'nin fonksiyonları, JSON'ları veya yardımcıları **çağrılmamıştır**; aynı kaynak
fonksiyonu tekrar çağırmak bağımsız türetme sayılmaz.

---

## B.1 Etki ve alan denklemleri

```
S = ∫ d⁴x √(−g) [ M_Pl² R/2 − ½(∂Φ)² − ½(∂ψ)² − V(Φ,ψ) ]
V(Φ,ψ) = V0(1 − e^{−λ_φ Φ²/M_Pl²}) + ½(α m_ψ²/E_th²)Φ²ψ² − ½m_ψ²ψ² + ¼λ_ψ ψ⁴
```

Homojen FRW kesitinde (`H(t)`, uzaysal hacim çarpanı ayrıştırılmış) Euler–Lagrange satırları:

```
Φ:  Φ̈ + 3H Φ̇ + ∂V0/∂Φ + (α m_ψ²/E_th²) Φ ψ² = 0
ψ:  ψ̈ + 3H ψ̇ + (α m_ψ²/E_th²) Φ² ψ − m_ψ² ψ + λ_ψ ψ³ = 0
```

`m_eff²(Φ) ≡ m_ψ²(Φ²/Φ_c² − 1)` tanımı ile `(α m_ψ²/E_th²) = m_ψ²/Φ_c²` olduğundan ψ satırı
`ψ̈ + 3Hψ̇ + m_eff²ψ + λ_ψψ³ = 0` olur (JSON: `lagrangian_rows`).

## B.2 `Q`'nun türetilmesi (iki bağımsız yol)

**Yol 1 — satırların kombinasyonu.** ψ satırını `ψ̇` ile, Φ satırını `Φ̇` ile çarpıp toplarsak, toplam
yoğunluk `ρ = ½Φ̇² + ½ψ̇² + V` için

```
ρ̇ + 3H(ρ + p) = 0,   p = ½Φ̇² + ½ψ̇² − V
```

sağlanır; çapraz terimler birbirini tam olarak götürür. ψ satırını `ψ̇` ile çarparak sektör sürekliliği
`ρ̇_ψ + 3H(ρ_ψ+p_ψ) = +½(dm_eff²/dt)ψ²` elde edilir; Φ satırını `Φ̇` ile çarpınca aynı terim **eksi**
işaretle, `−½(dm_eff²/dt)ψ²`, çıkar. Yani `Q ≡ +½(dm_eff²/dt)ψ²` **ψ sektörüne verilen** enerjidir;
Φ sektörü `−Q` alır. (İşaret konvansiyonu burada sabitlenmiştir: ψ sürekliliğinde `+Q`, Φ sürekliliğinde `−Q`.)

**Yol 2 — süreklilik denklemi.** ψ yoğunluğu/pressure'ı sektör tanımlarından yazılıp `ψ̈` yerine ψ satırı
konur:

```
ρ_ψ = ½ψ̇² + ½m_eff²ψ² + ¼λ_ψψ⁴,   p_ψ = ½ψ̇² − ½m_eff²ψ² − ¼λ_ψψ⁴
ρ̇_ψ + 3H(ρ_ψ + p_ψ) = ½(dm_eff²/dt)ψ²      (sembolik fark tam olarak 0)
```

İki yol aynı ifadeyi verir (`Q_is_exactly_the_target: true`, sembolik fark `0`).

**Sayısal doğrulama (bu dosyanın kendi fonksiyonlarıyla).** `dm_eff²/dt` merkezi farkla, `Q` ise hem
tanımdan hem kuplaj formundan hesaplandı:

| Φ/Φ_c | ψ (GeV) | Φ̇ (GeV²) | Q (tanım) | Q (kuplaj formu) | bağıl fark | süreklilik kalıntısı |
|---|---|---|---|---|---|---|
| 0.9 | 1e12 | −1e26 | −3.74771e57 | −3.74771e57 | 2.9 × 10⁻¹¹ | 0 |
| 0.5 | −5e12 | +1e25 | +5.20516e57 | +5.20516e57 | 1.7 × 10⁻¹¹ | 0 |
| 0.2 | 4e12 | +7e23 | +9.32764e55 | +9.32764e55 | 1.7 × 10⁻¹¹ | 1.2 × 10⁻¹⁶ (bağıl) |

## B.3 İşaret ve akış yönü

Φ aşağı yuvarlanırken (`Φ > 0`, `Φ̇ < 0`) `dm_eff²/dt < 0` olur ve `Q = ½(dm²/dt)ψ² < 0`: **ψ sektörü
enerji kaybeder, Φ kazanır**. Bu, O4.2'nin "roll sırasında Q < 0" ifadesiyle aynıdır ve burada bağımsız
olarak türetilmiştir. Ölçülen işaret tablosu (`direction_of_flow`):

| ψ/ψ_min | Q_ham | Q_uyarım | ham kaybediyor | uyarım kaybediyor |
|---|---|---|---|---|
| 0.25 | −4.45e58 | **+6.68e59** | evet | **hayır** |
| 1.00 | −7.12e58 | **+1.29e44** | evet | **hayır** |
| 2.00 | −2.85e60 | −2.14e60 | evet | **evet** |
| 5.00 | −1.78e61 | −1.71e61 | evet | **evet** |

## B.4 Minimumdan çıkarılmış potansiyel ve ek türev terimi

`ψ_min² = |m_eff²|/λ_ψ = −m_eff²/λ_ψ` ve `V_min(Φ) = −m_eff⁴/(4λ_ψ)` ile

```
V_exc = ¼λ_ψ(ψ² − ψ_min²)²  =  V_ψ − V_min          (sembolik olarak doğrulandı)
```

olur. Bu, sektör yoğunluğuna **ek bir türev terimi** sokar:

```
ρ_exc = ρ_raw − V_min,    p_exc = p_raw + V_min,    ρ_exc + p_exc = ρ_raw + p_raw
Q_exc = Q_raw − dV_min/dt = ½(dm_eff²/dt)(ψ² − ψ_min²)
```

İki bağımsız yol (doğrudan `∂V_exc/∂t|_ψ`; ve `Q_raw − dV_min/dt` özdeşliği) aynı ifadeyi verir
(`direct_matches_target: true`, `identity_matches_target: true`).

**Fiziksel okuma.** `|ψ| < ψ_min` iken `Q_exc > 0`: kuyu derinleşirken uyarım enerjisi **artar**. `|ψ| > ψ_min`
iken `Q_exc < 0`: uyarım enerjisi **azalır** (enerji Φ'ye geri akar). Bu, O4.2 §3'teki koşulsuz "kuyu
derinleşirken uyarım enerjisi artar" cümlesinin yalnızca tabanın altında doğru olduğunu gösterir → **B5
geri çekilmiştir.**

## B.5 Ham ve çıkarılmış konvansiyonların fiziksel eşdeğerliği

`V_ψ → V_ψ − V_min(Φ)` ve `V_eff → V_eff + V_min(Φ)` dönüşümü:

* ψ satırını değiştirmez, çünkü `∂V_min/∂ψ = 0` (kaydırma ψ'den bağımsız);
* Φ satırını değiştirmez, çünkü iki potansiyelin toplamı aynıdır;
* `ρ_total`, `p_total` ve dolayısıyla `H(t)` değişmez;
* **değiştirdiği şey sektörün `w`'sidir**: `w_raw = Q/(3Q−4)` iken `w_exc = (Qy−1)/(3Qy−4y+1)`
  (türetme: Denetim D).

Yani dinamik olarak eşdeğer, termodinamik olarak **eşdeğer değil**. Bu, Denetim D'deki eşiklerin neden
konvansiyona bağlı olduğunun kaynağıdır.

## B.6 Sınırlar

1. Denklemler **homojen, k = 0 kesitinde** türetilmiştir; inhomojen modlar ve gravitatyonel geri tepme yoktur.
2. `Q` bir enerji yoğunluğu aktarım hızıdır; **parçacık sayısı, entropi veya sıcaklık** hakkında hiçbir şey
   söylemez. "Isınma", "termalizasyon" gibi ifadeler bu denetimin kapsamı dışındadır.
3. `Yol 2`'de `ψ̈` elemine edilirken ψ satırının tamamı kullanılır; $λ_ψψ³$ terimi dahildir. Kuartik terim
   ihmal edilirse `Q` değişmez (çapraz terim yoktur) ama `w` değişir.

## B.7 Karar

| iddia | etiket |
|---|---|
| B1: `Q = ½(dm_eff²/dt)ψ²`, iki bağımsız sembolik yol + 10⁻¹¹ düzeyinde sayısal doğrulama | **MATEMATİKSEL OLARAK KANITLANDI** |
| B2: sektör sürekliliği ve toplam korunum | **MATEMATİKSEL OLARAK KANITLANDI** |
| B3: çıkarılmış konvansiyonda ek türev terimi `−dV_min/dt` | **MATEMATİKSEL OLARAK KANITLANDI** |
| B4: ham ve çıkarılmış konvansiyonların fiziksel eşdeğerliği (dinamik olarak) | **MATEMATİKSEL OLARAK KANITLANDI** |
| B5: "kuyu derinleşirken uyarım enerjisi artar" (koşulsuz) | **GERİ ÇEKİLDİ** — `Q_exc = ½(dm²/dt)(ψ² − ψ_min²)`; `|ψ| > ψ_min` için işaret ters |

**Denetim B'nin genel kararı: BİR CÜMLE GERİ ÇEKİLEREK AYAKTA KALIR.** Çekirdek enerji aktarım matematiği
(O4.2'nin en sağlam kısmı) bağımsız olarak yeniden üretilmiştir. Geri çekilen tek şey, bu matematiğin
koşulsuz bir fiziksel cümleye dönüştürülmesidir.
