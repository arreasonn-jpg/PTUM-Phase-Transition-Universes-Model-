# O4.2 — Parametrik Modülasyon ile Temel Tahyonik Kararsızlık: Ayrı Ayrı Hesaplanması

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2, madde 4 (Mathieu q=0 temel limiti, q_M ≠ 0 ek katkısı, Floquet üssünün hangi parçasının
negatif etkin kütleden geldiği, katkının sıfırlandığı analitik limitler)
**Etiket:** `ANALYTICALLY_DERIVED` (kapalı form ve işaret teoremi) · `DERIVED_WITH_APPROXIMATIONS`
(grid satırlarındaki yüzde, çünkü q/A ≫ 1)
**Kaynak JSON:** `O42_PARAMETRIC_SPLIT.json`

## 1. Denklem ve iki parçanın tanımı

Φ'nin modülasyonu altında pertürbasyon denklemi, zaman değişkeni `z = m_Φ t / 2` ile Mathieu biçimini alır:

    x'' + (a − 2q cos 2z) x = 0,        a = −4 m_eff² / m_Φ² < 0

Temel parça, **modülasyonun kapalı olduğu** limittir: `q = 0` ⇒ sabit katsayılı tahyon ⇒ `μ = A` tam olarak,
`A = √|a|`. O halde büyümenin **tamamı** arka planın negatif etkin kütlesinden gelir; bu bir varsayım değil,
`q = 0` limitinin tanımıdır. Modülasyonun katkısı, `q ≠ 0` iken bu sayıdan **sapma**dır.

## 2. Kapalı form

    μ = A − q² / (4A(1+A²)) + O(q⁴)        [z'de π başına]

Türetim (Hill/Fourier): `x = Σ c_n exp(i(ν+2n)z)`, `ν = iμ`. Birinci komşular `c_±1 = −q c₀ / (4(1±iA))`;
bunlar `n = 0` satırına konunca `μ² − A² = −q² / (2(1+A²))`; `q² ≪ A²` için karekök açılınca kutulu biçim.

**İşaret teoremi.** `q ≠ 0` ve `A > 0` için düzeltme `O(q²)`'de **kesinlikle negatiftir**: parametrik
modülasyon tahyonik büyümeyi **yalnızca azaltabilir**, asla pompalayamaz. O4.1'in sayısal gözlemi burada
açılımın bir özelliğine yükseltilmiştir. "Parametrik rezonans enerji pompalar" beklentisi bu modelde
**ters işaretlidir**.

Geçerlilik: `q/A ≤ 0.5`; bu bölgede ölçülen en büyük göreli hata **2.30e-03** (29 geçerli nokta), dışında en
büyük hata **1**. Sınır, `A = 0.2` altında daha da erken bozulur (O4.2'nin ilk sayısal denemesinde
`A ≤ 0.2`, `q = 0.2` için ifade saptı), bu yüzden `A ≳ 0.5` şartı ayrıca not edilir.

## 3. Doğrulama tablosu (monodromi ile bağımsız karşılaştırma)

Monodromi matrisi `M` sayısal olarak kurulur, `μ = acosh(|tr M|/2)/π` okunur ve kapalı formla karşılaştırılır:

| A | a | q | q/A | μ (monodromi) | μ (kapalı form) | göreli sapma | temel parça | modülasyon parçası |
|---|---|---|---|---|---|---|---|---|
| 0.1 | -0.0100 | 0.01 | 0.10 | 0.099752 | 0.099752 | 3.17e-06 | 0.1000 | -0.000248 |
| 0.1 | -0.0100 | 0.05 | 0.50 | 0.093601 | 0.093812 | 2.25e-03 | 0.1000 | -0.006188 |
| 0.1 | -0.0100 | 0.1 | 1.00 | 0.070925 | 0.075248 | 5.74e-02 | 0.1000 | -0.024752 |
| 0.1 | -0.0100 | 0.2 | 2.00 | 0.000000 | 0.000990 | 1.00e+00 | 0.1000 | -0.099010 |
| 0.2 | -0.0400 | 0.01 | 0.05 | 0.199880 | 0.199880 | 2.03e-07 | 0.2000 | -0.000120 |
| 0.2 | -0.0400 | 0.05 | 0.25 | 0.196969 | 0.196995 | 1.30e-04 | 0.2000 | -0.003005 |
| 0.2 | -0.0400 | 0.1 | 0.50 | 0.187549 | 0.187981 | 2.30e-03 | 0.2000 | -0.012019 |
| 0.2 | -0.0400 | 0.2 | 1.00 | 0.143113 | 0.151923 | 5.80e-02 | 0.2000 | -0.048077 |
| 0.5 | -0.2500 | 0.01 | 0.02 | 0.499960 | 0.499960 | 5.33e-09 | 0.5000 | -0.000040 |
| 0.5 | -0.2500 | 0.05 | 0.10 | 0.498998 | 0.499000 | 3.34e-06 | 0.5000 | -0.001000 |
| 0.5 | -0.2500 | 0.1 | 0.20 | 0.495973 | 0.496000 | 5.42e-05 | 0.5000 | -0.004000 |
| 0.5 | -0.2500 | 0.2 | 0.40 | 0.483556 | 0.484000 | 9.17e-04 | 0.5000 | -0.016000 |
| 1.0 | -1.0000 | 0.01 | 0.01 | 0.999987 | 0.999988 | 2.27e-10 | 1.0000 | -0.000013 |
| 1.0 | -1.0000 | 0.05 | 0.05 | 0.999687 | 0.999687 | 1.42e-07 | 1.0000 | -0.000313 |
| 1.0 | -1.0000 | 0.1 | 0.10 | 0.998748 | 0.998750 | 2.27e-06 | 1.0000 | -0.001250 |
| 1.0 | -1.0000 | 0.2 | 0.20 | 0.994963 | 0.995000 | 3.68e-05 | 1.0000 | -0.005000 |
| 2.0 | -4.0000 | 0.01 | 0.01 | 1.999997 | 1.999998 | 3.80e-12 | 2.0000 | -0.000003 |
| 2.0 | -4.0000 | 0.05 | 0.03 | 1.999937 | 1.999937 | 2.37e-09 | 2.0000 | -0.000063 |
| 2.0 | -4.0000 | 0.1 | 0.05 | 1.999750 | 1.999750 | 3.79e-08 | 2.0000 | -0.000250 |
| 2.0 | -4.0000 | 0.2 | 0.10 | 1.998999 | 1.999000 | 6.08e-07 | 2.0000 | -0.001000 |
| 3.0 | -9.0000 | 0.01 | 0.00 | 2.999999 | 2.999999 | 2.36e-13 | 3.0000 | -0.000001 |
| 3.0 | -9.0000 | 0.05 | 0.02 | 2.999979 | 2.999979 | 1.43e-10 | 3.0000 | -0.000021 |
| 3.0 | -9.0000 | 0.1 | 0.03 | 2.999917 | 2.999917 | 2.28e-09 | 3.0000 | -0.000083 |
| 3.0 | -9.0000 | 0.2 | 0.07 | 2.999667 | 2.999667 | 3.65e-08 | 3.0000 | -0.000333 |
| 5.0 | -25.0000 | 0.01 | 0.00 | 5.000000 | 5.000000 | 1.23e-14 | 5.0000 | -0.000000 |
| 5.0 | -25.0000 | 0.05 | 0.01 | 4.999995 | 4.999995 | 3.15e-12 | 5.0000 | -0.000005 |
| 5.0 | -25.0000 | 0.1 | 0.02 | 4.999981 | 4.999981 | 5.03e-11 | 5.0000 | -0.000019 |
| 5.0 | -25.0000 | 0.2 | 0.04 | 4.999923 | 4.999923 | 8.05e-10 | 5.0000 | -0.000077 |
| 10.0 | -100.0000 | 0.01 | 0.00 | 10.000000 | 10.000000 | 7.28e-15 | 10.0000 | -0.000000 |
| 10.0 | -100.0000 | 0.05 | 0.01 | 9.999999 | 9.999999 | 2.13e-14 | 10.0000 | -0.000001 |
| 10.0 | -100.0000 | 0.1 | 0.01 | 9.999998 | 9.999998 | 2.31e-13 | 10.0000 | -0.000002 |
| 10.0 | -100.0000 | 0.2 | 0.02 | 9.999990 | 9.999990 | 3.59e-12 | 10.0000 | -0.000010 |

Tabloda `q/A = 1` ve üstü noktalar kapalı formun **dışındadır** ve tam orada sapma %5.7'ye çıkar: bu, sınırın
nerede olduğunu gösteren kanıttır.

## 4. Floquet üssünün hangi parçası negatif etkin kütleden gelir

Cevap, tanım gereği **tamamı**. `q = 0` limitinde bile `μ = A > 0` olduğu için kararsızlığın varlığı
modülasyona bağlı değildir; modülasyon yalnızca `O(q²)` mertebesinde düzeltme ekler. π başına temel oran
`A`, düzeltme `q²/(4A(1+A²))`; oranları

    |modülasyon| / temel = q² / (4A²(1+A²))

olur ve `A ≫ 1` için `q²/(4A⁴)` gibi düşer: **katkı büyük |a| limitinde kaybolur**. Madde 4'te istenen
"katkının sıfırlandığı analitik limitler" bunlardır:

- `q = 0` tam olarak: katkı sıfır (grid bunu hiç sağlamaz, çünkü `q = 0.4905·a`).
- `A → ∞` sabit `q` ile: katkı `q²/(4A³)` gibi sıfıra gider.
- `q/A → 0` genel olarak: aşırı sönümlü köşe (`m_ψ ≫ m_Φ`) bunu fiilen gerçekleştirir.

## 5. Gridde durum: q/A ≫ 1 ve bunun sonucu

Gridde `q = 0.4905·a` **tam olarak** geçerlidir (kaynak kodun tanımından), dolayısıyla
`q/A = 0.4905·A`. `A` 0.1 ile 273 arasında değiştiği için gridin neredeyse tamamı `q/A ≤ 0.5` koşulunu
**ihlal eder**. Bunun iki sonucu vardır:

1. Özet yanıtta geçen "%6.01 katkı" ifadesi, kapalı formun **geçerlilik dışı** bir bölgede
   değerlendirilmesidir: bir ölçüm değil, bir **ekstrapolasyondur**. Bu, JSON'a `extrapolation_warning`
   olarak yazılmıştır ve hiçbir yerde ölçüm gibi sunulmaz.
2. Gridde güvenle söylenebilecek tek şey **Sturm çemberidir**: `|a| > 2|q|` (gridde yalnızca 1.02× ile
   sağlanır) olduğunda `Q(z) = a − 2q cos 2z ≤ 0` noktasaldır ve

       √(|a| − 2|q|) ≤ μ ≤ √(|a| + 2|q|).

   Bu çember **işareti belirlemez** ve büyüklüğü de daraltmaz: taban değerin %14 altından %41 üstüne kadar
   izin verir. Yani gridde "modülasyon katkısı %6'dır" demek yanlış; "katkı çemberin izin verdiği kadar,
   işareti bu bölgede kanıtlanmamıştır" demek doğrudur.

Katkıyı gridde kesinleştirmenin yolu `(a, q)` grid değerlerinde monodromiyi **sayısal** kurmaktır: bu bir
iki parametreli lineer ODE entegrasyonudur, bir PTUM kampanyası değildir, ama O4.2 kapsamı dışında
bırakılmıştır (madde 9: yeni fiziksel sonuç üst katmana taşınmaz; kapsam genişletmesi yeni görev tanımı
gerektirir).

## 6. İki bölgede aynı işaret, iki farklı gerekçe

Gridde `parametric_mu_per_pi` işaretleri (ekstrapolasyon olarak) ve geçerli bölgedeki tablo değerleri hep
negatiftir. Aynı işarete iki farklı gerekçeyle varılır; ama yalnızca geçerli bölgedeki gerekçe **teorem**dir.
Bu ayrım korunmalıdır, aksi halde ekstrapolasyon teorem gibi okunur.

## 7. Bu belgenin kanıtlamadığı şeyler

- Gridde modülasyon katkısının **işareti** kanıtlanmamıştır; yalnızca `q/A ≪ 1` bölgesinde kanıtlanmıştır.
- `μ`'nün griddeki değerini O4.1 monodromi ile hesaplamıştı; O4.2 o hesabı tekrarlamaz, onu **okur**.
- "Parametrik rezonans enerji pompalıyor" beklentisi burada çürütülmüş sayılmaz: çürütülen, bu modelin
  potansiyeliyle yazılmış Mathieu denklemindeki `O(q²)` düzeltmesinin işaretidir. Başka bir potansiyelde
  rezonans farklı davranabilir; O4.2 bunu genelleştirmez.
