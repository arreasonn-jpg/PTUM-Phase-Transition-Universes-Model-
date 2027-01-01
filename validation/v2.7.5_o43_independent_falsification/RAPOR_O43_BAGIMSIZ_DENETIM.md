# O4.3 — Bağımsız Matematiksel Çürütme Denetimi

**Tarih:** 2026-12-25
**Paket:** `validation/v2.7.5_o43_independent_falsification/`
**Denetlenen paket:** O4.2 — `validation/v2.7.4_energy_transfer_audit/` (salt-okunur, **değiştirilmedi**)
**Kod:** `code/ptum_o43_independent.py` (~1500 satır, tek dosya)
**Testler:** `tests/test_ptum_o43_independent.py` (yalnızca bu paketin kendi kodunu sınar)
**Makine-okunur sonuçlar:** `O43_MATHIEU.json`, `O43_ENERGY.json`, `O43_GROWTH.json`, `O43_THRESHOLDS.json`,
`O43_CLAIMS.json`, `O43_COUNTEREXAMPLES.json`, `O43_VERDICTS.json`, `O43_IMMUTABILITY.json`,
`O43_INVARIANCE.json`, `O43_RECONCILIATION.json`, `SHA256_MANIFEST_O43.json`

> **Bu bir doğrulama kampanyası değildir.** Yeni parametre taraması, optimizasyon, fiziksel kampanya veya
> P01 koşumu yapılmamıştır. Buradaki her sonuç **klasik, homojen, iki alanlı bir modelin matematiksel**
> özelliğidir. Hiçbir sonuç gözlemsel başarı, fiziksel doğrulama veya evren üretimi olarak sunulamaz.
> Bir iddianın çürütülmesi teoriyi zayıflatır; kanıtlanması teoriyi **fiziksel olarak doğrulamaz**.

---

## 1. Amaç ve soru

O4.2 dört matematiksel sonuç yayımladı: (A) parametrik terimin işareti, (B) enerji aktarım terimi,
(C) büyüme sınırları ve enerji tavanı, (D) `Q`–`w`–`y` eşik mantığı. O4.3'ün sorusu tek cümledir:

> Bu dört sonuç, O4.2'nin kendi kodu ve ara sonuçları **kullanılmadan** yeniden türetildiğinde ayakta kalıyor mu?

Yanıt: **ikisi tamamen, ikisi kısmen; beş iddia geri çekilmiştir.**

## 2. Bağımsızlık kuralları (ve nasıl uygulandığı)

| kural | uygulama |
|---|---|
| O4.2 kodu import edilmez | `validation/v2.7.4_energy_transfer_audit` hiçbir yerde import edilmez; `ptum_task1_simulation` de kullanılmaz |
| O4.2 JSON'ları türetmeye girmez | yalnızca `O43_RECONCILIATION.json` içinde **sayım karşılaştırması** için okunur ve bu blok hiçbir denetimin girdisi değildir |
| Aynı kaynak fonksiyonu tekrar çağırmak bağımsız türetme sayılmaz | enerji aktarımı etkiden Euler–Lagrange ile; Mathieu indirgemesi hareket denkleminden; eşikler yalnızca tanımlardan |
| Tek bir sayısal örnek evrensel iddiayı kanıtlamaz | işaret iddiaları ya sembolik türetme ya da **karşı örnek taraması** ile sınanır |
| Sentetik kontroller fiziksel doğrulama sayılmaz | Mathieu monodromileri "prescribed" (öngörülmüş) hesaplardır; rapor bunu her yerde böyle adlandırır |

**Dış girdiler:** yalnızca (i) P01 v1.0 ön-kaydı (parametre değerleri, ızgara, eşik bloğu hash'i — bir
*çıktı* değil), (ii) numpy/scipy/sympy. Ön-kayıt dosyası ve eşik bloğu hash'i değişmemiştir
(`O43_IMMUTABILITY.json`: `prereg_unchanged: true`, `threshold_block_matches: true`), O4, O4.1, O4.2
paketlerinin manifestleri **boş uyuşmazlıkla** doğrulanmıştır (`all_frozen_packages_ok: true`).

## 3. Yöntem: üç sembolik + üç sayısal yol

| yol | ne yapar | nerede |
|---|---|---|
| S1 Floquet temsili | `x = e^{(A+q²σ)z}P(z)` açılımı, çözülebilirlik koşulu | Denetim A |
| S2 Hill/Fourier determinantı | üç terimli rekurrens + seküler koşul (S1'den bağımsız) | Denetim A |
| S3 adyabatik ortalama | `⟨A√(1+ε cos2z)⟩ = A(1 − ε²/16)` | Denetim A |
| N1 ölçekli adım çarpımı | büyüyen çarpanı logaritmada tutan, taşmayan monodromi | A, C |
| N2 Riccati | `r' = f − r²`, `μ = (1/π)∫r dz`; yakınsama koşulu denetlenir | A |
| N3 temel matris ODE | `DOP853` ile tek periyotluk temel matris (farklı ayrıklaştırma) | A |

N1–N3 birbirinden bağımsızdır; ızgarada bulundukları her yerde en büyük saçılma **6.3 × 10⁻⁶**'dır.

## 4. Denetim kararları (her denetim için ayrı karar)

### Denetim A — Mathieu işareti: **KISMEN ÇÜRÜTÜLDÜ**

* **Ayakta:** `μ₂ = −1/(4A(1+A²))`. Üç bağımsız sembolik yoldan türetildi, 12 noktada sayısal olarak
  **1.06 × 10⁻⁵** bağıl doğrulukla sınandı. `q/|a| = ρ²/(4(1−ρ²/2))` bağıntısı da türetilmiş bir
  kimliktir (ρ = 0.99516 için 0.49043; kodda "q = 0.4905 a" olarak geçen ilişki budur).
* **Ayakta:** ızgarada satır satır `μ < A` (13 satır iki-üç bağımsız yolla, 2 satır yalnızca adyabatik
  limitle; en büyük `μ/A = 0.999983`).
* **Geri çekildi (A3):** "parametrik modülasyon büyümeyi asla pompalayamaz". Karşı örnekler:
  `(A, q) = (1, 5) → μ/A = 1.52`; `(0.1, 1) → 2.70`; `(2, 20) → 1.42`.
* **Geri çekildi (A4):** "ızgara `q/A ≤ 0.5`'i ihlal ettiği için %6'lık sayı kontrolsüzdür". `q/A` **yanlış
  göstergedir**. Doğru göstergeler: tekdüzelik için `u = q/(2√(1+A²))` (ızgarada 4.2 … 1.3 × 10⁶, yani
  **feci biçimde ihlal**), düzeltmenin büyüklüğü için `η = q²/(4A²(1+A²))` (≈ 0.0577, sabit). Kapalı formun
  ızgarada %3 doğrulukla çalışması **ortalama alma rastlantısıdır**, kontrollü açılımın kanıtı değildir.
* **Geri çekildi (A6):** "a < 0 ⇒ her zaman kararsız". `a = −0.09` için `q ∈ [0.45, 0.80]` **kararlı**,
  `a = −0.25` için `q ∈ {0.80, 1.00}` **kararlı**. Doğrusu: Sturm şeridi `|a| ≥ 2|q|` içinde kararsız.
  Izgara `q = 0.981·|a|/2`'de olduğu için hata görünmez kalmıştı.
* **Yeni sınır:** indirgemenin attığı `3Hδψ̇` terimi `H/m_Φ = 0.4007` ile `1.5H/γ` kadar kaydırma yapar:
  10 satırda ≤ %10, **5 satırda 0.24 … 69**. Bu satırlarda sönümsüz Mathieu denklemi modeli değil, yalnızca
  bir denklemi tanımlar. Sönümleme büyümeyi yalnızca azaltabildiği için "pompalanma yok" sonucu ayakta
  kalır; **kapalı form değeri** ayakta kalmaz.

### Denetim B — Enerji aktarımı: **BİR CÜMLE GERİ ÇEKİLEREK AYAKTA KALIR**

* Etkiden Euler–Lagrange satırları türetildi; `Q = ½(dm_eff²/dt)ψ²` **iki bağımsız sembolik yoldan** (satır
  kombinasyonu ve sektör sürekliliği) tam olarak elde edildi (sembolik fark `0`).
* Sayısal: `dm_eff²/dt` merkezi farkı ile kuplaj formu **2.9 × 10⁻¹¹** bağıl farkla örtüşür; süreklilik
  kalıntısı `0` … `1.2 × 10⁻¹⁶`.
* Sektör sürekliliği ve toplam korunum sembolik olarak kanıtlandı; `Q`'nun işareti (`Φ` yuvarlanırken
  negatif) ve akış yönü bağımsız olarak kuruldu.
* Minimumdan çıkarılmış potansiyelde ek türev terimi `−dV_min/dt` **iki ayrı yoldan** doğrulandı:
  `Q_exc = ½(dm_eff²/dt)(ψ² − ψ_min²)`.
* Ham ve çıkarılmış konvansiyonlar **dinamik olarak** eşdeğerdir (ψ satırı değişmez, toplam potansiyel
  aynıdır), **`w` için eşdeğer değildir**.
* **Geri çekildi (B5):** "kuyu derinleşirken uyarım enerjisi artar" **koşulsuz doğru değildir**;
  `|ψ| > ψ_min` için işaret ters döner (ölçüldü: `ψ/ψ_min = 2` → `Q_exc = −2.14e60`).

### Denetim C — Büyüme sınırları: **KISMEN ÇÜRÜTÜLDÜ**

* `γ(x) = 2x/(3H + √(9H²+4x))` ve monotonluğu **kanıtlandı** (`dγ/dx = 1/√(9H²+4x) > 0`).
* `G` bir **genlik** üssüdür; `Δρ_δ = ρ_δ(0)(e^{2G}−1)`; tohum yoksa enerji yoktur. Üst sınır yeterlilik
  kanıtlayamaz (mantık).
* **Yeniden üretildi:** 29 / 0 / 9 / 7 sınıflaması ve `G_upper ∈ [41.5167, 141.7762]`,
  `G_lower ∈ [0.4384, 13.9372]`, `req ∈ [0.9908, 18.2601]` aralıkları birebir aynı. Floquet periyot
  sayımı da aynı: 18/45 ≥ 1 periyot, 12/45 ≥ 10 periyot.
* **Geri çekildi (C6):** "her ızgara satırında `m_eff² < 0` her zaman". Ön-kayıt başlangıcı
  `Φ₀ = (1+offset)Φ_c` olduğu için alan **her yarım çevrimde** `Φ_c`'yi geçer:
  duty = 0.910 (offset 0.01), 0.726 (offset 0.10).
* **Daraltıldı (C7):** "29 satır kanıtlanmış yeterli" ifadesi, `A_Φ = 0.99516Φ_c` ve `duty = 1` varsayımına
  bağlıdır. Ön-kayıt başlangıcıyla `min|m_eff²| = 0 → G_lower = 0` ve sayım **0 yeterli / 38 çözülemedi / 7
  geçersiz** olur. Aritmetik doğru; **fiziksel kanıt olarak devredilemez**.
* **Çözülmemiş uyuşmazlık:** geri tepme ihlali satır sayısı bu denetimde **11**, O4.2'de 17. Tanım farkı
  (payda) olarak kaydedildi, çözülmedi.
* Ek kayıt: `ε_H(Φ_c) = 2.017` (kod) / `2.036` (metin), yani `Φ_c` bir `ε_H = 1` uç noktası **değildir**;
  `½Φ̇² ≤ V/2` girdisi bu noktada savunulamaz.

### Denetim D — Eşik mantığı: **İKİ SABİT DÜZELTİLEREK AYAKTA KALIR**

* `w_exc = (Qy−1)/(3Qy−4y+1)`, `w_raw = Q/(3Q−4)`, `R = (Q−1)/Q = 1 − 1/Q`, `q = Q/2`: hepsi yalnızca
  tanımlardan ve virial teoreminden sembolik olarak türetildi.
* **Gerekli ve yeterli koşullar ayrı ayrı verildi:** T1 ⇔ `Q ≥ 1/(1−r₁)`; T3 ⇔ `Q ≥ 10` (y'siz, tam);
  T2 (uyarım) ⇔ `Q ≥ Q*(y) = (92y−83)/(9y)`, **`1 ≤ Q < 4/3` şeridi hariç**; T2 (ham) ⇔ `Q ≥ 10.2222`.
* **Denklik: yok.** `Q*(6.6357) = 8.832 ≠ 10`.
* **Yuvalanma: koşullu.** `T3 ⇒ T2` ⇔ `y < 41.5`. O4.2'nin **18.2 sabiti yanlıştır**. Ayrıca ham
  konvansiyonda yuvalanma **hiç yoktur** (10 < 10.2222).
* **Bağımsızlık: yok.** Üç ölçüt de tek istatistiğe (`Q`) indirgenir; T2 ek olarak `y`'ye bağlıdır.
  "Üç bağımsız test" yoktur; iki eşik + bir gizli argüman vardır.
* **Yeni:** `w_exc`'nin paydası `1 ≤ Q < 4/3` şeridinde **fiziksel bölgede** sıfırlanır
  (`y = 1/(4−3Q)`, ör. `Q = 1.1, y = 1.4286`). Küçük salınımlar tam bu şeritte yaşadığı için T2'nin
  tek-eşitsizlik okuması **parçalı** yazılmak zorundadır.
* Tek bir yayımlanmış satırdan okunan eşiğin evrenselleştirilmesi riski tablolandı: `Q*(y)` 1.0'den
  10.2222'ye gider.

### Denetim E — Kanıt sınıflandırması: **SAĞLANDI**

28 iddia, yedi alanla (denklem, varsayım, geçerlilik bölgesi, bağımsız türetme yolu, sayısal yöntem,
karşı örnek, kanıtın sınırı) ve altı etiketli kapalı küme içinde sınıflandırıldı:
**12 `MATHEMATICALLY_PROVEN`, 5 `CONDITIONALLY_SUPPORTED`, 3 `NUMERICALLY_REPRODUCED`, 5 `RETRACTED`,
2 `UNRESOLVED`, 1 `ANALYTICALLY_DERIVED`.**

## 5. P01 ve değişmezler

| kalem | durum |
|---|---|
| P01 kampanyası | **başlatılmadı** (`campaign_started: false`) |
| P01 v1.0 | değiştirilmedi, v1.1 açılmadı |
| Eşikler / parametreler | değiştirilmedi (blok hash doğrulandı) |
| O4, O4.1, O4.2 paketleri | salt-okunur; manifestleri uyuşmazlıksız |
| PR #36 | OPEN (birleştirilmedi) |
| PR #37 | DRAFT |
| Gate 5 | **NOT MET** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Stage-5 | **CLOSED** |
| Yeni sonuçların üst katmana devri | **yapılmadı** |

Eski raporlar **düzenlenmedi**. Geri çekilen iddiaların düzeltmesi yalnızca bu raporda ve bu paketin
JSON'larındadır; O4.2 belgeleri tarihsel kayıt olarak olduğu gibi kalır.

## 6. Bu paketin kanıtlamadığı şeyler (özet)

1. Hiçbir fiziksel doğrulama yoktur; hiçbir gözlemsel başarı iddiası yoktur.
2. `G`/`G_lower` hesapları **klasik, homojen, iki alanlı** bir modelin özellikleridir; gravitatyonel geri
   tepme, anharmoniklik, ışınım, termalizasyon kapsam dışıdır.
3. "PTUM evren üretir" ifadesi bu pakette **desteklenmez**; yalnızca belirli bir klasik modelin belirli
   cebirsel özellikleri denetlenmiştir.
4. Sentetik Mathieu hesapları öngörülmüş (prescribed) kontrollerdir; fiziksel kanıt değildir.
5. `Φ_c`'nin kökeni açıklanmamıştır (`UNRESOLVED`); ön-kayıt metni ile kod arasındaki `V_eff` farkı
   (`V_c` oranı 1.9903, `H` oranı 1.4115) kapatılmamıştır.

---

## Tamamlananlar

* Etki düzeyinden bağımsız model kurulumu (potansiyel, `m_eff²`, kuplaj, yoğunluk, basınç, Hubble, iki
  hareket denklemi satırı) — O4.2 kodu import edilmeden.
* Denetim A: `μ₂ = −1/(4A(1+A²))` üç sembolik + üç sayısal yolla; `q/|a|` kimliği; ızgaranın 15 geometrisi
  için kararlılık haritası (13 tam + 2 adyabatik); pompalama karşı örnekleri; kararlı adacıklar; sönümleme
  geçerlilik analizi.
* Denetim B: `Q`'nun iki bağımsız türetmesi; sektör sürekliliği; işaret ve akış yönü tablosu; çıkarılmış
  konvansiyonda ek türev terimi (iki yol); ham/çıkarılmış eşdeğerliği.
* Denetim C: `γ` monotonluğunun kanıtı; `G`'nin genlik yorumu; 29/0/9/7'nin birebir yeniden üretimi;
  5 değişkenli sınıflama tablosu; Floquet periyot sayımı; `|V_min|` tavanının koşulları.
* Denetim D: `w_exc`, `w_raw`, `R`, `q = Q/2` türetmeleri; eşiklerin gerekli-yeterli koşulları; denklik /
  yuvalanma / bağımsızlık kararları; **18.2 → 41.5** düzeltmesi; kutup şeridinin keşfi.
* Denetim E: 28 iddia × 7 alan × 6 etiket; 11 kalemlik karşı örnek kaydı; bağımsızlık beyanı.
* 10 JSON artefaktı + SHA-256 manifesti; değişmezlik ve değişmezlik-dışılık (immutability/invariance)
  blokları; paketin kendi kodunu sınayan ayrı test dosyası.

## Kalanlar

* İki ızgara geometrisi (`A = 1.74 × 10⁵`, `5.50 × 10⁶`) için **tam** Floquet üssü yok; yalnızca adyabatik
  limit var. Gerekçe: `float64` adım çarpımı için gereken adım sayısı ve Riccati'nin sertliği.
* Geri tepme ihlali satır sayısındaki 11 ↔ 17 uyuşmazlığı çözülmedi (tanım farkı).
* Ön-kayıt metni ↔ kod `V_eff` farkı (`V_c` oranı 1.9903) kapatılmadı.
* `Φ_c`'nin kökeni açıklanmadı (`ε_H(Φ_c) = 2.017 ≠ 1`).
* Sönümlemenin baskın olduğu 5 satır için sönümlü, zamana bağlı katsayılı bir büyüme hesabı yapılmadı.
* `1 ≤ Q < 4/3` şeridinde T2'nin parçalı biçimi yazılmadı (yalnızca kutup lokusu ve örnek tablo verildi).

## Çürütülen veya daraltılan iddialar

| ID | iddia | işlem | onu öldüren sayı |
|---|---|---|---|
| A3 | "parametrik modülasyon büyümeyi asla pompalayamaz" | **GERİ ÇEKİLDİ** | `(A, q) = (1, 5) → μ/A = 1.522`; `(0.1, 1) → 2.703` |
| A4 | "ızgara `q/A ≤ 0.5`'i ihlal ettiği için %6 kontrolsüz" | **GERİ ÇEKİLDİ** | `u = q/(2√(1+A²))` ızgarada 1.3 × 10⁶'ya çıkar; `q/A` yanlış parametre |
| A6 | "a < 0 ⇒ her zaman kararsız" | **GERİ ÇEKİLDİ** | `a = −0.09`, `q ∈ [0.45, 0.80]` kararlı |
| B5 | "kuyu derinleşirken uyarım enerjisi artar" (koşulsuz) | **GERİ ÇEKİLDİ** | `ψ/ψ_min = 2 → Q_exc = −2.14e60` |
| C6 | "`m_eff² < 0` her zaman" | **GERİ ÇEKİLDİ** | `Φ₀ = 1.01Φ_c` ⇒ duty 0.910, `min|m_eff²| = 0` |
| C7 | "29 satır kanıtlanmış yeterli" | **DARALTILDI** | ön-kayıt başlangıcıyla 29 → **0** yeterli, 38 çözülemedi |
| D5 | "T3 ⇒ T2, `y < 18.2`" | **DÜZELTİLDİ** | doğru sabit **41.5**; ham konvansiyonda yuvalanma yok |
| D8 | "T2 = tek `Q > Q*` eşitsizliği" | **DARALTILDI** | `1 ≤ Q < 4/3` şeridinde `w_exc` kutbu |
| C3 | `G_lower ≤ G ≤ G_upper` | **KOŞULLU** | 4 varsayımdan biri (duty = 1) çöküyor |
| A2 | "η ≪ 1'de modülasyon bastırır" | **KOŞULLU** | η ≈ 0.06'da hata zaten %3; u ≫ 1 |

Eski rapor **değiştirilmedi**; düzeltmeler bu tabloda ve `O43_CLAIMS.json` içindedir.

## Açık matematiksel problemler

1. **Sönümlü, zamana bağlı katsayılı Floquet teorisi.** `ψ̈ + 3H(t)ψ̇ + m_eff²(Φ(t))ψ = 0` için kesin üstel
   sınırlar; mevcut sonuç sönümsüz denklemin üssüne dayanıyor ve 5 satırda geçersiz.
2. **Sturm şeridi dışında (`q > |a|/2`) üssün analitik yapısı.** Kararlı adacıkların konumu ve `μ(q)`'nun
   monoton olmaması yalnızca sayısal olarak gösterildi.
3. **Büyük `A` için tekdüze asimptotik açılım.** `u = q/(2√(1+A²)) ≫ 1` iken serinin yeniden toplanması
   (adiyabatik yeniden normalleştirme) gerekli; bu yapılmadı. 1.7 × 10⁵ ve 5.5 × 10⁶ satırlarının tam
   üssü bu yüzden hesaplanamıyor.
4. **Kesin büyüme sınırları.** `G_lower`'ın doğru olması için `|Φ| < Φ_c` gerekli; `Φ`'nın kendi
   genliğinin geri tepmeyle değişmesi hesaba katılmadı. `G` için üst/alt sınırların kapalı formu yok.
5. **`w_exc`'nin kutup şeridinde eşik tanımı.** Parçalı tanım ve ölçüm stratejisi yazılmadı.
6. **`Φ_c`'nin belirlenmesi.** `ε_H(Φ_c) ≠ 1` olduğuna göre `Φ_c`'yi sabitleyen ilke nedir?
7. **Konvansiyon farkı.** `exp(−λΦ²/M²)` ile `exp(−λΦ²/2M²)` arasındaki fark (V_c'de 1.9903) hangi belge
   esas alınarak kapatılacak?

## Bir sonraki araştırma adımı

**Tek adım önerilir: (1) numaralı problem — sönümlü Floquet sınırı.** Gerekçe: bu paketin en zayıf halkası
orada. Somut plan:

1. `ψ̈ + 3H(t)ψ̇ + m_eff²(Φ(t))ψ = 0` için `x = e^{−3∫H/2}y` dönüşümüyle **keyfi `H(t)`** altında
   `y'' = (m_eff² + 9H²/4 + 3Ḣ/2)y` denklemini türetmek (bu pakette yalnızca sabit `H` durumu yazıldı).
2. Bu denklem için Mathieu benzeri bir indirgeme yapmak ve `3Ḣ/2` teriminin ızgara satırlarında
   `|m_eff²|`'ye oranını tablolamak.
3. Sönümlü üs için hem analitik üst sınır hem sayısal (N1-benzeri, ölçekli) bir çözücü yazmak; 5 satırı
   `unresolved` etiketinden çıkarmak.
4. Ancak bundan **sonra** Denetim C'nin yeterlilik sınıflamasını yeniden değerlendirmek.

P01 kampanyası bu adımdan **önce başlatılmamalıdır**; bu paketin tamamlanması ön-kaydı bilimsel olarak
geçerli kılmaz.

## Mühendislik olgunluğu

*(Bu bölüm teorinin doğruluğundan **ayrı** okunmalıdır. Tek bir yüzdeye indirgenmez.)*

| bileşen | durum | not |
|---|---|---|
| Kod kalitesi (tek dosya, saf fonksiyonlar) | **yüksek** | ~1500 satır, deterministik, manifestli |
| Tekrarlanabilirlik | **yüksek** | aynı girdi → aynı JSON; `manifest_mismatches: []` |
| Test kapsamı (bu paket) | **orta-yüksek** | yalnızca kendi kodunu sınar; ağır sayısal bloklar hızlı alt küme ile |
| Sayısal yöntem sağlamlığı | **orta** | 3 bağımsız yol; taşma/sertlik durumları `unresolved` olarak etiketleniyor, sessizce 0 yazılmıyor |
| Hata yayılımı / belirsizlik bütçesi | **düşük** | parametre belirsizliği yok (deterministik cebir), ama tanım belirsizlikleri var (V_eff konvansiyonu, geri tepme sayımı) |
| CI / süreç disiplini | **yüksek** | tam test paketiyle koşuyor, PR akışı korunuyor |
| Dokümantasyon (TR) | **yüksek** | ana rapor + 4 türetme belgesi + varsayım ve karşı örnek kayıtları |
| Ölçüm/deney altyapısı | **yok** | bu paket hiçbir ölçüm yapmaz |

**Mühendislik olgunluğu: "ara-yüksek", tek yüzde değil.** Zayıf noktalar: belirsizlik bütçesi ve tanım
belirsizlikleri (11 ↔ 17; V_eff konvansiyonu) — bunlar kodla değil **kararla** kapanır.

## Bilimsel doğrulama olgunluğu

*(Teorinin fiziksel doğruluğu. Mühendislik olgunluğuyla **birleştirilmez**.)*

| katman | durum |
|---|---|
| Matematiksel tutarlılık (cebir) | **yüksek** — 12 iddia kanıtlandı, 5 geri çekildi, düzeltmeler yazıldı |
| Sayısal yeniden üretim | **orta-yüksek** — 29/0/9/7 ve aralıklar birebir; 2 satır çözülemedi |
| Model içi fiziksel tutarlılık | **düşük-orta** — yeterlilik sayımı kendi başlangıç koşuluyla çelişiyor; sönümleme 5 satırda baskın |
| Ön-kayıt uyumu | **kısmi** — metin/kod `V_eff` farkı kapatılmadı |
| Gözlemsel doğrulama | **yok** |
| Bağımsız çoğaltma (dış ekip) | **yok** |

**Bilimsel doğrulama olgunluğu: "matematik olarak denetlenmiş, fiziksel olarak doğrulanmamış".**
Bu paket bir teoriyi doğrulamaz; bir teori hakkındaki **beş iddiayı geri çeker ve iki sabiti düzeltir**.
Geri çekmeler teorinin aleyhine, kanıtlamalar ise yalnızca cebirin lehinedir — ikisi aynı şey değildir.
