# Tek-İlmek Karşıterim Defteri (Q49)

Kaynak: `Q49_COUNTERTERM_LEDGER.json`.

**Sonuç önden:** 12 diyagram sınıfı defterlendi; **10'u `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`**,
**2'si `NOT_APPLICABLE`**, **hesaplanan: 0**. Hiçbir katsayı, işaret veya büyüklük üretilmedi.

---

## 1. Seçilen konvansiyon (metinde YOK — Q49 seçti)

```
𝒪_i^R = Z_ij 𝒪_j^B
ψ_B = Z_ψ^{1/2} ψ_R ,   f_B = Z_f^{1/2} f_R ,   H_B = Z_H^{1/2} H_R
Z_ij = δ_ij + z_ij^{(1)}/ε + z_ij^{(2)}/ε² + …
```

Bu konvansiyon metinde yazılmamıştır; açıkça seçilmiş ve tüm belgelerde tutarlı kullanılmıştır.

---

## 2. Diyagram sınıfları (D01–D12)

| ID | Sınıf | Dış bacaklar | Köşeler (satır) | İç alanlar | Iraksama | Gauge faktörü | Flavour faktörü | Bazdaki karşılığı | Durum |
|---|---|---|---|---|---|---|---|---|---|
| D01 | gluon merdiveni | `Q_L, d_R` | `2227`, `2242` | gluon | `1/ε` | `C_F=4/3` (N1) | `C_d` | `𝒪_d` (CL1) | **NOT_COMPUTABLE** |
| D02 | `Q_L` öz-enerjisi | `Q_L` | `2227` | gluon | `1/ε` | `C_F` | birim | `Z_Q` | **NOT_COMPUTABLE** |
| D03 | `d_R` öz-enerjisi | `d_R` | `2227` | gluon | `1/ε` | `C_F` | birim | `Z_d` | **NOT_COMPUTABLE** |
| D04 | Higgs bacağı | `H` | `2237`, `2250` | H, W, Z, top | `1/ε` | `g, g', y_t` (sembolik) | `Y_u` (top) | `Z_H`, `Y_f` | **NOT_COMPUTABLE** |
| D05 | W/Z değişimi | `Q_L, H` | `2227`, `2237` | W, Z | `1/ε` | `Σ_I t^I t^I ε = −¾ε` (N2) | birim | `𝒪_d` (CL1) | **NOT_COMPUTABLE** |
| D06 | Yukawa döngüsü | `Q_L, H` | `2256` | `u_R` (top) | `1/ε` | renk `N_c=3` | `Y_u Y_u†` | `𝒪_u/𝒪_d` **flavour karışımı** | **NOT_COMPUTABLE** |
| D07 | operator eklemesi (2-nokta) | `Q_L, d_R` (H dışarıda) | `2149` | gluon, H | `1/ε` | `C_F` | `C_d` | EOM-vanishing (A02) | **NOT_COMPUTABLE** |
| D08 | ψ bacağı + fermiyon döngüsü | `ψ` | `2140` | fermiyon döngüsü | `1/ε` (boyut-5 kutup) | `C_F, N_c` | `tr(C_f Y_f …)` | **MOC-2 / MOC-3** | **NOT_COMPUTABLE** |
| D09 | ψ bacağı + Higgs döngüleri | `ψ` | `2140`, `2250` | H, top | `1/ε` | — | `Y_f` | **MOC-1** | **NOT_COMPUTABLE** |
| D10 | ψ değişimi (iki ekleme) | `ψ, ψ` | `2140`, `2140` | ψ | `1/Λ²` (boyut-6) | — | — | boyut-6 | **NOT_APPLICABLE** |
| D11 | graviton/egrilik döngüleri | `ψ / 𝒪_SM` | `√−g` açılımı | graviton | `1/ε` (`M_Pl` bastırmalı) | — | — | eğrilik operatorleri | **NOT_COMPUTABLE** |
| D12 | dört-fermiyon / boyut-6 | `Q_L, d_R, H` | `2256`, `2227` | fermiyon | `1/ε` (boyut-6) | renk | `Y⁴` | boyut-6 (A06) | **NOT_APPLICABLE** |

**Toplamlar:** 12 sınıf · 10 `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` · 2 `NOT_APPLICABLE` · **0 hesaplandı**.

---

## 3. Neden hiçbiri hesaplanamıyor? (kök nedenler)

| Engel | Kalem | Etkisi |
|---|---|---|
| Gauge-fixing terimi yok | `IN-10` | gauge propagatorü **tanımsız** → gauge ilmek integrali tanımsız |
| Propagator/diyagram kuralları yok | `IN-11` | iç çizgi tanımı yok |
| `𝒪_SM` için şema/μ yok | `IN-14` | `Z_O`'nun şema bağımlılığı belirsiz |
| `γ₅` şeması (d≠4) yok | `IN-13` | `Im C_f` (pseudoskalar) katkısı tanımsız |
| `Z_f, Z_H, Z_A` yok | `IN-15` | `Z_O = Z_Q^{1/2}Z_d^{1/2}Z_H^{1/2}ρ_d` ayrışımı doldurulamaz |
| SM/gauge/fermiyon ilmekleri kapsam dışı | `IN-23` | metin bunları **iki bağımsız yerde** dışlıyor (`5853–5859`, `6008–6011`) |
| Bozonik boyut-5 baz eksik | `CL5` | D08/D09'un karşıterimleri bazda **yok** |

**Kanıt niteliği:** yukarıdakiler *yokluk taramasıyla* desteklenir: `Faddeev`, `gauge-fix`,
`gauge fixing`, `gauge-fixing`, `R_\xi`, `propagator`, `self-energy`, `anomalous dimension`,
`beta function`, `operator mixing`, `'t Hooft`, `Hooft-Veltman`, `ghost field`, `Faddeev-Popov`,
`\mathcal L_{\rm gf}` — **15 kalemin tamamı `main.tex`'te 0 kez** geçiyor.

---

## 4. Yapılabilecekler (ve yapılanlar)

Tek-ilmek *katsayısı* olmadan da şunlar belirlenebilir ve belirlendi:

1. **Hangi** köşelerin devreye girdiği (satır numaralı, sembolik).
2. **Iraksama yapısı**: tüm sınıflar `1/ε` (logaritmik); D10 boyut-6 (`1/Λ²`), D12 boyut-6.
3. **Gauge (renk/zayıf) faktörleri**: grup teorisinden **hesaplanabilir** — `C_F(3)=4/3` (N0/N1),
   `Σ_I t^I t^I ε = −¾ε` (N2). Bu faktörler **tek başına tek-ilmek sonucu değildir**.
4. **Bazdaki karşılığı**: D01–D07 dim-4 sınıfa (CL1/CL2/CL3), D08–D09 **eksik** bozonik sınıflara
   (MOC-2/3, MOC-1) düşer.

---

## 5. Sembolik yazılım kullanımı

Q49 hiçbir sembolik (CAS) hesap motoru kullanmadı; yalnızca grup-teorisi matris çarpımları ve Laurent
polinom aritmetiği (standart kütüphane, elle yazılmış) kullanıldı. Sembolik ifade **analitik kanıt**
olarak sunulmadı.

---

## Tamamlananlar

- 12 diyagram sınıfı, köşe/iç alan/ıraksama/faktör/karşılık/eksik-girdi alanlarıyla defterlendi.
- Konvansiyon (Z, alan renormasyonları, kutup yapısı) açıkça seçilip yazıldı.
- Kök nedenler 7 başlıkta toplandı ve yokluk taramasıyla (15 kalem, hepsi 0) desteklendi.
- Grup-teorisi faktörleri (`C_F`, `−¾ ε`) numerik olarak doğrulandı.

## Kalanlar

- 12 sınıfın **hiçbiri** için katsayı yok.
- Gauge-fixing/hayalet/propagator, şema, `γ₅` şeması, `Z_f/Z_H`: yok.
- D08/D09'un karşıterimleri için bozonik boyut-5 baz (MOC-1…6) yok.

## Operatör bazının durumu

D01–D07'nin karşılıkları mevcut dim-4 sınıfa düşer (CL1/CL2/CL3); D08–D09 ise **metinde bulunmayan**
sınıflara düşer — bu, bazın kapalı olmadığının ikinci kanıtıdır.

## Tek-ilmek hesabının durumu

**YAPILAMADI.** 10 `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` + 2 `NOT_APPLICABLE` + 0 hesaplandı.
Bu defter bir hesap **planı** değil, bir **olanaksızlık kanıtıdır**.

## Anormal boyut matrisi

`Z_ij` üretilmediği için `γ` üretilemez; defterin katkısı yalnızca `γ`'nın hangi köşelerden
besleneceğini göstermektir.

## Wilson katsayısı RG akışı

Karşıterim yapısı bilinmeden `β(C_f)` yazılamaz; yalnızca genel biçim (`μ dC/dμ = Cγ`) verilebilir.

## Q48 kararının güncel durumu

`RENORMALIZATION_INCOMPLETE` — **değişmedi** (katsayı yok).

## Sonraki araştırma sorusu

`Q50-PSI-DIM5-BOSONIC-BASIS` (D08/D09'un karşıterim sınıflarını tamamlar). Ertelenen:
`Q50X-GAUGE-FIXING-SPECIFICATION`, `Q50X-ONE-LOOP-Z-MATRIX`.

## Mühendislik/nümerik doğrulama olgunluğu (%)

Karşıterim defteri bileşeni: **%100** (12/12 sınıf belgelendi). Katsayı hesabı bileşeni: **%0**.
Paket geneli: **%88.0** (mühendislik/nümerik; fizik tamamlanması %0.0).
