# O4.2 — Doğrusal Kararsızlık, Sonlu Zaman Büyümesi ve Enerji Aktarımı: Ana Rapor

**Paket:** `validation/v2.7.4_energy_transfer_audit/`
**Görev:** O4.2 — analitik denetim. **Kampanya yok, parametre taraması yok, optimizasyon yok.**
**Genel etiket:** `ANALYTICALLY_DERIVED` — ama bu etiket zayıf uçları gizlemek için kullanılmaz; en zayıf
alt sonuçlar `UNRESOLVED` ve `NOT_INDEPENDENTLY_VERIFIED` olarak adlarıyla durur.

## 0. Tek paragrafta cevap

Lineer kararsızlık, **etkin kütlenin işaretiyle** birebir aynı koşulda vardır: `m_eff²(Φ) < 0`, yani
`|Φ| < Φ_c`; gridin tamamında bu sağlanır ve başka hiçbir koşul gerekmez. Sonlu zamanda garanti edilen
büyüme iki ispatlı sınır arasındadır (`G_alt ≤ G ≤ G_üst`); 38 klasik-geçerli satırın **29'unda** pompa
gereksinimi karşılamaya **ispatlı yeterlidir**, 9'unda çember gereksinimi iki yandan sarar ve **hiçbirinde
yetersiz olduğu ispatlanmamıştır**. Bu büyümenin enerji karşılığı `Δρ = ρ_δ(0)(e^{2G} − 1)`'dir: bir
**çarpan** ilişkisi, bir kaynak değil — tohum sıfırsa enerji de sıfırdır ve tavan kuyu derinliğidir.
Parametrik modülasyonun katkısı `O(q²)`'de **kesinlikle negatiftir** (`μ = A − q²/(4A(1+A²))`): büyümenin
tamamı arka planın negatif etkin kütlesinden gelir, modülasyon ekleyemez, yalnızca azaltır. Aşırı sönümlü
köşede analitik **biçim** kapanır, **değer** kapanmaz (`UNRESOLVED`). `w` ve `Q` uzlaştırılmıştır: eşdeğerlik
iddiası yanlış, iç içe geçme doğru, bağımsızlık yanlış — üçü tek istatistiğin eşikleridir. P01'in ne
test edip ne edemeyeceği madde 5'te ayrı ayrı yazılmıştır ve **P01 bu paketle başlatılmaz**.

## 1. Kapsam

O4.2 şunları ister: (1) eylemden arka plan + pertürbasyon denklemlerinin yeniden türetilmesi, O4.1'in her
katsayısının bağımsız üretilmesi; (2) büyüme ailelerinin sınıflandırılması, yerel üs ile Floquet üssünün
ayrılması, alt/üst sınırların ayrı ayrı hesaplanması; (3) enerji yoğunluklarının tanımı, aktarım teriminin
türetilmesi, korunumun doğrulanması, büyüme ile enerji arasındaki bağın **eşitlik olmadığının** gösterilmesi;
(4) parametrik ve temel kararsızlığın ayrı ayrı raporlanması; (5) `w` ve `Q`'nun uzlaştırılması, üç iddianın
ayrılması; (6) her sonuç için geçerlilik ve yanlışlanabilirlik; (7) farklı yoldan bağımsız doğrulama;
(8) belgeler; (10) yedi sorunun ayrı ayrı cevaplanması.

## 2. Ne **yapılmadı**

- P01 kampanyası **başlatılmadı**; hiçbir PTUM parametre seti evrimleştirilmedi (`campaign_rows_integrated = 0`).
- P01 v1.0 ve v1.1 dosyaları **açılmadı**; ön-kayıt SHA-256'sı öncesi = sonrası.
- Hiçbir eşik değiştirilmedi; eşik bloğunun SHA-256'sı kayıtlı değerle eşleşiyor. T1'in kod/metin okuması
  arasındaki fark (Q>2 vs Q>4) **düzeltilmedi**, yalnızca belgelendi.
- Gate 5 / Gate 6 / Gate 8 / Stage-5 durumları ve PR #36 / PR #37 durumları **değiştirilmedi**.
- O4 ve O4.1 paketlerinin hiçbir dosyası değiştirilmedi (hash'leri yeniden doğrulandı).
- Üst katmana **hiçbir yeni fiziksel sonuç** taşınmadı; olgunluk 87.5 % HOLD, delta 0.0.

## 3. Yöntem: dört rota

| rota | matematik | ne için |
|---|---|---|
| A | lineer denklemi çöz, üssü oku | ana türetme |
| B | kuadratik Hamiltonian'ı varyasyonla türet | aktarım teriminin bağımsız kontrolü |
| C | Liouville/Wronskian (çözüm gerektirmez) | genlik sönümünün bağımsız kontrolü |
| D | kaynak kodun gerçek sağ tarafıyla süreklilik | korunumun bağımsız kontrolü |

B/C/D **farklı matematik** kullanır ve aynı üç ifadeye varır; ayrıntı `BAGIMSIZ_DOGRULAMA_O42.md`.
Sentetik kontroller (36 Mathieu çifti, 1 Wronskian çifti) hiçbir yerde fiziksel doğrulama olarak sunulmaz.

## 4. Yedi soru, her biri ayrı

### Q1 — Lineer kararsızlık hangi koşulda vardır?  ·  `MATHEMATICALLY_PROVEN`

**Cevap:** exactly when m_eff²(Φ) < 0, i.e. |Φ| < Φ_c, and then everywhere and always

every grid row has m_eff² < 0 at all times because the post-transition amplitude is A_Φ = 0.9952 Φ_c < Φ_c; the two eigenvalues are then one positive and one negative, so the growing mode exists with γ = ½(−3H + √(9H²+4|m_eff²|)). There is no parameter point in the grid where the instability is absent, and no condition other than the sign of the effective mass

### Q2 — Sonlu zamanda ne kadar büyüme garanti edilir?  ·  `ANALYTICALLY_DERIVED`

**Cevap:** between the two rigorous bounds: G_lower ≤ G ≤ G_upper, with G_lower ≥ the requirement in 29 of 38 classically valid rows

G_upper ∈ [1.44, 141.78] and G_lower ∈ [0.01, 13.94] e-folds. Guaranteed sufficient in 29 rows, unresolved in 9, and in none of them is the pump proven insufficient. The undecided rows are the ones where the bracket straddles the requirement

### Q3 — Bu ne kadar enerji aktarımına karşılık gelir?  ·  `MATHEMATICALLY_PROVEN`

**Cevap:** in the zero-seed arm, exactly zero; in the seeded arm, Δρ = ρ_δ(0)(e^{2G}−1), capped by the well depth |V_min|

the exchange term is Q = ½(dm_eff²/dt)ψ², quadratic in the seed, so no exponent can move energy without one. The ceiling is |V_min| ≤ m_ψ⁴/(4λ_ψ), and in 17 of 45 rows that ceiling exceeds ρ_Φ, which invalidates the fixed-background approximation there

### Q4 — Parametrik modülasyonun bağımsız katkısı nedir?  ·  `ANALYTICALLY_DERIVED`

**Cevap:** negative and of order q²: μ = A − q²/(4A(1+A²)); measured fraction from modulation ≤ 6.01e-02 of the exponent

the whole exponent comes from the background's negative effective mass. Parametric modulation reduces it, strictly, at every grid row — the enhancement mechanism does not exist here, and the O(q²) sign theorem upgrades O4.1's numerical observation

### Q5 — Aşırı sönümlü bölge analitik kapatılabilir mi?  ·  `UNRESOLVED`

**Cevap:** the form closes, the value does not

the analytic form closes: in the overdamped corner the exponent is the adiabatic integral (m_ψ²/3H)∫(1−Φ²/Φ_c²)dt, so the *structure* is known exactly. The *value* needs Φ(t): the window contains between 5.861 and 1853.338 Φ-periods in this corner, so the coefficient is neither constant nor averaged, and the bracket [G_min, G_max] spans a factor 103.5. Closing it therefore requires integrating the background, which is a P01 campaign and is forbidden here. Status: UNRESOLVED, not unavailable

### Q6 — Kuantum tohumu olmadan klasik sonuçların fiziksel kapsamı?  ·  `NOT_INDEPENDENTLY_VERIFIED`

**Cevap:** statements about a classical amplifier only: no particle production, no reheating temperature, no relic abundance, no observational prediction

the code carries no quantum-vacuum initial condition; every energy statement needs a seed and the only seed available is classical. Nothing in O4.2 may be read as a physical energy transfer

### Q7 — P01 v1.0 neyi test edebilir, neyi edemez?  ·  `ANALYTICALLY_DERIVED`

**Cevap:** can: reproduce the published rows and detect defects in the seeded control arm. cannot: test H1, discriminate its three criteria, or measure a transfer

the zero-seed primary arm is analytically empty, the three criteria are one statistic plus a hidden second argument, and the seeded arm's backreaction is uncontrolled in the rows where the well depth exceeds ρ_Φ. P01 v1.0 is a regression test, not an experiment

## 5. Sayısal özet (tek bakışta)

| büyüklük | değer |
|---|---|
| grid satırı | 45 (5 V₀ × 3 m_ψ × 3 λ_ψ) |
| ispatlı yeterli / ispatlı yetersiz / kararsız / klasik-geçersiz | **29 / 0 / 9 / 7** |
| G_üst (tüm satırlar) | 1.4359 … 141.7762 |
| G_alt (tüm satırlar) | 0.0139 … 13.9372 |
| gereksinim | 0.9908 … 18.2601 |
| çember genişliği (geçerli satırlar) | 10.2× … 94.7× |
| aşırı sönümlü köşede kapalı form | `G_üst → 141.776` (sabit), `G_alt → 13.937` (sabit) |
| kapalı formun çemberle uyuşması | 30/30 satır |
| parametrik düzeltme (geçerli bölgede en büyük hata) | 2.30e-03 |
| parametrik katkı (ekstrapolasyon, grid) | en büyük %6.01 — **ölçüm değil** |
| Wronskian özdeşlik artığı | 4.54e-14 |
| süreklilik en büyük göreli artığı | 1.49e-08 |
| geri tepme (pertürbasyon seviyesi) | 7.12e-10 → ihmal edilebilir |
| geri tepme (doyma seviyesi) | 17 satırda ihlal, en büyük 1.30e+08 |
| Floquet penceresi | 45 satırın 18'inde ≥ 1 periyot, 27'sinde < 1 periyot |

## 6. O4.2'nin üç keskinleşmesi

**6.1 Aşırı sönümlü köşede çember sabitlere çöker.** `m_ψ ≫ H` iken hem oran hem pencere `m_ψ` ile
ölçeklendiği için `G_üst → 141.776` ve `G_alt → 13.937` **evrensel sabitlerdir**; yeterlilik koşulu ise
kapalı biçimde `m_ψ/H ≤ 1.274e6·√λ_ψ` olur. Bu, çemberin verdiği kararla 30/30 satırda aynı sonucu verir ve
neden `m_ψ = 1e15` satırlarının bir kısmının kararsız kaldığını **açıklar** (gereksinim logaritmik büyürken
alt sınır sabittir).

**6.2 Parametrik katkının işareti bir teoremdir — ama yalnızca `q/A ≪ 1` bölgesinde.** `μ = A − q²/(4A(1+A²))`
kapalı formu türetilmiş ve monodromi ile doğrulanmıştır. Ancak gridde `q = 0.4905·a` olduğu için `q/A = 0.49·A`
ve grid `q/A ≤ 0.5` koşulunu **ihlal eder**. Bu yüzden griddeki "%6 katkı" ifadesi bir **ekstrapolasyondur**
ve JSON'da `extrapolation_warning` olarak işaretlenmiştir. Gridde güvenli olan tek ifade Sturm çemberidir.

**6.3 Floquet indirgemesi kampanyanın penceresine uymaz.** 45 satırın 27'sinde pencere bir modülasyon
periyodunun bile altındadır (en küçüğü 5.9e-06 periyot). Orada Floquet üssü sonsuz periyodik denklemin
özelliğidir; kampanyanın göreceği büyüme yerel integraldir. O4.1'in "≲ 1 periyot" uyarısı burada sayıya
dönüşmüştür.

## 7. Kanıtlanmayanlar (adlarıyla)

| başlık | etiket | neden |
|---|---|---|
| aşırı sönümlü köşenin kapatılması | `UNRESOLVED` | biçim kapanır, değer `Φ(t)` gerektirir; o da P01'dir |
| kuantum tohumlu büyüme | `UNRESOLVED` | kodda kuantum vakum başlangıç koşulu yok |
| fiziksel enerji aktarımı | `NOT_INDEPENDENTLY_VERIFIED` | klasik iki akışkan takası; parçacık üretimi değil |
| gridde parametrik katkının işareti | `DERIVED_WITH_APPROXIMATIONS` | `q/A ≫ 1`; yalnızca Sturm çemberi geçerli |
| Floquet üssünün kampanya büyümesine eşitliği | `DERIVED_WITH_APPROXIMATIONS` | 27 satırda < 1 periyot |
| geri tepmenin ihmal edilebilirliği (doyma) | `ANALYTICALLY_DERIVED` | 17 satırda ihlal; o satırlarda arka plan tutarsız |

`O42_LABELS.json` bu tabloyu makine okunur biçimde tutar ve genel etiketin en zayıf alt sonucu gizlemesini
engeller.

## 8. Belge haritası

| belge | içerik |
|---|---|
| `RAPOR_O42_BUYUME_TRANSFER.md` | bu rapor: kapsam, yedi cevap, özet, kanıtlanmayanlar |
| `DOGRUSAL_BUYUME_O42.md` | pertürbasyon denklemi, çözüm aileleri, yerel vs Floquet, iki sınır, kapalı form |
| `ENERJI_AKTARIMI_O42.md` | sektör yoğunlukları, `Q` türetimi, korunum, büyüme→enerji, geri tepme |
| `PARAMETRIK_TEMEL_O42.md` | Mathieu `q=0` limiti, `O(q²)` kapalı formu, işaret teoremi, Sturm çemberi |
| `ASIRI_SONUMLU_O42.md` | adiabatik köşe: kapanan biçim, kapanmayan değer |
| `W_Q_UZLASTIRMA_O42.md` | `q`/`Q`, `w`'nun ikinci argümanı, üç iddianın ayrı kararı, konvansiyon farkı |
| `GECERLILIK_O42.md` | sonuç × yedi sınır alanı, yanlışlanabilirlik tablosu |
| `BAGIMSIZ_DOGRULAMA_O42.md` | Hamiltonian / Wronskian / süreklilik rotaları, sentetik uyarı |
| `TEST_VE_MANIFEST_O42.md` | 40 test, 24 dosyalık manifest, değişmezlerin mührü |

JSON artefaktları: `O42_EQUATIONS`, `O42_LINEAR_GROWTH`, `O42_ENERGY_TRANSFER`, `O42_PARAMETRIC_SPLIT`,
`O42_OVERDAMPED`, `O42_WQ_RECONCILIATION`, `O42_VALIDITY`, `O42_INDEPENDENT_VERIFICATION`, `O42_LABELS`,
`O42_FINAL_ANSWERS`, `O42_IMMUTABILITY`, `O42_INVARIANCE`, `O42_EVIDENCE_LEDGER`, `SHA256_MANIFEST_O42`.

## 9. Kapanış

O4.2 **teorik denetimdir ve öyledir**. Tamamlanması, P01 ön-kaydının bilimsel olarak geçerli olduğu anlamına
**gelmez**: O4.2 ön-kaydın hangi kısmının test edilebilir, hangi kısmının (örneğin `y`'ye bağlı T2) P01
çıktısından doğrulanamaz olduğunu gösterdi; ikincisi bir **eksiklik** olarak kayıtlıdır, giderilmemiştir.
P01 **otomatik başlatılmaz**. Bir sonraki adım, ayrı bir görev tanımı ve ayrı bir onay gerektirir.
