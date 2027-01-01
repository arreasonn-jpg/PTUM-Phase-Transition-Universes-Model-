# Fermiyonik–Bosonik Karışım Denetimi (27 ⊕ 9 İddiası)

**Paket:** `validation/v2.7.18_q51_combined_dim5_basis_prerequisites/`
**Karar:** `COMBINED_BASIS_PARTIAL` · **Blok-köşegen:** DOĞRULANDI · **Gerekçe:** DÜZELTİLDİ

---

## 1. Araştırma sorusu

Q50.1'in şu gerekçesi doğru mu: *"Fermiyon sayısı mod 2 nedeniyle fermiyonik ve bosonik sektörler
karışamaz"*? Değilse, karışımı yasaklayan **başka bir seçim kuralı** var mı? İstenen altı eşleşmenin
her biri hangi kararı alır?

## 2. Kullanılan kaynaklar

- **main.tex 2149–2155** — `ψ O_SM/Λ`, `O_SM` üç Yukawa monomu + h.c.
- **main.tex 2181–2184** — fermiyonik operatör `ψ`'de tek.
- **main.tex 2159–2173** — `c^S`/`c^P` ayrımı (CP yapısı **kanonik**).
- **main.tex 2196, 2201–2206** — nesil sayısı ve temsiller.
- **Q50.1** `Q50_1_Q50_COMPARISON.json` → `q49_block.structure` ("capraz blok yok (fermiyon sayisi
  mod 2)") — denetlenen iddia.
- **Q50.1** `Q50_1_CP_Z2.json`, `Q50_1_OPERATOR_SPACE.json` — bosonik blok verisi.

## 3. Matematiksel yöntem

Bir çapraz çiftin karışmasını yasaklayabilecek **yedi aday kural** tanımlandı ve her biri iki blok için
ayrı ayrı hesaplandı:

| Kod | Kural | Fermiyonik | Bosonik | Yasaklar? |
|---|---|---|---|---|
| R1 | `U(1)_F` toplam fermiyon sayısı | `0` (`Q̄`: −1, `d_R`: +1) | `0` | **hayır** |
| R2 | mod-2 fermiyon paritesi `(−1)^{#f}` | `+1` (2 alan) | `+1` (0 alan) | **hayır** |
| R3 | ψ-paritesi | `−1` | `−1` | hayır |
| R4 | CP | even+odd (`c^S`/`c^P`) | even+odd | hayır |
| R5 | gauge temsili | singlet | singlet | hayır |
| R6 | Lorentz | skaler | skaler | hayır |
| **R7** | **harici fermiyon bacak sayısı** | **2** | **0** | **EVET** |

**R7'nin kanıtı (kinematik):** her etkileşim vertexi **0 veya 2** fermiyon bacağı taşır (Yukawa: 2;
gauge: 2; skaler: 0; `ψ`: 0). Bir fermiyon çizgisi bu nedenle **açılamaz veya kapanamaz**. Karşıterim,
düzeltilen 1PI Green fonksiyonunun harici bacaklarıyla **aynı alan içeriğini** taşımak zorundadır.
`2 ≠ 0` ⇒ çapraz karışım **tüm mertebelerde** yasak.

**Etiket sorunu:** R7 bir **tam simetri değildir**. Bu nedenle `FORBIDDEN_BY_EXACT_SYMMETRY` yanlış
olurdu; `FORBIDDEN_BY_GAUGE_REPRESENTATION` yanlış (iki blok da singlet); `DIAGRAM_REQUIRED` yanlış
(diyagram **yok**, gerekli değil); `POSSIBLE_BY_SYMMETRY` yanlış; `NOT_CLASSIFIABLE` yanlış
(sınıflandırma kesin). Bu yüzden **tek** bir ek etiket açıkça bildirildi:
**`FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS`**. Sözlük genişletmesi JSON'da `vocabulary_extended: true`
ve gerekçesiyle kayıtlıdır.

## 4. Sonuçlar

### 4.1 Q50.1'in gerekçesi

| Kalem | Değer |
|---|---|
| İddia | "fermiyon sayısı mod 2 nedeniyle karışamaz" |
| Durum | **`INSUFFICIENT_MISATTRIBUTED`** |
| Neden | `ψQ̄_LHd_R` iki fermiyon taşır → parite `+1`; `ψ(H†H)²` sıfır → `+1`. **Aynı parite.** |
| Sonuç korunuyor mu? | **evet** — blok-köşegen doğru |
| Düzeltilmiş gerekçe | **R7**: harici fermiyon bacak sayısı `2 ≠ 0` |

### 4.2 İstenen altı eşleşme + üç ek

| # | Fermiyonik | Bosonik | Karar | Yasaklayan |
|---|---|---|---|---|
| P1 | `ψQ̄_L C_d H d_R` | `ψ(H†H)²` | `FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS` | R7 |
| P2 | `ψQ̄_L C_u H̃ u_R` | `ψ(H†H)²` | aynı | R7 |
| P3 | `ψL̄_L C_e H e_R` | `ψ(H†H)²` | aynı | R7 |
| P4 | `ψQ̄_L C_d H d_R` | `ψH†H` (boyut 3) | aynı | R7 |
| P5 | `ψQ̄_L C_d H d_R` | `ψG²` | aynı | R7 |
| P6 | `ψQ̄_L C_u H̃ u_R` | `ψW²` | aynı | R7 |
| P7 | `ψL̄_L C_e H e_R` | `ψB²` | aynı | R7 |
| P8 | CP-odd `i c^P ψf̄γ_5f` | `ψFF̃` (dual) | aynı | R7 |
| P9 | `ψQ̄_L C_d H d_R` | `ψ⁵` | aynı | R7 |

**9/9 yasaklı**, `cross_block_possible_count = 0`, `diagram_exists = false`, katsayı **tanımsız**
(diyagram yok → katsayı hesaplanamaz, sıfır olduğu da *kanıtlanmış sayılmaz*; yalnızca **karışım
diyagramı yoktur**).

### 4.3 Blok içi karşılaştırma (kural gerçekten ayırt ediyor mu?)

| # | Çift | Karar |
|---|---|---|
| B1 | `ψ(H†H)² ↔ ψG²` | `POSSIBLE_BY_SYMMETRY` (R1–R7 hiçbiri yasaklamaz) |
| B2 | `ψG² ↔ ψW²` | `POSSIBLE_BY_SYMMETRY` |
| B3 | `F_d ↔ F_u` | `FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS` (harici **alan içeriği** farklı: `Q̄Hd` vs `Q̄H̃u`) |

R7'nin blok **içinde** karışımı yasaklamadığı, blok **arasında** yasakladığı görülüyor: kural, beklenen
ayırt ediciliğe sahip.

### 4.4 EOM kaynaklı çapraz dönüşüm

**Yok.** Gerekli yapı `ψH†·(ψQ̄d/Λ)` boyutundadır: `1+1+1+3+1 = 7`, `Λ` ile **6** → dim-5 kapsamında
değil. Boyut sayımı bunu dışlar (`EXCLUDED_BY_DIMENSION_COUNTING`).

Tek gerçek dikey dönüşüm **vev indirgemesidir**: `ψO_SM → ψf̄(y^S + i y^Pγ_5)f` (dim 5 → 4). Bu, dim-4
`ψf̄f` operatörleriyle karışımı **mümkün** kılar (aynı harici alan içeriği) ve bir-ilmek ön koşuludur;
**hesaplanmadı**.

## 5. Doğrulama

| Kontrol | Sonuç |
|---|---|
| N4 | iki blokta parite `+1` → Q50.1 gerekçesi geçersiz ✓ |
| N5 | `2 ≠ 0` → 9/9 yasak ✓ |
| N6 | çapraz izinli 0, blok-içi 2 ✓ |
| N7 | tüm operatörler ψ-tek ✓ |
| N11 | EOM çapraz dönüşüm yok ✓ |
| N17 | çapraz diyagram 0 ✓ |

> Sembolik/yazılım doğrulamasıdır; fiziksel gerçekleşme kanıtı değildir.

## 6. Fiziksel yorum

- Fiziksel olarak iki blok farklı **harici durumlar** tanımlar: 2 fermiyon (bozunma, saçılma) vs 0
  fermiyon (bozon üretimi). Renormalizasyon, harici durumları **korur**; bu yüzden karışım olmaz.
- Q50.1'in parite argümanı "doğru sonuç, yanlış gerekçe" durumudur; bilimsel kayıt bunu açıkça ayırır.
- Fermiyonik blokta CP yapısı **kanoniktir** (`c^S`, `c^P`), bosonik blokta ise `CP(ψ)` **tanımsızdır**
  (Q50.1). Bu asimetri, fermiyonik bloğun CP sınıflandırmasının daha güçlü olduğunu gösterir.
- Hiçbir sayı atanmadı.

## 7. Sınırlamalar

1. R7 **kinematik** bir kuraldır; biçimsel ispatı (Ward-benzeri özdeşlik düzeyinde) Q52'ye bırakıldı.
2. Karışımın "sıfır olduğu" değil, **karışım diyagramının olmadığı** gösterildi.
3. Vev-indirgenmiş dim-4 sektörle karışım **hesaplanmadı**.
4. Boyut-6/7 yapılar kapsam dışı; orada harici bacak eşleşmesi farklı davranabilir.

## 8. Karar

**Blok-köşegen: `CONFIRMED_REASON_CORRECTED`.** Q50.1 gerekçesi: `INSUFFICIENT_MISATTRIBUTED`.
Çapraz karışım: `FORBIDDEN_ALL_PAIRINGS` (9/9, R7). Ana karar: **`COMBINED_BASIS_PARTIAL`**.

## 9. Sonraki araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` — R7'nin biçimsel kanıtı ve dim-4 sektörüyle karışımın ön koşulları.

---

## Tamamlananlar

- Yedi kural iki blok için hesaplandı; **yalnızca R7** yasaklıyor.
- **Q50.1'in mod-2 parite gerekçesinin geçersiz olduğu** kanıtlandı (iki blok da `+1`).
- 9 çapraz çift sınıflandırıldı (hepsi yasak) ve 3 blok-içi çift karşılaştırma için kaydedildi.
- R7'nin tam simetri olmadığı belirtildi; etiket sözlüğü **tek** ekle açıkça genişletildi.
- EOM çapraz dönüşümünün boyut sayımıyla dışlandığı gösterildi.

## Kalanlar

- R7'nin biçimsel (Ward-benzeri) ispatı.
- Vev-indirgenmiş dim-4 sektör karışımı.
- Boyut-6/7'de aynı denetim.

## Bilimsel karar

Blok-köşegen **doğru**, gerekçe **düzeltildi** (R7). Çapraz karışım **yasak**. Karar:
**`COMBINED_BASIS_PARTIAL`**.

## Mühendislik/nümerik olgunluk (%)

**%93.0** (mühendislik/sembolik düzey).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q52 için önerilen araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` (ertelenen: `Q52-EVANESCENT-BASIS`).
