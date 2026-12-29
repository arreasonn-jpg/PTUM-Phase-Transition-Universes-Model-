# Q49 — Tek-İlmek Bileşik Operatör Renormalizasyonu ve Anormal Boyut

**Paket:** `validation/v2.7.15_q49_one_loop_operator_renormalization/`
**Soru:** `−ψ𝒪_SM/Λ` etkileşimindeki `ψ𝒪_SM` bileşik operatörünün tek-ilmek renormalizasyonu, operatör
karışımı ve anormal boyutu **mevcut kaynaklardan bağımsız olarak** türetilebilir mi?
**İlke:** yalnızca *hesaplanabilen* sonuçlar üretilir; eksik teorik girdiler açıkça belgelenir.
**Yasak:** Q48'de eksik olduğu belirlenen girdileri varsayarak doldurmak.

**Nihai sınıflandırma: `SYMBOLIC_STRUCTURE_ONLY`.** Fizik tamamlanması **%0.0** — tek bir `Z` katsayısı
bile hesaplanmadı. Sayısal atama: **0** (`C_f`, `Λ`, `g_s`, `g`, `g'`, `Y_f`, `Z_O`, `Z_Oi`, `γ_O`).

---

## 1. Güvenli başlangıç (özet — ayrıntı ayrı raporda)

`Q49_PROVENANCE.json` → **TAM DOĞRULANDI**, `failing_checks: []`.

| Kontrol | Sonuç |
|---|---|
| Q48 commit `cecf650` (ebeveyn `1b52630`) | var, değişiklik kapsamı **A=26 / M=0 / D=0** |
| Q48 kararı | `RENORMALIZATION_INCOMPLETE` (kayıtta doğrulandı) |
| Q48 manifest | **24** girdi, 0 uyuşmazlık; 15 `Q48_*.json` |
| Önceki manifestler | O4.5 **34**, O4.6 **19**, O4.7 **26**, Q47 **19** — hepsi 0 uyuşmazlık |
| Donmuş hash'ler | `main.tex` `0d326d5e…`, `ptum_task1_simulation.py` `c957bbe5…`, P01 v1.0 `e384e6f1…` |
| Önceki paketler | `git status --porcelain` boş (salt-okunur korundu) |

Değişmezler (Q49 boyunca **değişmedi**): Gate 5/6/9 **NOT MET**, Gate 8 **PARTIAL**, Stage-5 **CLOSED**,
P01 **NOT STARTED** (v1.0 dondurulmuş, v1.1 açılmadı), PR #36 **OPEN**, PR #37 **DRAFT**,
Q47 `OPERATOR_NOT_PHYSICALLY_SPECIFIED`, S1 `SUSPENDED_PENDING_PREREQUISITE`.

---

## 2. Yöntem: 44 çapa + 15 kalemli yokluk taraması

- **44 çapa** (`main.tex`), her biri **tek** eşleşme; `all_tokens_ok = true`. Q49'a özgü yeni çapalar:
  spinor kovaryant türev `2227`, hiperyük notasyonu `2228`, Higgs kovaryant türevi `2237`,
  alan şiddetleri `2241–2242`, Clifford/Dirac eşlenik konvansiyonları `2217/2219`,
  skaler dim-reg `5532`, ısı-çekirdeği UV katsayısı `5474`, β-oracle kapsamı `5853`,
  ikinci kapsam beyanı `6008`.
- **Yokluk taraması** (15 kalem, **hepsi 0**): `Faddeev`, `gauge-fix`, `gauge fixing`,
  `gauge-fixing`, `R_\xi`, `propagator`, `self-energy`, `anomalous dimension`, `beta function`,
  `operator mixing`, `'t Hooft`, `Hooft-Veltman`, `ghost field`, `Faddeev-Popov`, `\mathcal L_{\rm gf}`.

> Bu iki kanıt türü birlikte okunmalıdır: **etkileşimler var** (sembolik), **ilmek altyapısı yok**.
> Yokluk kanıtı, "hesaplanamaz" hükmünün dayanağıdır; ihmalin değil.

---

## 3. Girdi mevcudiyeti: 24 kalem

`Q49_INPUT_AVAILABILITY.json` → **AVAILABLE 8 · PARTIAL 4 · MISSING_INPUT 11 · NOT_APPLICABLE 1**.

**Mevcut (sembolik olarak tam):** gauge grubu ve temsiller (`2201`); kovaryant türev normalizasyonu
`−i g_s G^A T^A − i g W t^I − i g' Y B` (`2227–2228`); Higgs kovaryant türevi (`2237`); alan şiddetleri
ve `−¼` kinetik normalizasyonu (`2241`, `2264`); `Y_{u,d,e}` 3×3 sembolleri (`2255–2260`); Higgs
potansiyeli (`2250`); Clifford/Dirac konvansiyonları (`2217–2219`); `𝒪_SM`'in klasik tanımı (`2149`).

**Kritik engeller (6):** `IN-10` **gauge-fixing yok**, `IN-11` **propagator yok**, `IN-13` **γ₅ şeması
yok**, `IN-14` **𝒪_SM için şema yok**, `IN-15` **`Z_f, Z_H, Z_A` yok**, `IN-23` **metin SM/gauge/fermiyon
ilmeklerini iki bağımsız yerde açıkça dışlıyor**.

> **Tek cümlelik sonuç:** gauge propagatorü tanımlı olmadığı için gauge ilmek integrali *tanımsızdır*;
> dolayısıyla hiçbir gauge diyagramı — ve bu operatörün tek-ilmek yapısındaki hiçbir katkı — hesaplanamaz.

**Yeni bulgu — notasyon çatışması:** `Y_f` sembolü metinde **iki anlamda** kullanılıyor:
`2228`'de hiperyük (`−i g' Y_f B_μ`), `2256`'da Yukawa matrisi (`Q̄_L Y_d H d_R`). Q49 sembolik
hesapta bunları ayrı tutar (`Y^Yuk`, `Y^hyp`); karıştırılması hâlinde gauge ve Yukawa katkıları
birbirine karışır.

---

## 4. Operatör bazısı ve kapanış

Baz: `𝒪_d = Q̄_L C_d H d_R`, `𝒪_u = Q̄_L C_u H̃ u_R`, `𝒪_e = L̄_L C_e H e_R` **+ h.c.** (tek tek hiçbiri
Hermitik değildir; h.c. ile Hermitik kapanır).

| Düzey | Sonuç | Dayanak |
|---|---|---|
| dim-4 fermiyonik sınıf | **CLOSED** | grup teorisi: `T^A X T^A = C_F X` (N1), `Σ_I t^I t^I ε = −¾ ε` (N2), Lorentz `{1, γ₅}` (N4) |
| Yukawa bloğu | **MANDATORY_MIXING_STRUCTURAL** | aynı monom yapısı (`2256` ↔ `2149`) — katsayı YOK |
| EOM / toplam türev | **BASIS_NOT_REDUCED** | sistematik seçim yok (`2444` tek örnek) |
| alt-boyut (< 4) | **NOT_APPLICABLE** | kuantum sayıları + ψ-paritesi (tek ekleme mertebesi) |
| boyut-5 `ψ𝒪_SM` | **NOT_CLOSED** | 6 bozonik sınıf metinde yok |

**Boyut muhasebesi (N3, metinle birebir):** `[𝒪_SM]=4` (her monom), `[ψ𝒪_SM]=5`,
`[U_Y] = [ψ]+[𝒪_SM]−[Λ] = 4`, `[C_f/Λ] = −1` (`main.tex:2345–2358`).

**Q49'un yapısal bulgusu (CL5):** `ψ𝒪_SM` boyut-5, tek-ψ, gauge-singlet sektördedir; `ψ↦−ψ`
simetrisi bu operatör tarafından kırıldığı için (`2181`) **aynı sektördeki diğer** boyut-5 bozonik
operatörler yasaklı değildir ve karşıterim olarak gereklidir:

```
MOC-1  ψ (H†H)²        MOC-2  ψ G^A_{μν}G^{Aμν}     MOC-3  ψ G^A_{μν}G̃^{Aμν}
MOC-4  ψ W^I_{μν}W^{Iμν}   MOC-5  ψ B_{μν}B^{μν}    MOC-6  ψ B_{μν}W^{Iμν}
```

Hiçbiri `main.tex`'te **yoktur**. Bu, "baz metnin operatör içeriği içinde kapalı değildir" demektir —
katsayı iddiası değil, **bazis** iddiasıdır.

---

## 5. Karşıterim defteri: 12 sınıf, **0 hesaplandı**

`Q49_COUNTERTERM_LEDGER.json` → **12 sınıf**, **10 `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`**,
**2 `NOT_APPLICABLE`** (ψ-değişimi iki ekleme → boyut-6; dört-fermiyon → boyut-6).

Her sınıf için kaydedilenler: etkileşim köşeleri (satır numaralı), iç alanlar, ıraksama yapısı
(`1/ε`), gauge faktörü (grup teorisi), flavour faktörü, bazdaki karşılığı ve **eksik girdi**.
Örnek: `D01` gluon merdiveni → köşeler `2227`/`2242`, faktör `C_F=4/3` (N0/N1), karşılığı `𝒪_d`;
eksik: `g_s` değeri + gluon propagatorü.

Karşıterim konvansiyonu **Q49 tarafından seçildi ve açıkça yazıldı** (metinde yok):
`𝒪_i^R = Z_ij 𝒪_j^B`, `ψ_B = Z_ψ^{1/2}ψ_R`, `Z_ij = δ_ij + z_ij^{(1)}/ε + …`.

---

## 6. `Z` matrisi ve anormal boyut: yalnızca biçim

- `Z` matrisi: flavour-düzeyi **27×27** (3 tür × 3 nesil²; `C` matrisinin boyutu metinde yazılmadığı
  için bu sayı **varsayım** olarak işaretlidir), **0/729 girdi** hesaplandı.
- Yapısal ayrışım: `Z_O = Z_Q^{1/2} Z_d^{1/2} Z_H^{1/2} ρ_d` — hiçbir faktör mevcut değil.
- Konvansiyon (Q49 seçimi): `γ_O := −μ d ln Z_O/dμ`, `μ d𝒪_R/dμ = −γ_O 𝒪_R`.
- **Kanıtlanan (cebirsel) özdeşlik:** MS'te `Z = 1 + z₁g²/ε + z₂g⁴/ε²` için `γ_O^{(1)} = +2z₁` ve
  `z₂ = z₁(z₁+b₀)/2` **zorunludur** (kod içinde Laurent-polinom aritmetiğiyle türetildi; yanlış `z₂`
  kutbu bırakır: `0.448 ≠ 0`). Bu bir **konvansiyon tutarlılığıdır**, QCD/QED katsayısı **değildir**.
- Ayrı tutulanlar: alan anormal boyutları, bileşik operatör boyutu, Wilson β fonksiyonu,
  `Λ`'nın parametrik rolü, kaynak teriminin RG değişmezliği.

---

## 7. Wilson RG akışı (sembolik)

```
μ d/dμ C_f(μ) = C_f(μ) γ_O(μ)       (matris; transpozesiz — Z soldan, C sağdan çarpar)
μ d/dμ Λ = 0                          (EFT bookkeeping; UV değeri fiziksel girdidir)
μ d/dμ [ (C_f(μ)/Λ) ⟨[𝒪_SM]_R(μ)⟩ ] = 0
```

Akış denkleminin tutarlılığı **komut etmeyen 3×3 karmaşık matrislerle** doğrulandı
(`dC/dt = Cγ ⇔ d(CZ)/dt = 0`; artık `≤ 1e-10`, N6). Katsayı **yoktur**.

---

## 8. ψ kaynak terimi: 5 soru

| # | Yanıt özeti | Durum |
|---|---|---|
| 1 | `[𝒪_SM]_R = Z_O 𝒪_SM` → ölçek bağımlılığı `C_f(μ)`'ye aktarılır (`μ dC_f/dμ = C_f γ_O`) | SYMBOLIC_ONLY |
| 2 | `ψ_B = Z_ψ^{1/2}ψ_R` → kaynak katsayısı `Z_ψ^{1/2}` ile çarpılır | MISSING_INPUT |
| 3 | `⟨[𝒪_SM]_R⟩ = Z_O⟨𝒪_SM⟩ + Σ_i Z_Oi⟨𝒪_i⟩` → karışım diğer beklentiler üzerinden girer | MISSING_INPUT |
| 4 | 4 β fonksiyonu gerekir: `γ_O`, `β(C_f)`, `γ_f/γ_H`, `β(Y_f)` — hiçbiri metinde yok | MISSING_INPUT |
| 5 | **HAYIR** — `γ_O` hesabı beklenti değerini **vermez** | MISSING_INPUT |

**5. soru kritiktir:** `γ_O` (operatör koşması) ile `⟨𝒪_SM⟩` (durum-bağımlı beklenti) **farklı
nesnelerdir**. Q48'in Level C boşluğu (kuantum durumu, termal/Higgs geçmişi, `C_f/Λ`) aynen durur.

---

## 9. Şema ve ölçek

- Skaler sektörün MS-bar reçetesi (`c_i=3/2`, `μ_R = O(E_th)`, `main.tex:337–341`) `𝒪_SM`'e **otomatik
  aktarılamaz** (Q48-L14).
- dim-reg yalnızca skaler ısı-çekirdeği sektöründe beyan edilmiştir (`d=4−ε`, `main.tex:5532`).
- `γ₅` şeması (d≠4) **yoktur** → operatörün pseudoskalar bileşeni (`Im C_f`) için tek-ilmek davranışı
  tanımsız.
- Metin, kendi hesabını "not a completed renormalization prescription" (`5757`) olarak niteler ve
  SM/gauge/fermiyon ilmeklerini iki yerde dışlar (`5853–5859`, `6008–6011`).

**Şema bağımlı ara nicelikler:** `Z_O`, `Z_Oi`, `γ_O`, `C_f(μ)`, `μ_R`.
**Şema bağımsız fiziksel nicelik:** `(C_f/Λ)·⟨[𝒪_SM]_R⟩` toplamı — hesaplanmadı.

---

## 10. Doğrulama

Yapılabilenler (**9/9** geçti, `Q49_NUMERIC_IDENTITIES.json`): SU(3) Casimir `Σ_A T^A T^A = C_F 1`
(`C_F=4/3`), renk yapısı korunumu, SU(2) ε-yapısı korunumu (`−¾ε`), boyut muhasebesi, `γ₅² = 1` ve
Lorentz-skaler bilineer sayısı (2), U(1)_Y singletlik (üç operatör de), Wilson RG cebiri, Hermitiklik.

Yapılamayanlar (girdi yok): ıraksama iptali, gauge parametresi bağımsızlığı, bağımsız cebirsel türetim,
limit kontrolleri.

> Bu kontroller **tek-ilmek hesabının doğruluğunu kanıtlamaz**; grup teorisi, boyut muhasebesi ve RG
> konvansiyonlarının tutarlılığını gösterir. "Yalnızca boyut ve cebir kontrolleri" gerçek bir tek-ilmek
> hesabı **değildir** ve Q49 bunu böyle adlandırmaz.

**Otomatik testler (47 test, `tests/test_ptum_q49_one_loop_renormalization.py`):** operatör boyutları
(üçü de 4), gauge sınıflandırması (U(1)_Y toplamları 0, `3̄⊗3`/`2⊗2` yapıları), Lorentz yapısı
(`{1, γ₅}`, 2 skaler bilineer), karşıterim defterinin durum etiketleri (10 `NOT_COMPUTABLE` +
2 `NOT_APPLICABLE`, 0 hesaplandı), `Z` biçimi (27×27 = 729 girdi, 0 hesaplandı), `γ` konvansiyonu,
MS kutup özdeşliği (`z₂ = z₁(z₁+b₀)/2`, `γ_O^{(1)} = +2z₁`), Wilson akışı cebiri (`CγZ` artığı
≤ 1e-10), manifest bütünlüğü (26/26), sayısal atama yasağı (14 sembol, 0 atama) ve MD'lerin
kapanış başlıkları. Testler **hiçbir dosya yazmaz** ve fizik doğruluğu iddiası taşımaz.

---

## Tamamlananlar

- Q48 `cecf650` + 5 manifest + 3 donmuş hash: **tam doğrulandı** (failing_check yok).
- 44 çapa (tek eşleşme) + 15 kalemli yokluk taraması (hepsi 0) kaydedildi.
- 24 girdi `AVAILABLE/PARTIAL/MISSING_INPUT/NOT_APPLICABLE` olarak sınıflandırıldı; 6 kritik engel açıklandı.
- Üç operatör + 6 ek sınıf; gauge/Lorentz/boyut/chirallik/flavour/Hermitiklik sınıflandırması tamamlandı.
- Kapanış 5 düzeyde değerlendirildi: dim-4 **CLOSED** (grup teorisi kanıtlı), dim-5 **NOT_CLOSED** (6 eksik sınıf).
- 12 karşıterim sınıfı köşe/iç alan/ıraksama/faktör/karşılık/eksik-girdi alanlarıyla defterlendi (0 hesaplandı).
- `Z` (27×27) ve `γ` biçimsel olarak kuruldu; MS kutup özdeşliği cebirsel olarak türetilip doğrulandı.
- Wilson akışı sembolik olarak yazıldı ve komut etmeyen matrislerle doğrulandı.
- ψ kaynak teriminin 5 sorusu yanıtlandı; "γ_O ≠ beklenti değeri" ayrımı vurgulandı.
- 28 iddialık 8 alanlı defter; **9/9** numerik/cebirsel kontrol (hepsi geçti); manifest **26 girdi /
  0 uyuşmazlık** (paket dosyaları + `tests/test_ptum_q49_one_loop_renormalization.py`).
- **47 testlik** koruma paketi yazıldı ve geçti (salt-okunur; hiçbir dosya yazmaz).

## Kalanlar

- `Z_O`, `Z_Oi`, `γ_O`: **hiçbiri** hesaplanmadı (0/729 girdi).
- Gauge-fixing + hayalet sektörü, propagator tanımı: metinde yok → ilmek integrali tanımsız.
- `𝒪_SM` için şema/μ, `γ₅` şeması, `Z_f/Z_H/Z_A`, `Y_f` RG akışı: yok.
- 6 bozonik boyut-5 operatör sınıfı (MOC-1…6): metinde yok.
- `C_f`, `Λ`, `g_s`, `g`, `g'`, `Y_f` değerleri: yok.
- Fiziksel beklenti değeri: tanımsız (Q48 Level C).

## Operatör bazının durumu

**PARTIAL.** dim-4 fermiyonik sınıf tek-ilmek altında **yapısal olarak kapalı** (renk/zayıf/Lorentz
yapısı korunur; grup teorisi kanıtlı). Yukawa bloğu ile karışım **zorunlu (yapısal)**. EOM/toplam türev
indirgemesi **yapılmamış**. Alt-boyut karışımı **yok** (kuantum sayıları + ψ-paritesi).
Fiziksel boyut-5 sektör (`ψ𝒪_SM` dahil) **kapalı değil**: 6 bozonik sınıf eksik.

## Tek-ilmek hesabının durumu

**YAPILAMADI.** 12 karşıterim sınıfının 10'u `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`, 2'si
`NOT_APPLICABLE`. Tek bir katsayı üretilmedi. Neden: gauge-fixing/propagator/şema/`γ₅`/`Z_f` yok
(`IN-10, IN-11, IN-13, IN-14, IN-15`). Nihai etiket: **`SYMBOLIC_STRUCTURE_ONLY`**.

## Anormal boyut matrisi

**YOK.** Konvansiyon tanımlı (`γ_O := −μ d ln Z_O/dμ`), RG denklemi yazılı, MS kutup özdeşliği
(`γ_O^{(1)} = +2z₁`, `z₂ = z₁(z₁+b₀)/2`) cebirsel olarak türetilmiş — ancak `Z` hesaplanmadığı için
`γ_O` **hiçbir değer almaz**. Sayı uydurulmadı.

## Wilson katsayısı RG akışı

**SYMBOLIC_ONLY.** `μ dC_f/dμ = C_f γ_O`; `Λ` koşmaz; kaynak teriminin RG değişmezliği
`d/dμ[(C_f/Λ)⟨𝒪⟩_R] = 0`. Denklemler yazıldı ve cebirsel tutarlılığı doğrulandı; katsayı yok.

## Q48 kararının güncel durumu

**`RENORMALIZATION_INCOMPLETE` — DEĞİŞMEDİ.** Q49 gerçek bir `Z_O/Z_Oi/γ_O` hesabı üretmediği için
güncelleme koşulu sağlanmadı. Q47 `OPERATOR_NOT_PHYSICALLY_SPECIFIED` de değişmedi; S1
`SUSPENDED_PENDING_PREREQUISITE` durumunu koruyor.

## Sonraki araştırma sorusu

**`Q50-PSI-DIM5-BOSONIC-BASIS`** — `ψ𝒪_SM` ile aynı sektördeki **tam** boyut-5 tek-ψ operatör bazısı
(`ψ(H†H)²`, `ψG²`, `ψGG̃`, `ψW²`, `ψB²`, `ψBW`) kanonik girdilerden numaralandırılabilir mi ve
hangileri metnin eyleminde zaten mevcut? (Q49 CL5 bulgusunun doğal devamı; yeni UV fiziği gerekmez.)
Ertelenen: `Q50X-GAUGE-FIXING-SPECIFICATION` (model tamamlanması), `Q50X-ONE-LOOP-Z-MATRIX`
(gauge-fixing + şema + `γ₅` olmadan yapılamaz).

## Mühendislik/nümerik doğrulama olgunluğu (%)

**%88.0** (ağırlıklar toplamı 1.0) — **yalnızca mühendislik/nümerik doğrulama olgunluğudur**; teorinin
doğruluğunu veya fiziksel gerçekliğini ölçmez. Gerçek tek-ilmek katsayı hesabı bileşeni **0.00**
(ağırlık 0.09), fiziksel beklenti bileşeni **0.00** (ağırlık 0.03). **Fizik tamamlanması: %0.0.**
