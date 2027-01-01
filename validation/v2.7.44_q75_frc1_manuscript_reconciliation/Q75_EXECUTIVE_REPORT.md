# Q75 — Yönetici Raporu
## FRC-1 Fiziksel Çıpalanma, Yeniden Normalize Kuantum Sektörü Duyarlılığı ve Bütünleşik El Yazması Mutabakat Denetimi

**Kampanya:** Q75 · **Paket:** `validation/v2.7.44_q75_frc1_manuscript_reconciliation/`
**Motor:** `code/ptum_q75_engine.py` — **26/26 kontrol** (134.0 s)
**Bağımsız testler:** `tests/test_q75_independent_reconciliation.py` — **18/18**
**Durum sözlüğü:** `VERIFIED`, `CONDITIONALLY VERIFIED`, `PARTIAL`, `NOT MET`,
`NOT COMPUTABLE`, `MODEL EXTENSION REQUIRED`, `UNKNOWN`

> **Uyarı — kapsam.** Bu rapordaki bir `PASS` bir *test* sonucudur, fiziksel
> doğrulama değildir. Test sonucu ile fiziksel doğrulama ayrı raporlanır ve
> hiçbir statü geçen bir test nedeniyle yükseltilmemiştir. Hiçbir mühendislik
> olgunluk yüzdesi verilmemiştir; verilseydi bu, fiziksel kuramın tamamlanma
> ölçüsü **olmayacaktı**. Fiziksel tamamlanma için yapay yüzde verilmez.

---

## 0. Yol haritası

| bölüm | ne yapıldı | dosya |
|---|---|---|
| A1 | Q74/Q73/Q72/Q71 bütünlük ve hash defteri, Q74 iddialarının kaynağa izi | `Q75_RAW_EVIDENCE/Q75_A1_PREFLIGHT.json` |
| A2 | sonlu yeniden normalizasyon koşullarının **sayısının türetilmesi** | `Q75_FINITE_RENORMALIZATION_CONDITIONS.md` |
| A3 | FRC-1 için yedi aday çıpa | `Q75_FRC1_PHYSICAL_ANCHORING.md` |
| A4 | `c_ψ` tek parametreli aile, duyarlılık | `Q75_DELTA_MASS_SENSITIVITY.md` |
| A5 | enerji alışverişi işareti ve eşik | `Q75_ENERGY_TRANSFER_SIGN_ANALYSIS.md` |
| A6 | Q74'ün `64.84` ve `8.04` tanılarının bağımsız yeniden üretimi | `Q75_BACKREACTION_LEVELS.md` |
| A7 | UV/IR ayrımının bağımsız stres testi (iki iddia ayrı) | `Q75_UV_IR_INDEPENDENT_AUDIT.md` |
| B1 | PDF/kaynak kökeni, 43 vs 53 sayfa | `Q75_PDF_SOURCE_PROVENANCE_AUDIT.md` |
| B2 | Q67–Q74 kanıt defteri (23 bulgu, 6 etiket) | `Q75_Q67_Q74_EVIDENCE_LEDGER.md` |
| B3 | 12 el yazması iddiası `main.tex`'e karşı | `Q75_MANUSCRIPT_RECONCILIATION_MATRIX.md` |
| B4 | el yazması/PDF senkronizasyon matrisi | `Q75_MANUSCRIPT_RECONCILIATION_MATRIX.md` |
| B5 | öneri yaması (yalnız öneri; `main.tex` dokunulmadı) | `Q75_PROPOSED_MAIN_TEX_PATCH.md` |

---

## 0.1 Provenans olayı — açıkça raporlanır

Q75 kampanyasının başında, Q73 ve Q74 paketlerinin **izlenmeyen `.json`
kanıt dosyaları** bir çalışma alanı anlık görüntüsü kırpılmasıyla
**kaybolmuştu**. Bu, bilimin değil provenansın olayıdır ve açıkça raporlanır:

| ne | sonuç |
|---|---|
| Q73 motoru yeniden koşuldu | **29/29**, 615.7 s; 12 kanıt dosyası yeniden üretildi; Q73 testleri **50 passed** |
| Q74 motoru yeniden koşuldu | **30/31**, 135.1 s; 10 kanıt dosyası yeniden üretildi; Q74 testleri **23 passed, 1 failed** |
| Q73/Q74 kayıt defterleri | 4 + 5 dosya kanıtlardan **yeniden inşa** edildi, hepsi `"reconstructed": true` taşır |
| özgün `SHA256SUMS` | bu pakete kopyalandı: `Q75_SNAPSHOT_Q73_SHA256SUMS.txt`, `Q75_SNAPSHOT_Q74_SHA256SUMS.txt` |
| manifestler | yeniden üretilen dosyalardan yenilendi: Q73 **31/31**, Q74 **27/27**, Q72 **24/24**, Q71 **16/16** |

**Yeniden inşa edilen kayıtlar orijinal provenans olarak ASLA sunulmaz.**
Byte-özdeşlik iddiası geri getirilemez.

**Q74'ün tek başarısız kontrolü `Q74_T0e`** bilinçli olarak `false` döner:
12 Q73 kanıt dosyası artık yok edilen orijinallerle byte-özdeş **değildir** ve
`true` raporlamak bir provenans hatası olurdu. Tek başarısız Q74 testi
`test_engine_checks_all_pass`'tir; `31/31` iddia eder ve bu onarımdan sonra
tutamaz. **İkisi de bilimsel başarısızlık değildir.** Q74'ün bilimsel
hükümlerinin hiçbiri değişmedi.

Q74 motorunda yapılan iki değişiklik kayıtlıdır: `T0e` (provenans) ve `T0f`
(yok edilen Q42 drift dosyası yerine **canlı yeniden denetim**). Q42 paketi bu
denetimde kirletilip `git checkout` ile geri alındı; denetim sonucu **12 dosya,
24 yaprak fark, 0 tanesi provenans dışı**.

---

## 1. A — FRC-1 ve kuantum sektörünün fiziksel kapanışı

### 1.1 A2: kaç bağımsız koşul? — "dört yeterli" kabul EDİLMEDİ

Türetim `Q75_FINITE_RENORMALIZATION_CONDITIONS.md` §2–§4'te tamdır. Sonuç:

> **Bağımsız sonlu yeniden normalizasyon koşulu sayısı 6'dır (genel metrik),
> homojen arka planda 3'tür. Dört DEĞİLDİR.**

Bağımsız yerel operatör bazı (türetildi, varsayılmadı):

```
{ 1,  R,  R²,  R_μνR^μν,  ψ²,  Rψ² }     →  6 operatör
```

İki indirgeme kullanılır ve **ikisi de türetilmiştir**: FRW'de `Weyl² = 0`
olduğundan `Riem² = Weyl² + 2R_μν² − R²/3` bağımsız değildir (Q74 T2c, Q75'te
yeniden doğrulandı); Gauss–Bonnet kombinasyonu 4 boyutta tam türevdir.

Her operatör **bir** sonlu katsayı taşır → 6 koşul. **Q74'ün dördü altının bir
gruplamasıdır** (FRC-2 = `δΛ` + `δ(1/G)`, FRC-4 = `δR²` + `δR_μν²`); gruplama
meşrudur, fakat koşul sayısı olarak alıntılanamaz.

Homojen arka planda iki metrik karşıt-terimi tek bir kombinasyonda birleşir,
`δΛ − 3H²δ(1/G)/G`, dolayısıyla **homojen denklemleri kapatmak için gereken
koşul sayısı üçtür**: `δm_ψ²`, o tek kombinasyon, `δξ_ψ`. **"Dört" de "altı" da
homojen sektörün cevabı değildir: üçtür.**

**Simetri / kovaryans / alan yeniden tanımı / on-shell eşdeğerlik sayıyı
azaltmaz** — dördü de ayrı ayrı incelendi ve dördü de **hayır**:
ψ sektöründe ayar simetrisi yoktur; kovaryans yalnızca biçimi sabitler; kuadratik
ψ eylemi yalnızca doğrusal `ψ → Zψ` yeniden tanımına izin verir ve bu `⟨ψ²⟩`'nin
sonlu kısmını yutamaz; on-shell eşdeğerlik karşıt-terimi bir Lagrangian
parametresine bağlar, değerini belirlemez.

**`ξ_ψ` ağaç eyleminde yokken neden gerekli:** minimal eşleşme yeniden
normalizasyon altında korunmaz. `⟨T_μν⟩`'nin tek-ilmek ıraksaması
`(ξ_ψ − 1/6)Rψ²/(8π²ε)` içerir; `ξ_ψ = 0` seçmek bunu sıfırlamaz, katsayıyı
`−(1/6)/(8π²ε)` yapar — **karşıt-terim yine de üretilir**. Başlangıç koşulu
`ξ_ψ(μ)` ağaç eyleminden **çıkarılamaz**; yalnızca bir UV tamamlanması veya bir
ölçüm sabitleyebilir.

### 1.2 A3: FRC-1 için fiziksel çıpa var mı? — **YOK**

Yedi aday ayrı ayrı değerlendirildi (`Q75_FRC1_PHYSICAL_ANCHORING.md` §2):

| aday | hüküm |
|---|---|
| ağaç eyleminden türetme | **NO** |
| simetri / Ward özdeşliği | **NO** |
| fiziksel kütle / kutup koşulu | **UNKNOWN** (tahyonik rejimde parçacık yok, ölçüm yok) |
| UV tamamlanması | **NO** (mevcut değil — eksik olan bileşenin kendisi) |
| bağımsız ölçüm / gözlemsel kalibrasyon | **NO** (dejenere) |
| öngörülen gözlemde RG değişmezliği | **NO** (koşmayı sabitler, başlangıç koşulunu değil) |
| gerçekten serbest model parametresi | **YES** |

**1 YES / 5 NO / 1 UNKNOWN.** Kurala uyuldu: **hiçbir sayısal değer seçilmedi**;
parametre **serbest bırakıldı** ve **tek parametreli aile** olarak raporlandı.

### 1.3 A4: duyarlılık — bir parametreli aile

```
c_ψ ≡ (8π²/m_ψ²) × (δm_ψ²'nin sonlu kısmı)
m_eff²_ren = m_ψ²(αΦ²/E_th² − 1 + c_ψ)
⟨ψ²⟩_ren   = ⟨ψ²⟩_ren(c_ψ=0) − c_ψ m_ψ²/(8π²)
```

Doğal ölçek `m_ψ²/(8π²) = 1.2666×10²⁵ GeV²`.

| aralık | değer |
|---|---|
| matematiksel tarama aralığı | `c_ψ ∈ (−∞, +∞)` |
| fiziksel olarak gerekçelendirilmiş aralık | **UNKNOWN** |

**Bulunan tek gerçek kısıt (türetildi):** `m_eff²_ren < 0` (şelale) için
`c_ψ < 1` gerekir. `c_ψ ≥ 1` tahyonik bandı ve **dolayısıyla tüm şelale/aktivasyon
mekanizmasını ortadan kaldırır**. Bu bir **öz-tutarlılık sınırıdır, belirleme
değildir**: `c_ψ < 1` yarı-doğrusunu tamamen serbest bırakır ve hiçbir değer
seçmek için kullanılmamıştır.

`⟨T_μν⟩_ren` üzerindeki etkisi `(Λ, 1/G, m_ψ²)` ile dejeneredir → ayrıştırılamaz.
PTUM'un bu sektörde hesaplayabildiği hiçbir gözlem `c_ψ`'yi kalibre etmez —
A3'teki 5 numaralı çıpanın NO olmasının yapısal nedeni tam olarak budur.

### 1.4 A5: enerji alışverişi işareti

Dört kavram ayrı tutuldu: (1) toplam korunum, (2) sektörler arası alışveriş,
(3) enerji yoğunluğu ayrıştırması, (4) yeniden normalizasyon koşuluna bağımlılık.

Eylemden yeniden türetildi (sympy, artık **0**):

```
dρ_ψ/dt + 3H(ρ_ψ+p_ψ) = ½ (dm_eff²/dt) ⟨ψ²⟩
Q_Φ = −½ (dm_eff²/dt) ⟨ψ²⟩ ,     Q_ψ + Q_Φ = 0
```

`ψ² ≥ 0` ve tüm eşleşmeler pozitif olduğundan

```
sign(Q_Φ) = sign( Φ · dΦ/dt ) .
```

**İşaret değişim eşiği:** `Φ dΦ/dt = 0` (yani `Φ = 0` veya `dΦ/dt = 0`). Bu bir
**arka plan** koşuludur; `c_ψ`'de eşik **yoktur** (istisna: `⟨ψ²⟩_ren`'in
negatife sürüklenmesi, yani `c_ψ = 8π²⟨ψ²⟩_ren(0)/m_ψ²`). Gerçek arka planda
`0 ≤ τ ≤ 40` aralığında **5 sıfır geçişi** bulundu.

**Toplam korunumdan işaret çıkarılamaz** — toplam korunum yalnızca
`Q_ψ + Q_Φ = 0` der. Böyle bir çıkarım yapılmadı. Ayrıca `dm_eff²/dt = 0` olan her
anda alışveriş **FRC-1'in her değeri için tam olarak sıfırdır**.

### 1.5 A6: Q74'ün `64.84` ve `8.04` tanıları — bağımsız yeniden üretim

| nicelik | Q74 | Q75 (bağımsız) | bağıl fark |
|---|---|---|---|
| `λ_ψ⟨ψ²⟩_bare/|m_eff²|` | 64.8417 | **64.8396** | **3.2×10⁻⁵** |
| `√⟨ψ²⟩_bare/ψ_min` | 8.0449 | **8.0448** | **1.6×10⁻⁵** |
| `⟨ψ²⟩_bare` | 6.4721×10²⁸ | 6.4719×10²⁸ | 3.2×10⁻⁵ |

**Tanımlar, birimler, kesme, ızgara, entegrasyon aralığı kayıtlıdır** (τ=40,
`k_c ≤ 10³` `m_ψ` biriminde, 61-nokta log ızgara, `ln k_c` içinde trapez,
`m_eff² = −9.9813×10²⁵ GeV²`, `ψ_min = 3.1623×10¹³ GeV`).

**Bu süreçte Q75'in kendi kodunda gerçek bir hata bulundu ve düzeltildi** (açıkça
raporlanır): `dψ/dN = u′` yerine doğrusu `u′ − u` olmalıydı (çünkü `ψ = χ/a`).
Yanlış ifade IR/tahyonik tepeyi ~2 kat şişirip `127.26` ve `11.27` veriyordu.
**Hata Q75'in kodundaydı, Q74'te değil.** Düzeltmeden sonra Q74 birebir yeniden
üretilir.

**Bu iki sayının gösterdiği / göstermediği:**

* **gösterir:** `λ_ψ`'de tedirginlik açılımı `τ=40, k_c ≤ 10³`'te **kontrol
  edilemez** (`64.8 ≫ 1`); kuantum yayılımı klasik şelale genliğini **8 kat**
  aşar.
* **göstermez:** geri tepkimenin nicel çözümü; **yeni bir arka planın varlığı**;
  yeni bir arka planın kararlılığı; herhangi bir fiziksel öngörü (varyans UV
  ıraksaktır ve yeniden normalize değeri serbest `c_ψ`'ye bağlıdır).
* Kesme bağımlıdırlar (`k_c,max = 10, 100, 500, 1000` → 64.30, 64.30, 64.38,
  64.84). Yayılım ıraksamayı ölçer, fiziksel bir etkiyi değil.

**Seviyeler ayrı tutuldu ve hiçbiri yükseltilmedi:**

| seviye | statü |
|---|---|
| 1 — sabit arka planda modlar | **VERIFIED** (metodoloji) |
| 2 — tedirginlik geri tepkimesi | **NOT MET** |
| 3 — öz-tutarlı semiklasik | **MODEL EXTENSION REQUIRED** |

### 1.6 A7: UV/IR ayrımının bağımsız stres testi

**İki iddia AYRI doğrulandı** (biri diğerini gerektirmez):

**(i) UV asimptotu tam mode çözümüyle eşleşiyor → VERIFIED.** Q75, Q74'ün elle
koyduğu analitik karşıt-terimi **kullanmadan**, tam integrandın Neville/Richardson
ekstrapolasyonuyla `k²` katsayısını geri kazandı:

| τ | Richardson `n=5`, `A/C₂` | Q74 `I_exact/I_uv` (`k_c=10³`) |
|---|---|---|
| 0 | 0.9999999999999993 | 1.0000000000000677 |
| 20 | 0.9999989587318214 | 0.9999992727527585 |
| 40 | 0.9999989270797066 | 0.9999989429213174 |

İki bağımsız yol `10⁻⁶`–makine hassasiyetinde anlaşır. Bu, Q74'ün frekans
cebirinin tam çözüm üzerinde gerçek bir çapraz kontrolüdür.

**(ii) Çıkarma sonrası kalan yakınsıyor → CONDITIONALLY VERIFIED.** Kalanın
*bağıl* zarfı beş pencerede:

| τ | `[30,100]` | `[100,300]` | `[300,600]` | `[600,1000]` | sönüm |
|---|---|---|---|---|---|
| 0 | 1.31×10⁻⁷ | 1.34×10⁻⁹ | 2.87×10⁻¹² | 1.81×10⁻¹³ | 7.2×10⁵ |
| 20 | 1.91×10⁻⁵ | 2.76×10⁻⁷ | 5.20×10⁻⁸ | 8.30×10⁻⁸ | 2.3×10² |
| 40 | 9.47×10⁻⁵ | 9.98×10⁻⁷ | 8.73×10⁻⁸ | 9.03×10⁻⁸ | 1.0×10³ |

**Zarf son on yılda DÜZLEŞİYOR** (τ=20: 2.76×10⁻⁷ → 5.20×10⁻⁸ → 8.30×10⁻⁸;
τ=40: 9.98×10⁻⁷ → 8.73×10⁻⁸ → 9.03×10⁻⁸). Bu yüzden hüküm `VERIFIED` değil
**`CONDITIONALLY VERIFIED`**'dır — Q74'ün kendi ölçütünden (`decay > 5`, üç
pencere) daha sıkıdır ve Q74'ün üç-pencere ölçütü bu düzleşmeyi göremezdi.

**Izgara bağımsızlığı VERIFIED:** dört ızgara yoğunluğu (61/31/121 log, 200
doğrusal), üç kesme. Kesme hatası `τ=40`'ta `7.2–7.8×10⁻⁹` (log ızgaralar),
`1.1×10⁻⁸` (doğrusal).

**Tolerans bağımsızlığı VERIFIED:** `rtol` 10⁻¹¹ vs 10⁻¹³ → en büyük bağıl
değişim **1.4×10⁻⁵**.

**Tahyonik IR bantları yeniden hesaplandı:** `k_c(P>0) = 0.65302 / 3.18350 /
4.72915` (τ=0/20/40) — Q74'ün `0.653 / 3.1835 / 4.7292` değerleriyle aynı.
**`P ≤ 0` bölgesinde adyabatik çıkarım TANIMSIZDIR; orada hiçbir iddia
yapılmamıştır ve WKB geçerliliği `P ≤ 0` modlarına atfedilmemiştir.**

---

## 2. B — Q67–Q74 el yazması mutabakatı

### 2.1 B1: 43 sayfa mı, 53 sayfa mı? — hash ile çözüldü

**Önceden bildirilen SHA256 `3b61e538bad4ecfbb320fbd56522fb3ed266c0764d82fd4d34d8e1b474cded8f`
PR #36'nın `main.pdf`'idir** — indirilip yeniden hesaplandı, **bit-bit eşleşti**.

| | depo `main.pdf` (varsayılan dal) | PR #36 `main.pdf` |
|---|---|---|
| sha256 | `dff3bfb0…5ff3` | **`3b61e538…ed8f`** |
| git blob | `839d66bf6a685125b8df5ffef347f19ca10d9473` | `912df3d00b09386de8879945ef20eb03c4c3c5e9` |
| bayt | 3 701 418 | 3 302 539 |
| sayfa | **43** | **53** |
| üretici | MiKTeX/pdfTeX + Matplotlib birleştirme | pdfTeX-1.40.28 (CI) |
| ModDate | 2026-11-12T00:37+03 | 2026-12-21T21:30:41Z |
| bulunduğu yer | varsayılan dal HEAD **ve** PR #37 | **yalnızca PR #36** |

**Sayfa sayısı hiçbir yerde kimlik kanıtı olarak kullanılmadı**; kimlik SHA256 ve
git blob SHA ile sabitlendi.

**Dal topolojisi:** `main` HEAD = `55668f07` (2026-12-17). PR #36 başı
`2ee8bcc1`, main'in 50 ileri 0 gerisi. PR #37 başı `a88fe986`. PR #37 vs PR #36:
**50 ileri / 69 geri, `diverged`**. İki PR da **OPEN**; PR #37 **draft**, PR #36
değil; ikisi de birleştirilmemiş.

**Senkronizasyon: HAYIR.** Varsayılan dal çizgisinde `main.pdf`'e **tarihte tam
olarak bir commit** dokundu ve o commit **"ilk commit"** (2026-11-12). `main.tex`
ise en son **2026-12-10**'da değişti. PDF'nin kendi `ModDate`'i
2026-11-12T00:37+03. Dolayısıyla **commit edilmiş 43 sayfalık `main.pdf`,
depodaki `main.tex`'ten DAHA ESKİ bir kaynaktan derlenmiştir.** CI, PDF'yi
kaynaktan üretir (`latexmk -pdf … main.tex`, artefakt `ptum-manuscript-pdf`) —
yani bayat dosya bir *derleme çıktısı* değil, commit edilmiş bir artefakttır.
PR #36 dalında ikisi **senkronizedir** (kaynak 2026-12-21T21:15:30Z, PDF
2026-12-21T22:32:48Z, `ModDate` arada).

**Kanoniklik: İLAN EDİLMEDİ.** İki farklı el yazması, iki ayrışık dalda, ikisi de
açık, ikisi de birleştirilmemiş. 53 sayfalık PDF varsayılan dalın artefaktı
**değildir**. Tercih yazara aittir.

**Açık kalan:** PR #36 dalındaki CI artefaktı 3 211 711 B, commit edilmiş 53
sayfalık PDF 3 302 539 B → **byte-özdeş değiller**. Artefakt baytları bu
sandbox'tan indirilemedi (blob hostu izin listesinde değil); bu sınırlama
raporlandı, aşılmaya çalışılmadı.

### 2.2 B2: Q67–Q74 kanıt defteri

**23 bulgu**, altı değerli sözlükten etiketlenmiş: 8 `MANUSCRIPT_REQUIRED`,
6 `MANUSCRIPT_CORRECTION_REQUIRED`, 6 `VALIDATION_APPENDIX_ONLY`,
1 `RESEARCH_OPEN`, 1 `REJECTED_OR_RETRACTED`, 1 `DUPLICATE_OR_ALREADY_PRESENT`.
Sekiz paketin **hepsi** bulundu (Q67–Q70 dahil), dolayısıyla B2 tüm Q67–Q74
aralığını kapsar. Ayrıntı `Q75_Q67_Q74_EVIDENCE_LEDGER.md`.

### 2.3 B3: on iki iddia — `main.tex`'e karşı

| # | iddia | hüküm |
|---|---|---|
| 1 | `H²=V/[3M_Pl²(1−X²)]` | `DUPLICATE_OR_ALREADY_PRESENT` |
| 2 | açık `ε_*` ve genlik normalizasyonu | `DUPLICATE_OR_ALREADY_PRESENT` (`A_s` var; **`ε_*` hiç tanımlı değil** → P2) |
| 3 | BBN `Λ` sınırının yönü + `Σ` tanımı | `MANUSCRIPT_CORRECTION_REQUIRED` (**`Σ` simgesi `main.tex`'te 0 kez geçiyor**) |
| 4 | `g_*` vs `g_*s` | `DUPLICATE_OR_ALREADY_PRESENT` (ikisi aynı `T_rh` için yan yana kullanılıyor) |
| 5 | reheat kanallarının EW rejimine göre ayrılması | `MANUSCRIPT_REQUIRED` |
| 6 | üç-cisim genişliği spinor/isospin sayımından | `MANUSCRIPT_CORRECTION_REQUIRED` |
| 7 | `Γ=H` bir tanımdır | `DUPLICATE_OR_ALREADY_PRESENT` (2814–2817, koşullu yazılmış) |
| 8 | `⟨ψ²⟩_ren`, `⟨T_μν⟩_ren` HESAPLANAMAZ | `MANUSCRIPT_REQUIRED` (cümle her iki yerde de eksik) |
| 9 | Wronskian çift/yüksek hassasiyet | `VALIDATION_APPENDIX_ONLY` |
| 10 | Yukawa hiyerarşisi bir ansatz | `MANUSCRIPT_CORRECTION_REQUIRED` |
| 11 | EFT norm sınırının dar marjı | `MANUSCRIPT_REQUIRED` |
| 12 | backreaction tanıları ≠ tam semiklasik çözüm | `MANUSCRIPT_CORRECTION_REQUIRED` |

**Q75 kendi ilk geçişini düzeltti:** 4 ve 7 numaralı iddialar ilk geçişte
`MANUSCRIPT_CORRECTION_REQUIRED` işaretlenmişti; metin okunduğunda `g_*`/`g_*s`
çiftinin **var olduğu** ve `Γ=H`'nin **koşullu bir tanım** olarak yazıldığı
görüldü. İkisi de `DUPLICATE_OR_ALREADY_PRESENT`'e düzeltildi. Bu kaydedilir,
çünkü ilk geçiş yanlıştı ve beklentiye göre değil **metne göre** düzeltildi.

### 2.4 B4: senkronizasyon matrisi

`Alan | Mevcut main.tex | Mevcut main.pdf | Q67-Q74 kanıtı | Önerilen işlem`
sütunlarıyla 14 satır, altı kategori — `Q75_MANUSCRIPT_RECONCILIATION_MATRIX.md`.

| kategori | adet |
|---|---|
| kaynakta var ve PDF'te yansıyor | 5 |
| kaynakta var, PDF'te yok | **belirlenemedi** (PDF kaynaktan eski; karar vermek PDF derlemeyi gerektirir, yasak) |
| her ikisinde de eksik | 3 |
| **PDF daha eski kaynaktan derlenmiş** | 1 |
| **kanoniklik kanıtlanmadı** | 1 |
| yalnızca ek / doğrulama raporuna ait | 1 |

### 2.5 B5: öneri yaması

`Q75_PROPOSED_MAIN_TEX_PATCH.md`, **12 öneri (P1–P12)**, her biri için mevcut
konum, eski metin, önerilen yeni metin, bilimsel gerekçe, kaynak Q paketi, kanıt
dosyası, epistemik statü ve PDF'e etkisi. **`main.tex` ve `main.pdf`
dokunulmadı** (`main.tex` sha256 `0d326d5e…daa`, kampanya başı ve sonu aynı;
`main.pdf` hiç oluşturulmadı/yeniden üretilmedi/üzerine yazılmadı).

**Konum uyarısı:** Q74'ün yama dosyasındaki satır numaraları (~341, ~364, ~375,
~475, ~2801) mevcut `main.tex` ile **uyuşmuyor**; Q75 bunları kullanmadı, her
konumu gerçek metinde arayarak doğruladı.

---

## 3. Özet — üç başlık

### Tamamlananlar

* **A1** Q74/Q73/Q72/Q71 bütünlüğü doğrulandı; Q74'ün yedi sayısal iddiası adlı
  kaynak JSON alanına izlendi; Q71–Q74 kampanya boyunca **0 dosya değişti**.
* **A2** koşul sayısı **türetildi**: **6** (genel metrik) / **3** (homojen);
  Q74'ün dördü altının gruplaması. Simetri/kovaryans/alan yeniden tanımı/on-shell
  eşdeğerliğin sayıyı azaltmadığı gösterildi. `ξ_ψ`'nin neden zorunlu olduğu ve
  başlangıç koşulunun ağaç eyleminden çıkmadığı gösterildi.
* **A3** FRC-1 için yedi çıpa değerlendirildi: **1 YES** (ve o da "serbest
  parametre"), 5 NO, 1 UNKNOWN. **Hiçbir değer seçilmedi.**
* **A4** `c_ψ` tek parametreli ailesi kuruldu, matematiksel tarama aralığı
  fiziksel gerekçeli aralıktan **açıkça ayrıldı** (fiziksel aralık: UNKNOWN);
  `c_ψ < 1` öz-tutarlılık sınırı türetildi.
* **A5** sektör özdeşlikleri simgesel olarak yeniden türetildi (artık 0);
  `sign(Q_Φ) = sign(Φ Φ̇)` türetildi; işaret değişim eşiği bulundu (arka planda
  5 geçiş); toplam korunumdan işaret çıkarılamayacağı gösterildi.
* **A6** Q74'ün `64.84` ve `8.04` tanıları **bağımsız olarak** yeniden üretildi
  (3.2×10⁻⁵ ve 1.6×10⁻⁵); bu süreçte Q75'in kendi kodundaki bir hata bulunup
  düzeltildi ve açıkça raporlandı; seviye 1/2/3 ayrı tutuldu.
* **A7** UV/IR ayrımının **iki iddiası ayrı** doğrulandı: UV asimptotu
  **VERIFIED** (Richardson, analitik karşıt-terim varsayılmadan), kalanın
  yakınsaması **CONDITIONALLY VERIFIED** (zarf son on yılda düzleşiyor).
  Izgara (4 yoğunluk) ve tolerans (2 değer) bağımsızlığı doğrulandı; tahyonik
  sınırlar yeniden hesaplandı.
* **B1** 43/53 sayfa uyuşmazlığı **hash ile** çözüldü: bildirilen SHA256
  PR #36'nın 53 sayfalık `main.pdf`'i; varsayılan dalın `main.pdf`'i 43 sayfa ve
  **kaynaktan eski**. **Hiçbir dal kanonik ilan edilmedi.**
* **B2** Q67–Q74 için 23 bulguluk kanıt defteri, altı değerli etiketle.
* **B3** 12 iddianın hepsi `main.tex`'e karşı kontrol edildi; Q75 kendi iki yanlış
  pozitifini düzeltti.
* **B4** 14 satırlık, altı kategorili senkronizasyon matrisi.
* **B5** 12 önerilik yama dosyası; `main.tex`/`main.pdf` dokunulmadı.
* **Altyapı** motor 26/26; bağımsız test modülü 18/18; 16+ teslimat dosyası;
  motorun kendi çıktısını içe aktarmayan simgesel ve sayısal testler.

### Kalanlar

* **FRC-1'in değeri**: `δm_ψ²`'nin sonlu kısmı **serbest** — bir UV tamamlanması,
  bir kutup koşulu (tahyonik olmayan bir parçacık) veya `Λ, G, m_ψ²` ile
  dejenere olmayan bir gözlem olmadan belirlenemez.
* `c_ψ` için **fiziksel olarak gerekçelendirilmiş aralık** bulunamadı (UNKNOWN).
* **A7 iddia (ii)** yalnızca `CONDITIONALLY VERIFIED`: zarf son on yılda düzleşiyor.
* **Tahyonik bant (`P ≤ 0`)**: adyabatik çıkarım orada tanımsız — açık sınırlama.
* **Seviye 2 geri tepkime NOT MET; seviye 3 MODEL EXTENSION REQUIRED.**
* **`⟨ψ²⟩_ren`, `⟨T_μν⟩_ren`, alışverişin büyüklüğü**: **NOT COMPUTABLE**.
* **El yazması**: 12 önerinin hiçbiri uygulanmadı (uygulama yazara aittir).
* **PDF senkronizasyonu**: varsayılan daldaki `main.pdf` hâlâ eski kaynaktan;
  yeniden derleme yapılmadı (yasak).
* **Kanoniklik**: hangi dalın kanonik olduğu **UNKNOWN** — karar yazara ait.
* **CI artefaktı** ile commit edilmiş 53 sayfalık PDF byte-özdeş değil; artefakt
  baytları bu sandbox'tan indirilemedi.
* **Provenans**: Q73/Q74 kayıtlarının 4 + 5 dosyası **yeniden inşa**; byte-özdeş
  orijinaller geri getirilemez. Q74 `T0e` bilinçli olarak `false`.
* **Sınırlar korundu**: Gate 5 **NOT MET**, Stage-5 **CLOSED**, P01 **NOT
  STARTED**; PR #36 ve PR #37 durumları değişmedi; Stage-5 / lattice /
  domain-wall işine girilmedi.

### Bilimsel karar

**1. "Dört koşul yeterli" YANLIŞTIR.** Bağımsız yerel operatör sayısı altıdır,
homojen arka planda üçtür. Q74'ün dördü bir gruplamadır. Bu, Q75'in en önemli
düzeltmesidir ve Q74'ün sonuçlarının *hükmünü* değil *sayımını* değiştirir.

**2. FRC-1'in fiziksel bir çıpası YOKTUR.** `δm_ψ²`'nin sonlu kısmı — dolayısıyla
`⟨ψ²⟩_ren` — mevcut eylemle **hesaplanamaz**. Bu bir hesaplama başarısızlığı
değil, modelin yapısal bir eksiğidir. Bu yüzden hiçbir sayı seçilmedi; parametre
serbest bırakıldı, tek parametreli aile raporlandı ve `c_ψ < 1` dışında hiçbir
kısıt bulunamadı. **Bu, "sonuç yok" değil, "sonuç şudur: bu model bu niceliği
öngöremez ve öngörüyormuş gibi yapmamalıdır" demektir.**

**3. Enerji alışverişinin işareti, korunumdan değil arka plandan gelir.**
`sign(Q_Φ) = sign(Φ Φ̇)`; eşik `Φ Φ̇ = 0`. Toplam korunumdan işaret çıkarmak
geçersiz bir çıkarımdır ve Q75 bunu yapmadı.

**4. Q74'ün sayıları bağımsız olarak doğrudur.** `64.84` ve `8.04` bağımsız bir
uygulamayla 3×10⁻⁵ ve 2×10⁻⁵ bağıl farkla yeniden üretildi; arka plan basılı
rakamlara kadar aynı. Bu bir *metodoloji* doğrulamasıdır (seviye 1), fiziksel bir
öngörü değildir. Bu iki sayı tedirginlik açılımının **kontrol edilemez**
olduğunu gösterir; bir çözüm, yeni bir arka plan veya bir kararlılık iddiası
**göstermez**.

**5. UV/IR ayrımı geçerli bir YÖNTEMDİR, bir sonuç değil.** İki iddia ayrı
doğrulandı: UV asimptotu **VERIFIED**, kalanın yakınsaması **CONDITIONALLY
VERIFIED** (zarf düzleşiyor). Yöntem `⟨ψ²⟩_ren`'i hesaplanabilir **yapmaz**.

**6. El yazmasının iki ayrı soyu vardır ve depodaki PDF kaynağından eskidir.**
Bildirilen 53 sayfalık PDF PR #36'nındır (SHA256 bit-bit); varsayılan dalın
43 sayfalık `main.pdf`'i **"ilk commit"ten beri değişmemiştir** ve `main.tex`
2026-12-10'da değişmiştir. **Hiçbir dal kanonik ilan edilmedi** ve sayfa sayısı
kanıt olarak kullanılmadı. Kanoniklik kararı yazara aittir.

**7. El yazmasına yapılacak en önemli tek düzeltme P8'dir**: `⟨ψ²⟩` ve
`⟨T_μν⟩`'nin **bare** olduğu, yeniden normalize değerlerinin bu eylemle
**hesaplanamaz** olduğu ve altı (homojen arka planda üç) serbest sonlu parçanın
hiçbir fiziksel koşulla sabitlenmediği açıkça yazılmalıdır. Aksi hâlde
okuyucu, sıra-büyüklüğü geri tepkime sayılarını öngörü sanacaktır.

---

## 4. Üretilen dosyalar

**16 zorunlu teslimat:**

| dosya | içerik |
|---|---|
| `Q75_EXECUTIVE_REPORT.md` | bu rapor (Türkçe) |
| `Q75_FRC1_PHYSICAL_ANCHORING.md` | A3 — yedi aday çıpa |
| `Q75_FINITE_RENORMALIZATION_CONDITIONS.md` | A2 — sayımın türetimi |
| `Q75_DELTA_MASS_SENSITIVITY.md` | A4 — `c_ψ` ailesi |
| `Q75_ENERGY_TRANSFER_SIGN_ANALYSIS.md` | A5 — işaret ve eşik |
| `Q75_BACKREACTION_LEVELS.md` | A6 — seviyeler ve yeniden üretim |
| `Q75_UV_IR_INDEPENDENT_AUDIT.md` | A7 — iki iddia ayrı |
| `Q75_Q67_Q74_EVIDENCE_LEDGER.md` | B2 — 23 bulgu |
| `Q75_MANUSCRIPT_RECONCILIATION_MATRIX.md` | B3 + B4 |
| `Q75_PDF_SOURCE_PROVENANCE_AUDIT.md` | B1 — 43 vs 53 sayfa |
| `Q75_PROPOSED_MAIN_TEX_PATCH.md` | B5 — P1–P12, yalnız öneri |
| `Q75_ERROR_GAP_REGISTER.md` | hata/boşluk kaydı |
| `Q75_INDEPENDENCE_MATRIX.md` | iddia → doğrulama sınıfı |
| `Q75_CHAIN_STATUS_MATRIX.json` | 46 statü satırı |
| `Q75_TEST_RESULTS.json` | motor + pytest, ayrı |
| `Q75_SHA256SUMS` | bu paketin manifesti |

**Ek:** `code/ptum_q75_analytics.py`, `code/ptum_q75_engine.py`,
`code/ptum_q75_b_audit.py`, `code/ptum_q75_regen_registers.py`,
`tests/test_q75_independent_reconciliation.py`,
`Q75_RAW_EVIDENCE/` (15 JSON), `Q75_SNAPSHOT_Q73_SHA256SUMS.txt`,
`Q75_SNAPSHOT_Q74_SHA256SUMS.txt`, `README.md`.
