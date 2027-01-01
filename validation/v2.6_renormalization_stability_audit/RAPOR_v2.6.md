# PTUM v2.6 — Yeniden Normalizasyon Kararlılığı, Korunum ve Şema Bağımlılığı Denetimi

**Durum:** `DEFINED_NOT_CERTIFIED`
**Kapsam:** denetim. Yeni fiziksel iddia yok, kapı yok, olay yoğunluğu yok, gözlemsel tahmin yok.
**Sürüm etiketi:** v2.6 · **Dal:** `arena/df1d29e2-ptum-phase-transition-universe` · **PR:** #37 (DRAFT)

---

## §0 Sınırlar

Bu belge şunları **yapmaz**:

1. Yeni bir fiziksel sonuç üretmez. Ölçtüğü her şey, v2.5'te tanımlanmış bir nesnenin (yeniden
   normalize yoğunluk, basınç, transfer kaynağı) sayısal davranışıdır.
2. Gate 5 / Gate 6 / Gate 8 durumlarını değiştirmez. Stage-5 `CLOSED` kalır, G6 relic `NOT_AVAILABLE`
   kalır, G8 `OPEN` kalır. Gerekçe §7'de.
3. Olgunluk (maturity) sayısını oynatmaz: **%87.5, HOLD, Δ = 0.0**. Gerekçe §7'de; kısaca: bu faz
   bağımsız olarak doğrulanmış bir *fiziksel* sayı üretmedi, ürettiği şey denetim sayıları.
4. Sonlu kesme ile Hadamard kanıtı arasındaki farkı kapatmaz. Bu fazda kullanılan çıkarma, mod bazlı
   adiabatik referanstır; nokta ayırma (point-splitting) değildir. §4 bunun bedelini ölçer.
5. Hartree terimlerini doğrulamaz; halka (loop) toplamlarına girmez.
6. Hiçbir iddia, sayısal kanıt olmadan `PROVEN` etiketi almaz. Etiket sözlüğü: `PROVEN`, `DERIVED`,
   `NUMERICALLY_SUPPORTED`, `UNRESOLVED`, `FAILED`.

**Bu fazın tek cümlelik özeti:** şema tanımlıdır, kendi içinde tutarlıdır, mod bazında korunum özdeşliğini
1e-14 düzeyinde sağlar — ve yeniden normalleştirilmiş yoğunluğu **fiziksel bir yoğunluk olarak
yorumlanamaz**, çünkü o yoğunluğun zaman serisinin saçılımı (std 5.5e-1) kote edilen son değerden
(5.87e-3) iki mertebe büyüktür. Bu bir başarısızlık değil, bir ölçümdür; ve v2.5'in yoğunluk iddiasının
yorumunu aşağı çeker (§9).

---

## §1 Güvenli başlangıç

`ptum_v26_verify.py` çalıştırıldı, çıktı `raw/provenance_v26.json`.

| Soru | Cevap |
|---|---|
| Çalışma ağacı temiz mi | evet, `df57be3` sonrası geçmişle uyumlu |
| v2.1–v2.5 manifestleri bayt bayt doğrulandı mı | evet, 5/5 |
| v2.5'in 12 dosyası git tarafından izleniyor mu | 12/12 |
| v2.5 belgelerindeki pencere tarifi kodla aynı mı | `recipe_ok = true`, `recipe_gap = true` |
| Provenance sha256 | `e4a05e3bd229aa50a2bee412654d68760f1fb825a0aecaf0b0abb87e45da33ab` |
| CI | `52015763856`, `cdbbc96`, success; test 609 passed / 1 skipped |

`recipe_gap = true` şu demek: v2.5 dokümanları pencere tarifini `mode_data` içinde anlatıyor, kod ise
`w`'yi dışarıdan uyguluyor. Bu bir tutarsızlık değil, bir *konum* farkı; fark kayda geçti ve v2.6'da
kapatılmadı (§7, açık işler).

---

## §2 Matematiksel tarif ve sınırlar

`ptum_v26_recipe.py` → `MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json`.
Etiket dağılımı: **PROVEN 2 · DERIVED 4 · NUMERICALLY_SUPPORTED 1 · UNRESOLVED 1 · FAILED 0**.

| İddia | Etiket | Ölçüm |
|---|---|---|
| **A** Mertebe-0 terimi her k'de çıkarılır | DERIVED | `ρ_a0 = ω/(2a³)` mod başına |
| **B** Yüksek mertebeler yalnızca pencerede | DERIVED | asimptotik seri; optimal kesme mertebesi ~1/ε₁ |
| **C** Pencere fonksiyonu C^∞ ve sürekli | DERIVED | `w = ½(1−tanh(ln x/width))` |
| **D** Limitler: düşük k → yalnız A, yüksek k → tam referans | NUMERICALLY_SUPPORTED | `w_low = 0.3451`, `w_high = 0.99999999967`, geçiş `k ∈ [0.8496, 0.9495]`, `max|∂ln w/∂ln k| = 0.6286`, geçerli k `[0.9495, 96]` |
| **E** Eşik duyarlılığı bir özdeşliktir | **PROVEN** | sayısal türev `−1.1676395e−5`, analitik `−1.1676388e−5`, fark **6.9e−12** (t=16, ε_c=0.2); `ρ_ren = 5.866261e−3`; birim ln ε_c başına göreli değişim `−3.98e−4` |
| **F** Ne çift ne eksik çıkarma | **PROVEN** | açık pencere ≡ tam çıkarma: fark **tam 0.0**; kapalı pencere ≡ yalnız mertebe-0: fark **tam 0.0** |
| **G** Karşıterimler ve şema bağımlılığı | DERIVED | ıraksak kısımlar `m⁴, m²R, R², R_{μν}R^{μν}, □R` katsayılarını sabitler; üç sonlu sabit + bir ölçek kalır |
| **H** Çözülmemiş olan | UNRESOLVED | (i) hangi sonlu karşıterim tabanının fiziksel olduğu, (ii) pencerenin non-local katkısının gözlenebilir olup olmadığı, (iii) `Q = ½ṁ²⟨χ²⟩_ren`'in gerçekten fiziksel transfer olup olmadığı |

**E iddiasının önemi:** eşik duyarlılığı bir *serbestlik* değil, bir *özdeşlik*tir. ε_c'ye göre türev
kapalı formda yazılabilir ve sayısal türevle 6.9e−12 düzeyinde örtüşür — yani `ε_c`'yi oynatmak
modeli değil, aynı sayının farklı bir temsilini üretir. Bu, §3'teki `eps_c` saçılımının neden
"fiziksel belirsizlik" değil "sayısal temsil farkı" olduğunu açıklar.

**F iddiasının önemi:** pencere mekanizması ne çift çıkarır ne eksik çıkarır. İki limitte de fark tam
sıfırdır (kayan nokta düzeyinde bile değil — cebirsel olarak tam). Bu, şemanın *tanımlı* olduğunun kanıtı.

---

## §3 Kararlılık matrisi

`ptum_v26_stability.py` → `STABILITY_MATRIX_v2.6.json` + `raw/stability_matrix_v26.npz`.
**35 yapılandırma**, 9 eksen, 9 dönem (t = 0, 2, …, 16).

Eksenler: `eps_c`, `width`, `order`, `r_c` (ikinci pencere ölçütü), `k_min`, `k_max`, `n_modes`,
`rtol`, `n_points`, ve `window` (eps1 ↔ convergence).

### Ölçüm: iki normalizasyon, iki farklı soru

`relative_span` yerel değere böler ve **ölçümden önce ilan edilen ölçüttür**. `span_over_terminal`
`|ρ(t_end)|`'e böler ve yalnızca tanısal olarak raporlanır; ilan edilen ölçütün yerine geçmez.

| Eksen | rel. saçılım (max) | rel. @ t=8 | /terminal (max) |
|---|---|---|---|
| `eps_c` | 186.5 | 11.07 | 31.37 |
| `width` | 0.368 | 1.42 | 1.421 |
| `order` | 4580. | 1566. | 1566. |
| `r_c` | 19.01 | 3.66 | 14.65 |
| `k_min` | 3.543 | 7.15 | 7.155 |
| `k_max` | 41.41 | 32.37 | 32.37 |
| `n_modes` | 0.953 | 4.73 | 9.020 |
| `rtol` | 5.569 | 0.87 | 0.943 |
| `n_points` | 0.0801 | 0.216 | 1.264 |
| `window` | 6.527 | 4.31 | 9.519 |

**Okunuşu — ve bu fazın en önemli sayısal bulgusu.** Pencere sonunda (t=16) saçılımlar ~1e-3
mertebesindedir: şema son dönemde kararlıdır. Pencerenin **ortasında** (t=8) aynı saçılımlar 10²–10³
mertebesine fırlar. Bunun nedeni basitçe sıfır geçişi değildir; `span_over_terminal` da ortada
1566'ya kadar çıkar, yani saçılım kote edilen son değerin 1500 katıdır.

### Zaman saçılımı: yoğunluk bir eğri değil

33 dönemde baseline yapılandırma (`raw/time_scatter_v26.json`):

| Ölçüm | Değer |
|---|---|
| `ρ_ren` ortalama | −9.81e−2 |
| `ρ_ren` standart sapma | **5.50e−1** |
| `ρ_ren` min / max | **−3.21** / +6.28e−3 |
| `\|ortalama\|/std` | **0.18** |
| `ρ_ren(t ≥ 10)` std | 2.60e−2 |
| `ρ_ren(t = 16)` (kote edilen değer) | **+5.87e−3** |
| `ρ_unsub` (çıkarılmamış toplam) | 5.4e4 → 8.7e3 |
| koşullanma sayısı `cond_ρ` | 1.1e10 (t=0) → 3.0e6 (t=16) |
| `χ²_ren` `\|ortalama\|/std` | 0.93 |

Yani: çıkarma, ıraksak toplamı **göreli ~3e−4** düzeyine kadar iptal ediyor; geriye kalan artık
`±3` mertebesinde bir zaman serisi ve bu seri `|ortalama|/std = 0.18` ile **sıfır ortalamalı
saçılımdan ayırt edilemez**. Kote edilen son değer (5.87e−3), yöntemin kendi gürültü tabanının
(0.03–3) çok altındadır.

Bu, §6'nın 1–7 numaralı ölçütlerinin neden "sağlanmadı" dediğini de açıklar: ölçütler yerel değere
göre tanımlanmıştı, yerel değer ise sıfır geçişleri ve gürültü tarafından belirleniyor. Ölçütleri
ölçümden sonra değiştirmek yasak olduğu için **değiştirilmedi**; her ikisi de raporlanıyor.

---

## §4 Korunum: dört ayrı şeyin ayrılması

`CONSERVATION_AUDIT_v2.6.json`. Korunum özdeşliği:

```
ρ̇ + 3H(ρ+p) = ½ ṁ² ⟨χ²⟩
```

Bu tek denklem dört farklı soruyu karıştırmaya müsaittir. v2.6 dördünü ayırır.

### (1) Bianchi/korrelek özdeşliği — mod bazında, analitik türevle

`x = a^{3/2}χ` değişkeninde mod denklemi `x'' = (1.5Ḣ + 2.25H² − ω²)x` biçimindedir (sürtünme terimi
yeniden ölçeklemeyle yutulmuştur). `ρ̇, ṗ, χ̇²` bu denklemden **kapalı formda** türetildi; hiçbir çıktı
ızgarası işin içine girmiyor.

| Yapılandırma | `max\|sapma\|/(ω²/2a³)` |
|---|---|
| tüm 7 yapılandırma | **8.9e−14** |

Yani alan, kendi özdeşliğini makine duyarlılığında sağlıyor. **Bu bir kanıttır, sayısal bir tesadüf
değil**: sapma, integratörün kendi hatası mertebesindedir.

### (2) Sayısal korunum artığı — ve neden yanıltıcı

`ρ_ren` üzerinde `np.gradient` ile alınan türev, `½ṁ²⟨χ²⟩_ren` ile karşılaştırıldığında
`relative_residual ≈ 0.99` verir (mertebe-0: 0.40, mertebe-2: 1.00). Bu sayı **eksenlerden
bağımsızdır** (`k_max`, `eps_c`, `width` oynatıldığında değişmez) — çünkü gerçek bir ihlal değil,
**zaman örneklemesinin aliasing artefaktıdır**: çıktı adımı `Δt` iken `2ωΔt > 1` olan her modun
`2ω` salınımı örtüşür. v2.5'in raporladığı 0.988 artığı tam olarak budur.

### (3) Şema terimi — gerçek ihlal, ve ıraksıyor

Cebirsel ayrıştırma (`ρ_ren = ∫k²[ρ_s − ρ_a0 − w Δρ]`):

```
[analitik türevle]  residual = −S_ref − S_window + (ağırlıklı durum sapması)
S_ref    = ∫k² { [ρ_a0'nün sapması] + w [Δ'nın sapması] }
S_window = ∫k² ẇ Δρ
```

`S_ref` ve `S_window` **durumu içermez** — yalnızca referanstan ibarettir. Ölçüm (7 yapılandırma,
`relative_predicted = |S_ref + S_window| / |lhs|`):

| Yapılandırma | FD artığı | **gerçek artık** | durum özdeşliği |
|---|---|---|---|
| baseline (ε₁, mertebe 4) | 0.988 | **1106** | 8.9e−14 |
| convergence penceresi | 0.938 | 5027 | 8.9e−14 |
| ε_c = 0.1 | 0.985 | 1367 | 8.9e−14 |
| ε_c = 0.4 | 0.986 | 1093 | 8.9e−14 |
| yalnız mertebe-0 | 0.404 | 27952 | 8.9e−14 |
| mertebe-2 | 1.000 | **7.8** | 8.9e−14 |
| width = 0.2 | 0.989 | 1075 | 8.9e−14 |

**Kesme ölçeklemesi** (`S_ref`, baseline):

| `k_max` | 24 | 48 | 96 | 192 |
|---|---|---|---|---|
| `S_ref,max` | 1.04 | 30.0 | 561 | 9303 |

Fit edilen üsler: **4.84, 4.22, 4.05** → `S_ref`, `k_max⁴` gibi ıraksıyor.

**Okunuşu:** yeniden normalleştirilmiş gerilim tensörünün ıraksaması, referansın kendi sapmasına eşit
ve bu sapma **kuartik ıraksaktır**, yani kozmolojik sabit karşıteriminin ıraksamasıdır. Şema bu
karşıterimi yerel bir terim olarak geri eklemediği için ihlal "sonlu bir şema etkisi" değil,
**yapısal**dır. Düzeltmenin yolu da buradan çıkar: nokta ayırma (point-splitting) ile, karşıterimleri
inşa gereği yerel olan bir çıkarma kullanmak.

Mertebe bağımlılığının monoton olmaması (0 → 2.8e4, 2 → 7.8, 4 → 1.1e3) asimptotik serinin
doğasıyla tutarlıdır, ama tek başına bir "en iyi mertebe" iddiası kurmaya yetmez; bu ölçüm
`UNRESOLVED` olarak kaydedildi.

### (4) Fiziksel transfer kaynağı

`Q = ½ṁ²⟨χ²⟩_ren`. Bu ayrıştırma, `Q`'nun fiziksel transfer olup olmadığı hakkında **hiçbir şey
söylemez**. `Q`'nun büyüklüğü `χ²_ren`'e bağlıdır; `χ²_ren`'in kendi `|ortalama|/std = 0.93`
değeriyle o da güvenilir değildir.

---

## §5 Bağımsız doğrulama

`INDEPENDENT_VERIFICATION_v2.6.json`.

### (a) Mod fonksiyonlarına ikinci yol — `INDEPENDENT_IMPL (partial)`

| Farklı olan | Ortak olan |
|---|---|
| değişken: `χ` (3H sürtünmeli denklem) ↔ üretimde `x` (yeniden ölçeklenmiş) | arka plan kaydı |
| integratör: LSODA ↔ DOP853 | `ω` tanımı |
| mertebe-0 referansı analitik yazılmış ↔ jet özyinelemesi | toplam ağırlıkları |
| başlangıç verisi üretimden dönüştürülmüş (bilinçli: integratörü ölçmek için) | |

Ölçüm (61 mod): genlik hatası `max = 9.7e−4`; yoğunluk farkı `max = 26.6` (t=2'de), t=16'da 0.12.

**Neden yoğunluk örtüşmüyor — ve bu neden fizik değil aritmetik:** yoğunluk iki büyük toplamın farkıdır,
dolayısıyla genlikteki `ε` hatası yoğunlukta `cond × ε` olarak görünür. `cond ≈ 3e6` iken %1'lik bir
yoğunluk için gereken genlik doğruluğu **2.4e−7**; ikinci yolun başardığı **9.7e−4**. Kısaca: ikinci
yol, yoğunluk hakkında söyleyebilecek bir şey üretemez — mod çözümü hakkında ise 1e−3 düzeyinde
söyler.

### (b) Statik arka plan: kesin limit — `INDEPENDENT_ANALYTIC`

Statik arka planda kesin mod `e^{−iωt}`'dir, `ω` sabittir, mertebe-0 referansı **kesindir**; bu yüzden
`ρ_ren ≡ 0` olmalıdır.

| t | `ρ` (mertebe-0) | `ρ` (mertebe-4, pencereli) |
|---|---|---|
| 0 / 8 / 16 | −1.5e−12 / −1.1e−4 / −2.1e−4 | aynı |

`max|sapma| = 2.1194e−4`, `ρ_unsub ≈ 5.38e4` → **göreli 3.9e−9**.

Bu **yuvarlama hatası değildir**; integratörün genlik sürüklenmesinin (6e−9 göreli) 1e4 mertebesindeki
bir toplamın iptaliyle çarpımıdır. Yani hatanın kendisi ~4e−9, kanal ise ~1e4. Limit, hattın
duyarlılığı düzeyinde sağlanıyor.

### (c) Aynı çıkarmanın iki ifadesi — `INDEPENDENT_FORMULA`

Aynı durum, `ρ_ren` iki farklı cebirsel yolla: göreli fark **4.4e−6** (t=16). Bu, çıkarma ifadesinin
sorun olmadığını söyler; sorun referansın kendisinde (§4.3).

### (d) Bağımsız olmayan

Zincirde fiziksel yeniden normalize yoğunluğun **ikinci bir bağımsız implementasyonu yoktur**. v2.5'in
kapalı-form de Sitter modeli yalnızca *durum kurulumunu* doğrular. Sonuç: **§6 ölçüt 11 sağlanmadı.**

---

## §6 Sertifikasyon ölçütleri

On bir ölçüt, ölçümden önce yazıldı. Sonuç: **2 sağlandı, 9 sağlanmadı** → `DEFINED_NOT_CERTIFIED`.

| # | Ölçüt | Ölçülen | Durum |
|---|---|---|---|
| 1 | pencere eşiği kararlılığı (rel < %5) | 186.5 | **sağlanmadı** |
| 2 | `k_min` yakınsaması | 3.54 | **sağlanmadı** |
| 3 | `k_max` yakınsaması | 41.4 | **sağlanmadı** |
| 4 | momentum çözünürlüğü | 0.953 | **sağlanmadı** |
| 5 | çözücü toleransı | 5.57 | **sağlanmadı** |
| 6 | zaman örneklemesi | 0.0801 | **sağlanmadı** |
| 7 | ara dönem mertebe uyumu | 4580. | **sağlanmadı** |
| 8 | mod bazında korunum özdeşliği | 8.9e−14 | **SAĞLANDI** |
| 9 | korunum artığı ilan edilen toleransta | FD 0.99 / gerçek 1106 | **sağlanmadı** |
| 10 | sonlu belirsizlik açıkça ayrılmış | karşıterim tabanı + 3 sabit + 1 ölçek | **SAĞLANDI** |
| 11 | bağımsız doğrulama | genlik 9.7e−4, gereken 2.4e−7 | **sağlanmadı** |

Ölçüt 9'un toleransı **ölçümden önce** ilan edildi (`RESIDUAL_TOLERANCE`) ve ölçümden sonra
değiştirilmedi. Gerçek artığın 1106 olması, FD artığının 0.99 olması, ikisinin de ölçütü aşması:
hepsi aynı yönde, aleyhte raporlanıyor.

**Karar:** `DEFINED_NOT_CERTIFIED`. Şema *tanımlıdır* (bu 8 ve 10'un sağlanmasıyla kanıtlanmıştır),
*sertifikalı* değildir. Sertifikasyon için gereken asgari iş: (i) yerel karşıterim ıraksamasını açıkça
ekleyen bir çıkarma, (ii) yoğunluğun bağımsız ikinci implementasyonu, (iii) ara dönemlerde şema
saçılımının %5'in altına inmesi.

---

## §7 Kapılar ve yorum sınırları

- **Gate 5 `NOT MET`**, **Gate 6 `NOT MET`**, **Gate 8 `PARTIAL`**, **G6 relic `NOT_AVAILABLE`**,
  **G8 `OPEN`**, **Stage-5 `CLOSED`** — hepsi **değişmedi** (`INVARIANCE_v2.6.json`).
- **Olgunluk: %87.5, HOLD, Δ = 0.0** — değişmedi.
- Bu faz hiçbir kapıya girdi üretmez. §4'ün bulgusu (korunum ihlalinin yapısal olduğu) bir *engel*
  ölçümüdür; bir kapıyı kapatmaz, bir kapıyı açmaz.
- **Yorum sınırı (yeni ve önemli):** v2.5'in kote ettiği `ρ_ren(t_end) = 5.866e−3` sayısı, §3'teki
  zaman saçılımının (std 0.55, min −3.21) altında kalır. Bu sayı **fiziksel bir yoğunluk olarak
  yorumlanamaz**. Geçerli olan ifade şudur: "çıkarma, ıraksak toplamı göreli ~3e−4 düzeyinde iptal
  eder; geriye kalan artık, şemanın kendi gürültü tabanıdır."
- **Sağlamlık açığı (kayda geçti):** statik arka planda mod integratörü küçük mod sayılarıyla
  (`n_modes = 41`) sonsuz döngüye giriyor (`H = 0` olduğunda adım kontrolü). §5(b)'nin sayıları
  `n_modes = 161, n_points = 201` yolundan gelir ve o yol çalışır. Bu bir fizik sorunu değil, bir
  kod sağlamlığı sorunudur; v2.7'de kapatılmalıdır (testler bu dalı bilinçli olarak kullanmaz).
- **Açık işler (v2.7'ye):** (i) v2.5 metinlerindeki yoğunluk yorumunun düzeltilmesi, (ii) yerel
  karşıterim ıraksamasının açıkça eklenmesi, (iii) bağımsız ikinci implementasyon, (iv) `recipe_gap`
  kapanışı (pencere `mode_data` içine taşınsın mı, doküman mı düzeltilsin), (v) ara dönem saçılımının
  kaynağının integratör hatası mı yoksa fiziksel salınım mı olduğunun ayrıştırılması.

---

## §8 On teslimat

| # | Dosya | İçerik |
|---|---|---|
| 1 | `raw/provenance_v26.json` | §1 güvenli başlangıç, manifest doğrulaması, `recipe_gap` |
| 2 | `MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json` | §2, sekiz iddia ve etiketleri |
| 3 | `STABILITY_MATRIX_v2.6.json` | §3, 35 yapılandırma × 9 dönem, iki normalizasyon |
| 4 | `raw/stability_matrix_v26.npz` | §3, ham profiller |
| 5 | `CONSERVATION_AUDIT_v2.6.json` | §4, dört ayrı soru, kesme ölçeklemesi |
| 6 | `INDEPENDENT_VERIFICATION_v2.6.json` | §5, üç yol + "bağımsız olmayan" |
| 7 | `SCHEME_DEPENDENCE_TABLE_v2.6.json` | §6, on bir ölçüt ve karar |
| 8 | `raw/time_scatter_v26.json` | §3, 33 dönemde zaman saçılımı |
| 9 | `IMMUTABILITY_v2.6.json` + `INVARIANCE_v2.6.json` | v2.1–v2.5 dokunulmadı; kapılar ve olgunluk sabit |
| 10 | `SHA256_MANIFEST_v2.6.json` + `RELEASE_v2.6.json` + bu rapor | mühür ve sürüm kaydı |

---

## §9 Sonuç

1. **Şema tanımlıdır.** Bu, iki cebirsel özdeşlikle (E, F) ve iki ölçütle (8, 10) kanıtlanmıştır;
   limitlerde fark tam sıfırdır, eşik duyarlılığı 6.9e−12 düzeyinde kapalı formla örtüşür.
2. **Şema sertifikalı değildir.** On bir ölçütün dokuzu sağlanmadı. Sağlanmayanların hiçbiri
   "ölçemedik" değildir; hepsi ölçüldü ve aleyhte çıktı.
3. **Korunum ihlali sayısal değil yapısaldır.** Mod bazında özdeşlik 8.9e−14; buna karşılık
   yeniden normalize tensörün ıraksaması referansın kendi sapmasına eşit ve `k_max⁴` gibi ıraksıyor
   (üsler 4.84, 4.22, 4.05). v2.5'in 0.988 artığı bir aliasing artefaktıydı; gerçek ihlal 1106×.
4. **Yoğunluk, bir eğri değildir.** 33 dönemde `ρ_ren` serisi `|ortalama|/std = 0.18` ile sıfır
   ortalamalı saçılımdan ayırt edilemez; kote edilen son değer gürültü tabanının altındadır. Bu,
   v2.5'in yoğunluk iddiasının **yorumunu** aşağı çeker (sayısını değil: sayı, şema sonunda 1e−3
   kararlılıkla yeniden üretilir).
5. **Kapılar ve olgunluk değişmedi.** %87.5, HOLD, Δ = 0.0. Bu faz bağımsız olarak doğrulanmış bir
   *fiziksel* sayı üretmedi; ürettiği şey, bir sonraki fazın neyi düzeltmesi gerektiğinin listesidir
   (§7, açık işler).
6. **Karar:** `DEFINED_NOT_CERTIFIED`. Bir sonraki adım yeni bir fiziksel iddia değil, §4.3'teki
   yapısal ihlalin kapatılmasıdır: karşıterim ıraksamasını açıkça ekleyen, karşıterimleri inşa gereği
   yerel olan bir çıkarma.
