# DENETİM C — Büyüme sınırları ve enerji tavanı

**Paket:** O4.3 — Bağımsız Matematiksel Çürütme Denetimi
**Denetlenen iddia:** `G_lower ≤ G ≤ G_upper`, `Δρ_δ = ρ_δ(0)(e^{2G} − 1)`, 29/0/9/7 sınıflaması, `|V_min|` tavanı
**Kod:** `code/ptum_o43_independent.py` → `rate`, `symbolic_rate_monotonicity`,
`amplitude_from_initial_conditions`, `gate_numbers`, `classification`, `audit_c()` (JSON: `O43_GROWTH.json`)

Bu denetim O4.2'nin **hiçbir** fonksiyonunu çağırmaz: `γ`, `H`, `ψ₀`, `req` ve 45 satırın tamamı etki
düzeyindeki modelden yeniden kurulmuştur.

---

## C.1 Büyüme oranı ve monotonluk

Tachyonic mod için `ψ̈ + 3Hψ̇ − |m_eff²|ψ = 0` denkleminin pozitif kökü

```
γ(x) = (−3H + √(9H² + 4x))/2 = 2x / (3H + √(9H² + 4x)),      x = |m_eff²|
```

(kayıpsız, iptal içermeyen biçim). Sembolik türev:

```
dγ/dx = 1/√(9H² + 4x) > 0      (H > 0, x > 0)
```

Bu kimlik `symbolic_rate_monotonicity` içinde **kanıtlanmıştır** (`equal_to_inverse_root: true`); ayrıca
`γ`'nın klasik biçimle özdeşliği de sembolik olarak doğrulanmıştır. **Bu, alt sınırın taşıyıcı
taşıdır**: `γ` monoton olduğu için `|m_eff²|`'nin penceredeki minimumu `G`'nin minimumunu verir.

## C.2 `G` bir genlik mi, enerji mi?

`G`, `δψ ∝ e^G` tanımıyla **genlik üssüdür**. Enerji `e^{2G}` ile ölçeklenir; başlangıç değerine göre
fazlalık

```
Δρ_δ = ρ_δ(0)(e^{2G} − 1)
```

olur. Bunun iki sonucu vardır: (i) `G` bir enerji olarak okunamaz; (ii) `ρ_δ(0) = 0` ise `G` ne olursa olsun
`Δρ_δ = 0`'dır — yani "büyüme" tek başına bir enerji üretmez, bir **tohum (seed)** gerekir. O4.2 bu noktayı
doğru yazmıştır.

## C.3 Üst sınır neden yeterlilik kanıtlayamaz?

`G ≤ G_upper` yalnızca bir üst sınırdır: `G_upper ≥ req` olsa bile `G`'nin `req`'e ulaştığını göstermez.
Yeterlilik için **alt sınır** gerekir. O4.2 yeterlilik kararını `G_lower` üzerinden vermiştir; bu mantık
doğrudur (`upper_bound_cannot_prove_sufficiency`). Bu denetim bunu bir mantık hatası olarak değil, bir
**tanım** olarak kaydeder.

## C.4 Alt sınırın dayandığı varsayımlar

1. `|Φ(t)| ≤ A_Φ` — `Φ` salınımının dönüm noktası;
2. `m_eff² < 0` pencerenin **tamamında** (tachyon hiç kapanmaz, `duty = 1`);
3. `Φ` sektörü kendi enerjisini korur (ψ'den net aktarım yok);
4. `γ` monoton artandır (C.1'de kanıtlandı).

**Varsayım 2, kampanyanın kendi başlangıç koşuluyla çelişir.** P01 v1.0 `Φ`'yı `(1+offset)Φ_c` ile
başlatır. Enerji korunumu ile dönüm noktası `V(A_Φ) = ½Φ̇² + V(Φ₀)`'dan bulunur; `ρ_max` sütunu
`½Φ̇² ≤ V/2` (yavaş-yuvarlanma) üst girdisiyle, `ρ_min` ise `Φ̇ = 0` alt girdisiyle hesaplanmıştır — yani
gerçek dönüm noktası bu iki uç arasındadır:

| offset | ρ_min = Φ₀/Φ_c | ρ_max | duty (tachyon açık) | ε_H(Φ₀) kod/metin | ε_H(Φ_c) kod/metin |
|---|---|---|---|---|---|
| 0.01 | 1.010 | 1.240 | 0.910 … 1.000 | 1.976 / 1.996 | 2.017 / 2.036 |
| 0.10 | 1.100 | 1.351 | 0.726 … 1.000 | 1.660 / 1.679 | 2.017 / 2.036 |

Yani `Φ₀ > Φ_c` olduğu için alan **her yarım çevrimde `Φ_c`'yi geçer**, `m_eff²` sıfırlanır ve
`min|m_eff²| = 0 ⇒ γ_min = 0 ⇒ G_lower = 0`. Alt sınır bu başlangıç koşuluyla **boştur**.

> Ek not: `ε_H(Φ_c) = 2.017` (kod) / `2.036` (metin). `Φ_c`, tek-alan yavaş-yuvarlanma yolunun `ε_H = 1`
> uç noktası **değildir**; `½Φ̇² ≤ V/2` biçimindeki "yavaş yuvarlanma" girdisi bu noktada savunulamaz
> (bkz. `E1`, `UNRESOLVED`).

## C.5 Floquet indirgemesi kaç periyot gerektirir?

Floquet üssü **sonsuz periyodik problemin** üssüdür. Pencerede kaç periyot olduğu:

| ölçüt | sayı |
|---|---|
| toplam satır | 45 |
| ≥ 1 periyot | 18 |
| ≥ 10 periyot | 12 |
| periyot sayısı aralığı | 5.86 × 10⁻⁶ … 1853.3 |

45 pencerenin **27'sinde bir periyottan az** vardır; bu satırlarda `G = γT` ifadesi "üssel büyüme" değil,
"üssel modelin bir anlık imgeleridir". O4.2 bu uyarıyı doğru biçimde yazmıştır; burada sayılar bağımsız olarak
yeniden üretilmiştir (18/45 ve 12/45 aynıdır).

## C.6 Zamanla değişen arka plan / yavaş değişen katsayılar

`γ` sabit katsayılı denklemden gelir. Katsayı zamanla değişiyorsa (ki değişiyor: `|m_eff²|` her yarım
çevrimde `0`'dan maksimuma gidiyor) `G = ∫γ dt` yalnızca **adyabatik** yaklaşımda geçerlidir; koşulu
`|dγ/dt|/γ² ≪ 1`, yani yavaş değişen katsayı. Izgarada:

* büyük μ satırlarında (A ≥ 17) `γ ≫ m_Φ` ve ardışık yaklaşım iyidir;
* küçük μ satırlarında (A ≤ 1.7) `γ ≲ H` ve sönümleme terimi baskındır (Denetim A §A.8): bu satırlarda
  adyabatik yaklaşım ve `G = γT` birlikte geçersizdir.

## C.7 `|V_min|` tavanı ne zaman fiziksel anlam taşır?

`|V_min| = |m_eff|⁴/(4λ_ψ)` ψ sektörünün kuyuda tutabileceği enerjinin üst sınırıdır — **ancak** şu üç
koşulla: (i) yörünge kuyu tarafından sınırlanmış, (ii) sektörün yerleşmesi için çok sayıda salınım var,
(iii) `|V_min| ≪ ρ_Φ` (arka plan değişmiyor). Üçüncü koşul şu satırlarda çöker:

| ölçüt | değer |
|---|---|
| `|V_min|/ρ_Φ ≥ 1` olan satır | **11 / 45** |
| oran aralığı | 1.30 × 10⁻¹⁹ … 1.298 × 10⁸ |

**Uyuşmazlık kaydı:** O4.2 bu sayıyı 17 olarak raporlar. Bu denetim `|V_min|`'i `ρ_Φ = 3H²M_Pl²` ile
karşılaştırır ve 11 bulur. Fark, tanım farkından (payda) kaynaklanmaktadır; O4.2 paketi salt-okunur olduğu
için tanımı yerinde incelenmemiş, uyuşmazlık **çözülmeden kaydedilmiştir**.

## C.8 29 / 0 / 9 / 7 sınıflamasının bağımsız yeniden üretimi

O4.2 tanımları birebir kurulduğunda (`ρ_A = 0.9951564226176369`, `H = √(V_c/3M_Pl²)`, `duty = 1`):

| sınıf | O4.2 | O4.3 |
|---|---|---|
| kanıtlanmış yeterli | 29 | **29** |
| kanıtlanmış yetersiz | 0 | **0** |
| çözülemedi | 9 | **9** |
| klasik olarak geçersiz | 7 | **7** |

ve `G_upper ∈ [41.5167, 141.7762]`, `G_lower ∈ [0.4384, 13.9372]`, `req ∈ [0.9908, 18.2601]` — O4.2'nin
yayımladığı aralıklarla aynı. **Aritmetik yeniden üretilmiştir.** Ancak aynı hesap varsayımlar
değiştirildiğinde çöker:

| değişken | yeterli | yetersiz | çözülemedi | geçersiz |
|---|---|---|---|---|
| O4.2 tanımları (`ρ_A = 0.99516`, `duty = 1`) | 29 | 0 | 9 | 7 |
| ön-kayıt başlangıcı, offset 0.01 (`ρ_A = 1.01`, duty 0.910) | **0** | 0 | **38** | 7 |
| ön-kayıt başlangıcı, offset 0.10 (`ρ_A = 1.10`, duty 0.726) | **0** | 0 | **38** | 7 |
| H uç-nokta değeri | 29 | 0 | 9 | 7 |
| salım noktası genliği 0.99, tachyon elle açık tutulmuş | 35 | 0 | 3 | 7 |

**Sonuç:** "29 satır kanıtlanmış yeterlidir" ifadesi, kampanyanın kendi başlangıç koşulunun ihlal ettiği bir
genlik varsayımına bağlıdır. Aritmetik doğrudur; **fiziksel kanıt olarak devredilemez**. (İddia `C7`,
etiket: KOŞULLU DESTEKLİ.)

## C.9 Sınıflamadan çıkarılan satırlar

7 "klasik olarak geçersiz" satır: `ψ₀ < H/2π` oldukları için klasik alan tanımı çöker.

| V0 | m_ψ | λ_ψ |
|---|---|---|
| 1e61 | 1e11 | 1.0 |
| 1e63 | 1e11 | 0.01, 0.1, 1.0 |
| 1e64 | 1e11 | 0.01, 0.1, 1.0 |

Bu satırlar hiçbir fiziksel sonuca **dahil edilmemiştir**; yalnızca sayımda görünürler.

## C.10 Karar

| iddia | etiket |
|---|---|
| C1: `G` genlik üssüdür, `Δρ = ρ_δ(0)(e^{2G} − 1)` | **MATEMATİKSEL OLARAK KANITLANDI** |
| C2: üst sınır yeterlilik kanıtlayamaz | **MATEMATİKSEL OLARAK KANITLANDI** |
| C3: `G_lower ≤ G ≤ G_upper`, `G_lower` yeterlilik sertifikası | **KOŞULLU DESTEKLİ** |
| C4: 29/0/9/7 (O4.2 tanımlarıyla) | **SAYISAL OLARAK YENİDEN ÜRETİLDİ** |
| C5: Floquet için çok periyot gerekir; 27/45 pencerede < 1 periyot | **SAYISAL OLARAK YENİDEN ÜRETİLDİ** |
| C6: "her ızgara satırında `m_eff² < 0` her zaman" | **GERİ ÇEKİLDİ** — ön-kayıt başlangıcı `Φ_c`'yi her yarım çevrimde geçiyor |
| C7: "29 satır kanıtlanmış yeterli" (kampanya hakkında bir iddia olarak) | **KOŞULLU DESTEKLİ** |

**Denetim C'nin genel kararı: KISMEN ÇÜRÜTÜLDÜ.** Cebir ve sayımlar birebir doğrudur; fakat "yeterlilik"
sonucunun taşıyıcı varsayımı (tachyonun sürekli açık olması) kampanyanın kendi başlangıç koşuluyla
çelişmektedir. Bu varsayım düşürüldüğünde yeterli satır sayısı 29'dan **0**'a iner.
