# Q51 — Birleşmiş Fermiyonik–Bosonik Boyut-5 Baz ve Bir-İlmek Ön Koşulları

**Paket:** `validation/v2.7.18_q51_combined_dim5_basis_prerequisites/`
**Karar:** **`COMBINED_BASIS_PARTIAL`** (alt kararlar ayrıca kayıtlı)
**Blok-köşegen yapı:** **DOĞRULANDI** — ancak **gerekçe düzeltildi**
**Fiziksel tamamlanma:** **%0.0** · **Mühendislik olgunluğu:** **%93.0**

---

## 1. Araştırma sorusu

Fermiyonik ve bosonik boyut-5 operatörleri gerçekten **ayrı renormalizasyon blokları** mı oluşturuyor,
yoksa aralarında bir-ilmek karışımı mümkün mü?

Alt sorular: Q50.1'in "fermiyon sayısı mod 2" gerekçesi geçerli mi? Geçerli değilse hangi seçim kuralı
geçerli? Q49'un 27'si ile Q50.1'in 9'u **36** olarak toplanabilir mi? Renormalizasyon için hangi
girdiler eksik?

## 2. Kullanılan kaynaklar

| Çapa | Satır | İçerik |
|---|---|---|
| E / gauge grubu | 2193 | `SU(3)_c×SU(2)_L×U(1)_Y` |
| Nesil sayısı | 2196 | "three fermion generations, no right-handed neutrino" |
| Fermiyon temsilleri | 2201–2206 | `Q_L(3,2,1/6)`, `u_R(3,1,2/3)`, `d_R(3,1,-1/3)`, `L_L(1,2,-1/2)`, `e_R(1,1,-1)`, `H(1,2,1/2)` |
| Dört PTUM skaleri | 2210 | `Φ, ψ, χ, Φ_res` gerçek `(1,1,0)` |
| Eğrilik kapsamı | 2212 | minimal eğrilik çiftlemesi (ξ terimleri **yok**) |
| `O_SM` | 2149–2155 | `Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.`, `ψ O_SM/Λ` |
| Flavour matrisleri | 2157 | `C_{u,d,e}` "dimensionless flavour matrices" (boyut **yazılmamış**) |
| Köşegen katsayı | 2159–2160 | `C_{f,ii}=c^S_{fi}+i c^P_{fi}` (tek-flavour kütle tabanı) |
| EWSB sonrası yapı | 2160–2173 | `ψ f̄(y^S_{ψf} + i y^P_{ψf}γ_5)f`, `y^S=c^S v/(√2Λ)` |
| ψ-paritesi | 2181–2184 | "dimension-five fermion operator is **odd in ψ**" (kanonik ifade) |
| Flavour belirsizliği | 2184–2186 | "flavour matrices and their mixing constraints are **unspecified**" |
| Z₂ (açık) | 1086–1089 | `C_f ≠ 0` iken açık kırılma |
| Z₂ (kendiliğinden) | 1142–1148 | `ψ_min=±√(−m_eff²/λ_ψ)`, domain-wall |
| `Y_f` boyutu | 2256–2260 | `Y_{u,d,e}` "dimensionless complex **3×3**" |
| Boyut tablosu | 2356 | `[C_f]=[Y_f]=0`, `dimension-five EFT interaction` |
| Sema sözcüğü | 320, 338, 5532, 5543, 5857 | MS-bar / d=4−ε **yalnızca** skaler CW etkin potansiyeli ve ısı çekirdeği bağlamında |

Önceki paketler **salt-okunur**: Q47 (`1b52630`), Q48 (`cecf650`), Q49 (`00d3a4f`), Q50 (`329acaf`,
`1a4179c`), Q50.1 (`515ba28`). 8 manifest, 0 uyuşmazlık.

## 3. Matematiksel yöntem

1. **Envanter:** üç kaynak kümesi — A (fermiyonik), B (bosonik, Q50.1'den aynen), C (kapsam dışı ama
   karar duyarlı).
2. **Yedi seçim kuralı (R1–R7):** bir çapraz çiftin karışmasını yasaklayabilecek her aday kural tek
   tek sınandı: `U(1)_F`, mod-2 fermiyon paritesi, ψ-paritesi, CP, gauge temsili, Lorentz yapısı,
   harici alan içeriği.
3. **Çift sınıflandırması:** 9 çapraz çift (istenen 6 eşleşme + 3 ek) ve 3 blok-içi çift.
4. **Diyagram fizibilitesi:** 7 diyagram sınıfı; vertex, iç çizgi, ilmek mertebesi, harici yapı, gauge
   kontraksiyonu, flavour yapısı, diverjans olasılığı, eksik girdiler.
5. **Kapanış merdiveni L0–L5:** ham → gauge-invariant → IBP → EOM → fiziksel → genişletilmiş.
6. **Sema matrisi:** 14 kalem; her biri `SPECIFIED` / `PARTIALLY_SPECIFIED` / `NOT_SPECIFIED`.
7. **Konvansiyon:** `O_i^bare = Z_ij O_j^ren`, `γ = Z^{-1} μ dZ/dμ`; RG denkleminin işareti ve indeks
   sırası türetildi ve **fizik-dışı** 2×2 örnekle sayısal olarak doğrulandı.

## 4. Sonuçlar

### 4.1 Merkezî bulgu — Q50.1'in gerekçesi geçersiz, sonucu geçerli

| Kural | Fermiyonik blok | Bosonik blok | Yasaklar mı? |
|---|---|---|---|
| R1 `U(1)_F` | 0 | 0 | **hayır** (aynı) |
| **R2 mod-2 fermiyon paritesi** | **+1** | **+1** | **hayır (aynı)** ← Q50.1'in dayandığı kural |
| R3 ψ-paritesi | −1 | −1 | hayır (aynı) |
| R4 CP | even+odd (`c^S`/`c^P`) | even+odd | hayır |
| R5 gauge temsili | singlet | singlet | hayır |
| R6 Lorentz | skaler | skaler | hayır |
| **R7 harici fermiyon bacak sayısı** | **2** | **0** | **EVET** |

`ψ Q̄_L H d_R` **iki** fermiyon alanı taşır → mod-2 parite `+1`. `ψ(H†H)²` sıfır fermiyon → `+1`.
**İki blok aynı pariteye sahiptir**, dolayısıyla parite argümanı bu çifti *yasaklayamaz*.
Q50.1'in **sonucu** (blok-köşegen) doğru, **gerekçesi** yanlış atfedilmiştir: `INSUFFICIENT_MISATTRIBUTED`.

**Doğru kural (R7):** her vertex 0 veya 2 fermiyon bacağı taşır; bir fermiyon çizgisi etkileşimle
açılamaz veya kapanamaz. Karşıterim, düzeltilen Green fonksiyonunun harici bacaklarıyla **aynı alan
içeriğini** taşımak zorundadır. `2 ≠ 0` ⇒ karışım yasak.

> R7 bir **tam simetri değil**, kinematik bir seçim kuralıdır. Bu yüzden `FORBIDDEN_BY_EXACT_SYMMETRY`
> etiketi bu çiftler için **yanlış** olurdu; istenen beşli etiketten hiçbiri uygun olmadığı için
> **tek** bir ek etiket açıkça bildirildi: **`FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS`**.

### 4.2 Dokuz çapraz çiftin tamamı yasaklı

| # | Fermiyonik | Bosonik | Karar |
|---|---|---|---|
| P1 | `ψQ̄_L C_d H d_R` | `ψ(H†H)²` | `FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS` |
| P2 | `ψQ̄_L C_u H̃ u_R` | `ψ(H†H)²` | aynı |
| P3 | `ψL̄_L C_e H e_R` | `ψ(H†H)²` | aynı |
| P4 | `ψQ̄_L C_d H d_R` | `ψH†H` (boyut 3) | aynı |
| P5–P7 | fermiyonik | `ψG²`, `ψW²`, `ψB²` | aynı |
| P8 | CP-odd `i c^P ψf̄γ_5f` | `ψFF̃` | aynı |
| P9 | `ψQ̄_L C_d H d_R` | `ψ⁵` | aynı |

Blok-içi çiftler **izinlidir** (`POSSIBLE_BY_SYMMETRY`, 2 çift): ör. `ψ(H†H)² ↔ ψG²`.
Yani yasaklama sektörler **arasında**, sektör **içinde** değil — tam olarak beklenen yapı.

**Hiçbir katsayı hesaplanmadı**; çapraz blok katsayıları **tanımsızdır** (diyagram yok).

### 4.3 Kapanış merdiveni

| Seviye | Fermiyonik | Bosonik | Birleşik |
|---|---|---|---|
| L0 ham | 27 (koşullu) | 13 | 40 |
| L1 gauge-invariant | 27 | 13 (2'si geçersiz) | 40 |
| L2 IBP | 27 | 12 | 39 |
| L3 EOM | 27 | 9 | 36 |
| L4 fiziksel bağımsız | **≤ 27** (koşullu) | 9 | **9 + (≤27)** |
| L5 genişletilmiş | **tanımsız** | **tanımsız** | **tanımsız** |

**Birleşmiş baz ilan edilmedi** (`combined_declared = null`). `9 + 27 = 36` aritmetiği **reddedildi**:
fermiyonik sayım koşullu, fiziksel bağımsızlık kanıtlanmadı, L5 tanımsız, C kümesi kapsam dışı.

### 4.4 EOM / vev dönüşümleri

- **EOM ile çapraz sektör dönüşümü: YOK.** Gerekli yapı `ψH†(ψQ̄d/Λ)` boyutundadır → boyut 6 (Λ ile 5),
  yani dim-6 gerektirir. Boyut sayımı bunu dim-5 kapsamında dışlar.
- **Vev indirgemesi: VAR.** EWSB sonrası `ψO_SM → ψf̄(y^S + i y^Pγ_5)f` (2160–2173): boyut 5 → 4.
  3 tür × {skaler, pseudoskalar} = **6 dim-4 yapı**. Bu bir EOM indirgemesi **değil**, vakum beklenen
  değer indirgemesidir ve dim-4 `ψf̄f` operatörleriyle karışımı **mümkün** kılar (aynı harici alan
  içeriği) — bu, bir-ilmek ön koşullarının gerçek bir parçasıdır ve **hesaplanmadı**.

### 4.5 Sema ve eksik girdiler

14 kalem: **6 kısmen** belirtilmiş, **8 belirtilmemiş**, **tam belirtilen 0**.

Kritik nüans: metin MS-bar ve `d=4−ε` **içerir** (320, 5532) — ama **yalnızca** skaler Coleman-Weinberg
etkin potansiyeli ve ısı çekirdeği tek-ilmek kutbu için. `main.tex:5543` açıkça "no renormalization
scale or MS-bar finite constant is inserted" der; `main.tex:5857` ise "No EFT cutoff, renormalized
boundary values, finite matching conditions, SM/gauge/fermion loops … selected here" diyerek **dim-5
operatör karışımı için hiçbir EFT girdisinin seçilmediğini** beyan eder.

## 5. Doğrulama

**20/20 kontrol geçti** (`Q51_NUMERIC_IDENTITIES.json`, `max_abs_diff = 0.0`):

| ID | Kontrol |
|---|---|
| N0 | tüm operatörler boyut 5 |
| N1 | fermiyonik hiperyük toplamı 0 |
| N2–N3 | SU(3): `3̄×3→1`; SU(2): `2×2→1` (ε) |
| **N4** | **mod-2 fermiyon paritesi iki blokta AYNI (+1)** → parite argümanı geçersiz |
| **N5** | **R7: 2 ≠ 0 → 9/9 çift yasaklı** |
| N6 | çapraz izinli çift 0; blok-içi 2 |
| N7 | tüm ψ-giydirilmiş operatörler ψ-tek |
| N8 | `c^S`/`c^P` iki ψ dalında çaprazlanır |
| N9 | 27 koşullu / 54 gerçek parametre |
| N10–N11 | IBP 0/12; EOM çapraz dönüşüm yok |
| N12 | vev indirgemesi 6 dim-4 yapı |
| **N13** | `γ = Z^{-1} μ dZ/dμ` kimliği (fizik-dışı 2×2), sapma `4.5e-11` |
| **N14** | RG işareti `dC/dlnμ = γ^T C`; alternatif konvansiyon da tutarlı |
| N15 | birleşmiş baz ilan edilmedi |
| N16 | 14 kalem / tam belirtilen 0 |
| N17 | çapraz diyagram 0; hesaplanabilir 0 |
| N18 | bosonik blok Q50.1 ile birebir |
| N19 | sema sözcüğü skaler sektörle sınırlı |

Çapalar: **25** (`Q51-S01…S25`), yokluk taraması: **14 kalem, hepsi 0**. İddia defteri: **35**.

> Testler ve kontroller **sembolik/yazılım doğrulamasıdır**; fiziksel gerçekleşme veya
> renormalizasyon kanıtı **değildir**.

## 6. Fiziksel yorum

- Sonuç **sağlam ve pratiktir**: karışım matrisi `Z = Z_ferm ⊕ Z_bos` blok-köşegendir, fakat bu artık
  "parite" ile değil **alan içeriği eşleşmesi** ile gerekçelendirilir. Fiziksel içerik değişmez;
  gerekçe daha güçlü hale gelir (R7 tüm mertebelerde geçerlidir, mod-2 parite argümanı ise zaten
  çiftleri ayırt etmiyordu).
- Fermiyonik blok, metnin kendi ifadesiyle `ψ`'de tektir (2181–2184) ve CP yapısı `c^S`/`c^P` ile
  **kanonik olarak** verilmiştir — bu, bosonik blokta `CP(ψ)` tanımsızlığından farklıdır.
- EWSB sonrası fermiyonik dim-5 blok dim-4 `ψf̄f` / `ψf̄iγ_5f` yapılarına iner: bir-ilmek hesabı
  yapılırsa bu dim-4 operatörlerle karışım **kaçınılmaz** bir ön koşuldur.
- Katsayılar, `C_f`, `Y_f`, `Λ`, `μ` hakkında **hiçbir sayı** yoktur.

## 7. Sınırlamalar

1. Fermiyonik **27 koşulludur**: `C_f` için 3×3 boyutu metinde **yazılmamıştır** (`Y_f` için yazılmıştır).
2. Flavour rotasyonlarıyla indirgeme yapılamadı (texture'lar belirtilmemiş) → L4 sayısı **üst sınırdır**.
3. L5 (genişletilmiş uzay) **tanımsız**; evanescent ve `γ_5` şeması yok.
4. C kümesi (dim-7, diğer PTUM skalerleri, 4-fermiyon) kapsam dışı — ve **karar duyarlı**.
5. Hiçbir diyagram hesaplanmadı; hiçbir `Z`, `γ`, `β` elemanı üretilmedi.
6. Q47/Q48/Q49 kararları korunur: bu paket onları **değiştirmez**.

## 8. Karar

**Ana karar: `COMBINED_BASIS_PARTIAL`.**

| Alt karar | Değer |
|---|---|
| Blok-köşegenlik | `CONFIRMED_REASON_CORRECTED` (R7) |
| Q50.1 gerekçesi | `INSUFFICIENT_MISATTRIBUTED` |
| Çapraz sektör karışımı | `FORBIDDEN_ALL_PAIRINGS` (9/9) |
| Fermiyonik blok | `CONDITIONAL_FLAVOUR` (27 / 54 gerçek) |
| Bosonik blok | `INHERITED_FROM_Q501` (9) |
| Renormalizasyon | `NOT_COMPUTED` (0 eleman) |
| Birleşmiş baz boyutu | **ilan edilmedi** (`null`; naif toplam 36 reddedildi) |

**Değişmeyenler:** Q47 `OPERATOR_NOT_PHYSICALLY_SPECIFIED` · Q48 `RENORMALIZATION_INCOMPLETE` ·
Q49 `SYMBOLIC_STRUCTURE_ONLY` · Q50 `COMPLETE_BOSONIC_DIM5_BASIS` (kendi kapsamında) ·
Q50.1 `Q50_BASIS_CORRECTED` · S1 `SUSPENDED_PENDING_PREREQUISITE` · Gate 5/6/9 NOT MET ·
Gate 8 PARTIAL · Stage-5 CLOSED · P01 NOT STARTED · PR #36 OPEN · PR #37 DRAFT.

## 9. Sonraki araştırma sorusu

**`Q52-CROSS-BLOCK-DIAGRAM-PROOF`** — R7'nin tüm mertebelerde geçerliliğinin biçimsel kanıtı ve
dim-4 `ψf̄f` (vev-indirgenmiş) sektörüyle karışımın bir-ilmek ön koşulları. Ertelenen:
`Q52-EVANESCENT-BASIS`, `Q52-DIM7-COMPLETION`, `Q52-OTHER-SCALAR-COMBINED-BASIS`.

---

## Tamamlananlar

- Fermiyonik (A) ve bosonik (B) envanterler bağımsız olarak kuruldu; bosonik 9 Q50.1'den **aynen** devralındı.
- **Yedi seçim kuralı** tek tek sınandı; yalnızca R7'nin yasakladığı **kanıtlandı**.
- **Q50.1'in mod-2 parite gerekçesinin yetersiz olduğu** gösterildi (iki blok da +1) ve yerine R7 konuldu.
- 9 çapraz çiftin tamamı sınıflandırıldı; blok-içi çiftlerin izinli olduğu gösterildi.
- 7 diyagram sınıfı ve çapraz blok için **diyagram yokluğu** kaydedildi.
- 14 kalemlik eksik girdi matrisi ve sema kapsam nüansı (MS-bar yalnızca skaler sektörde) belgelendi.
- `γ = Z^{-1}μdZ/dμ` ve `dC/dlnμ = γ^T C` türetildi, işaret konvansiyonları ayrıldı, sayısal olarak doğrulandı.
- 25 çapa, 14 kalem yokluk taraması (hepsi 0), 20/20 kontrol, 35 iddia, manifest 0 uyuşmazlık.

## Kalanlar

- `C_f` boyutu/texture'ı: metinde yok → fermiyonik sayı **koşullu**.
- Flavour indirgemesi ve fiziksel bağımsızlık: **kanıtlanmadı**.
- L5 genişletilmiş uzay: **tanımsız** (evanescent, `γ_5` şeması, redundant taban).
- Dim-7 / diğer skalerler / 4-fermiyon: kapsam dışı, **karar duyarlı**.
- Bir-ilmek diyagramlar, `Z`, `γ`, `β`: **hesaplanmadı**.

## Bilimsel karar

Blok-köşegen yapı **doğrudur**; gerekçe **düzeltilmiştir** (mod-2 parite değil, harici fermiyon bacağı
sayısı). Çapraz sektör karışımı **hiçbir çiftte mümkün değildir**. Birleşmiş baz **kapalı değildir**:
fermiyonik sayım koşullu, genişletilmiş uzay tanımsız. Ana karar: **`COMBINED_BASIS_PARTIAL`**.

## Mühendislik/nümerik olgunluk (%)

**%93.0** (ağırlık toplamı 1.0). Bileşenler: provenans 0.06 · çapa/yokluk 0.05 · fermiyonik envanter 0.12 ·
bosonik devralma 0.07 · blok denetimi 0.13 · diyagram fizibilitesi 0.12 · kapanış merdiveni 0.10 ·
sema matrisi 0.09 · Z/γ konvansiyonları 0.08 · uzlaştırma 0.04 · numerik 0.04 · iddia defteri 0.03
(hepsi 1.0); **anormal boyut / bir-ilmek hesabı bileşeni (0.07) 0.00**.
Bu yüzde **yalnızca mühendislik, sembolik ve numerik doğrulama** düzeyidir.

## Fiziksel tamamlanma (%)

**%0.0** — hiçbir katsayı, anormal boyut veya `Z` elemanı hesaplanmadı.

## Q52 için önerilen araştırma sorusu

**`Q52-CROSS-BLOCK-DIAGRAM-PROOF`**: R7'nin biçimsel kanıtı + vev-indirgenmiş dim-4 `ψf̄f` sektörüyle
karışımın bir-ilmek ön koşulları. Ertelenen: `Q52-EVANESCENT-BASIS`, `Q52-DIM7-COMPLETION`,
`Q52-OTHER-SCALAR-COMBINED-BASIS`.
