# O4.2 — Doğrusal Büyüme: Yerel Üs, Floquet Üssü ve Sonlu Zaman Sınırları

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2, madde 2 ve 6 (doğrusal kararsızlık, büyüme sınıfları, üst/alt sınır, geçerlilik)
**Etiket:** `ANALYTICALLY_DERIVED` (sınıflandırma ve sınırlar), `DERIVED_WITH_APPROXIMATIONS` (Floquet penceresi)
**Kaynak JSON:** `O42_EQUATIONS.json`, `O42_LINEAR_GROWTH.json`

Bu belge hiçbir PTUM parametre setini evrimleştirmez. Buradaki bütün sayılar ya kapalı formdan ya da
kaynak koddaki (`ptum_task1_simulation.py`) tanımlardan türetilmiştir; hiçbiri bir simülasyon sonucu değildir.

## 1. Eylemden pertürbasyon denklemine

Eylem ve normalizasyonlar `O42_EQUATIONS.json` içinde tam olarak verilmiştir. Buradaki tek kritik nokta,
pertürbasyon denkleminin **yaklaşık değil**, kaynak kodun tanımı içinde **tam** olmasıdır:

    δψ̈ + 3H δψ̇ + m_eff²(Φ) δψ = 0,      m_eff²(Φ) = m_ψ²(Φ²/Φ_c² − 1),
    L = d²/dt² + 3H d/dt + m_eff²(Φ(t)),  ψ_b = 0.

`ρ_ψ` ve `p_ψ` ψ ve ψ̇'de ikinci mertebedir; dolayısıyla ψ_b = 0 yüzeyinde ∂H/∂ψ = ∂H/∂ψ̇ = 0 ve H'ın
pertürbasyonu birinci mertebede **düşer**. Bu, "lineerleştirme" adının hakkını veren tek adımdır; burada
atılan hiçbir terim yoktur. ψ_b ≠ 0 olduğunda denklem `+3λ_ψψ_b²δψ` terimini kazanır ve bu durum O4.2'de
kullanılmaz (kaynak kodun Jacobian'ı da bu terimi `J[3,2] = −m_eff² − 3λ_ψψ_b²` olarak taşır; testte
ψ_b = 0'da tam eşleştiği, ψ_b ≠ 0'da koptuğu ayrıca gösterilmiştir).

## 2. Çözüm ailelerinin sınıflandırılması

Zamanla değişen katsayılı denklem için üç aile vardır ve üçü de gridde fiilen görünür:

| Φ/Φ_c | rejim | γ (GeV) | γ/\|m_eff\| |
|---|---|---|---|
| 1.2 | oscillatory_decay | -4.9365e+09 | — |
| 1.05 | oscillatory_decay | -4.9365e+09 | — |
| 1.0 | marginal | -4.9365e+09 | — |
| 0.99 | exponential_growth | 1.4057e+12 | 0.996507 |
| 0.9 | exponential_growth | 4.3540e+12 | 0.998868 |
| 0.5 | exponential_growth | 8.6553e+12 | 0.999430 |
| 0.0 | exponential_growth | 9.9951e+12 | 0.999506 |

Sınıflandırma şu üç rejimden oluşur ve ayrık değildir:

1. **Aşırı sönümlü / adiabatik** (`|m_eff| ≪ H`): γ = |m_eff|²/(3H)·[1 − 4|m_eff|²/(27H²) + …]; kareköksüz,
   Φ(t)'nin bir fonksiyoneli. Ayrı belge: `ASIRI_SONUMLU_O42.md`.
2. **Sönümlü salınım** (`m_eff² > 0`, yani |Φ| > Φ_c): pozitif özdeğer yoktur, en büyük gerçek kısım
   γ = −3H/2, yani genlik `e^{−3Ht/2}` ile söner.
3. **Tahyonik büyüme** (`m_eff² < 0`): bir pozitif, bir negatif özdeğer;
   γ = ½(−3H + √(9H² + 4|m_eff²|)) = 2|m_eff²|/(3H + √(9H² + 4|m_eff²|)).

Son eşitlik cebirsel bir yeniden yazımdır (rasyonelleştirme) ve aşırı sönümlü köşede iki adet 3H
mertebesindeki sayının birbirinden çıkarılmasından doğan yıkımı önlemek için kullanılmıştır; O4.2'nin
ilk çalıştırmasında tam bu köşede `gamma = 0` hatası alınmış ve bu biçimle giderilmiştir.

## 3. Yerel üs ile Floquet üssü ayrı nesnelerdir

- **Yerel üs** γ(Φ) = ½(−3H + √(9H² + 4|m_eff²(Φ)|)): **anlık konfigürasyonun** fonksiyonu, içinde zaman yok.
- **Floquet üssü** μ = (1/T_Φ)·ln|λ₊|: bir Φ periyodu üzerinde lineer sistemin **yörünge** özelliği.

İkisi ancak modülasyon ya yavaş ya da ilgisizse örtüşür. O4.1 gridde örtüşmeyi %9.9 içinde bulmuştu;
O4.2 bunu bir kimlik olarak değil, bir yaklaşıklık olarak kaydeder: μ ≤ sabit katsayılı oran, her zaman.
Pompa sınırı γ'yı, kararlılık iddiası μ'yü kullanır; ikisi de enerji değildir.

## 4. Floquet yaklaşımının geçerlilik penceresi

Floquet üssü sonsuz periyodik denklemin özelliğidir. Kampanya penceresi `t ∈ [0, 20/μ]` olduğu için
"pencere kaç periyot içeriyor" sorusu ayrı ayrı yanıtlanmalıdır:

| ölçüt | değer |
|---|---|
| satır sayısı | 45 |
| en az 1 Φ-periyodu içeren satır | 18 |
| en az 10 Φ-periyodu içeren satır | 12 |
| periyot aralığı | 5.861e-6 … 1853.338 |

Bu, O4.2'nin en can sıkıcı ama en dürüst sonuçlarından biridir: **45 satırın 27'sinde pencere bir modülasyon
periyodunun bile altındadır.** Orada Floquet üssü, kampanyanın göreceği büyümeyi değil, denklemin asimptotik
eğilimini anlatır; fiilen görülen büyüme yerel integraldir. "Floquet büyümesi = kampanya büyümesi" eşitlemesi
bu yüzden yalnızca periyot sayısının ≥ 1 (hatta ≫ 1) olduğu satırlarda savunulabilir.

## 5. Sonlu zaman büyümesi: iki sınır ayrı ayrı

`|Φ| ≤ A_Φ` (enerji korunumu, Φ_c'nin altında dönüm noktası) olduğu için `|m_eff²|` pencere boyunca
`[m_ψ²(1−ρ_A²), m_ψ²]` aralığında kalır (ρ_A = A_Φ/Φ_c = 0.99518). γ, `|m_eff²|`'nin monoton artan
fonksiyonu olduğundan **aynı T penceresi** üzerinde

    G_alt = γ(m_ψ²(1−ρ_A²))·T  ≤  G  ≤  G_üst = γ(m_ψ²)·T.

Bu, gevşek ama **ispatlı** bir çemberdir; aradaki fark analitik bilgisizliğin kendisidir (geçerli satırlarda 10.2× ile 94.7×
arası; taban tabana 103.5×'e kadar çıkar). Gereksinim, klasik alanın kuantum tabanı aşması için gereken üs olarak tanımlanır:
`G ≥ req = ln(ψ_0/(H/2π))`, çünkü ancak o zaman ilk genlik tabanın üstündedir.

**45 satırın dağılımı:** 29 ispatlı yeterli · 0 ispatlı yetersiz ·
9 kararsız · 7 klasik olarak tanımsız.
Hiçbir satırda pompanın **yetersiz** olduğu ispatlanmamıştır; 9 satırda çember gereksinimi iki yandan sarar.
Geçerli 38 satırda aralıklar şöyledir: G_üst ∈ [41.5167, 141.7762], G_alt ∈ [0.4384, 13.9372],
gereksinim ∈ [0.9908, 18.2601] ve çemberin genişliği (G_üst/G_alt) ∈ [10.17, 94.7].
Genişliğin bu kadar büyük olması bir başarısızlık değil, sınırın ne kadar gevşek olduğunun ölçüsüdür:
γ, `|m_eff²|`'nin kareköküyle ölçeklendiği için, Φ'nin dönüm noktasına yakın olduğu anlarda oran
büyüme hızının yalnızca %9.8'ini taşır.

## 6. Kapalı form: aşırı sönümlü köşede iki sınır da saf sayıdır

`m_ψ ≫ H` iken hem oran hem pencere m_ψ ile ölçeklendiği için (T = 20/μ ∝ 1/m_ψ) çember sabitlere çöker:

    G_üst → 20/√(1−0.99²) = 141.77624,   G_üst = 141.78·(1 − (3/2)(H/m_ψ)) düzeltmesiyle,
    G_alt → G_üst·√(1−ρ_A²) = 13.93718,
    req   = ln(2π·0.141067·(m_ψ/H)/√λ_ψ),
    yeterlilik ⇔ m_ψ/H ≤ 1.274e+06·sqrt(lambda_psi).

Bu kapalı koşul, çemberin verdiği kararla **30/30** satırda
birebir aynı sonucu verir. Sonuç şudur: aşırı sönümlü köşede pompanın yeterliliği yalnızca `m_ψ/H` ve `λ_ψ`'ye
bağlıdır; `V₀` yalnızca `m_ψ/H` üzerinden girer. `m_ψ` büyüdükçe gereksinim logaritmik, alt sınır sabit
kaldığı için **kesişme noktası** vardır: bu gridde 1e15 GeV'lik satırların bir kısmı tam bu yüzden kararsız
kalmaktadır.

## 7. Kararsız (unresolved) dokuz satır

| V₀ (GeV⁴) | m_ψ (GeV) | λ_ψ | m_ψ/H | periyot | G_alt | G_üst | req |
|---|---|---|---|---|---|---|---|
| 1e55 | 1e15 | 0.01 | 9608948.811 | 0.000 | 13.9372 | 141.776 | 18.260 |
| 1e55 | 1e15 | 0.1 | 9608948.811 | 0.000 | 13.9372 | 141.776 | 17.109 |
| 1e55 | 1e15 | 1.0 | 9608948.811 | 0.000 | 13.9372 | 141.776 | 15.958 |
| 1e58 | 1e15 | 0.01 | 303861.642 | 0.000 | 13.9365 | 141.776 | 14.806 |
| 1e61 | 1e11 | 0.01 | 0.961 | 58.608 | 0.4384 | 41.517 | 2.142 |
| 1e61 | 1e11 | 0.1 | 0.961 | 58.608 | 0.4384 | 41.517 | 0.991 |
| 1e63 | 1e13 | 0.01 | 9.609 | 5.861 | 4.0228 | 121.361 | 4.445 |
| 1e64 | 1e13 | 0.01 | 3.039 | 18.533 | 1.3742 | 88.123 | 3.293 |
| 1e64 | 1e13 | 0.1 | 3.039 | 18.533 | 1.3742 | 88.123 | 2.142 |

Bu dokuz satır rastgele değildir: altısı `m_ψ = 1e15` (gereksinim logaritmik büyürken alt sınır 13.94'te
doyar), üçü ise `m_ψ ~ H` olan aşırı sönümlü köşededir; orada çember 94× ve 64× geniştir, çünkü γ, Φ'nin
nerede durduğuna göre iki mertebe değişir. Kapalı çözüm için bkz. `ASIRI_SONUMLU_O42.md`.

## 8. Klasik olarak tanımsız yedi satır

`m_ψ = 1e11` ve `V₀ ≥ 1e61` olan yedi satırda `ψ_0 < H/2π`: kuyu tabanı kuantum tabanının altında, yani
"klasik alan kuyuya düşer" cümlesi kurulamaz. O4.2 bu satırları **hariç tutar**, onları "kararsız" saymaz.
O4.1 aynı sayıyı (`n_classically_valid = 38`) vermişti; O4.2 burada o 7 satırı **adlandırır**: hepsi
`m_ψ = 1e11` ve `V₀ ≥ 1e61` köşesindedir, yani `m_ψ/H ≤ 1` iken kuyu tabanı `H/2π`'nin altındadır.

## 9. Bu belgenin kanıtlamadığı şeyler

- G çemberi bir **üs** çemberidir; son alan değerini ya da son enerjiyi sertifikalamaz (bkz. `ENERJI_AKTARIMI_O42.md`).
- Kapalı form yalnızca `m_ψ ≫ H` köşesinde geçerlidir; `m_ψ/H ≲ 30` satırlarında kullanılmamıştır.
- Floquet penceresi 27 satırda bir periyottan kısadır; buralarda μ bir yörünge tahmini değildir.
- `x` ve `y` gibi yörünge istatistikleri hesaplanmamıştır: onlar P01'in işidir ve O4.2'de yasaktır.
- Bu belge hiçbir kuantum kompozisyonunu hesaba katmaz; taban yalnızca bir gereksinim eşiği olarak girer.
