# O4.7 — O4.6 Kararının Yeniden Değerlendirilmesi

**Paket:** `validation/v2.7.12_o47_z2_source_reconciliation/`
**Makine çıktısı:** `O47_DECISION_REVIEW.json`
**Önceki karar:** O4.6 → `NOT_ADMISSIBLE_IN_CURRENT_MODEL` (commit `2d19580`, CI run `52529033253`, PR #37 DRAFT)
**Bu paketin kararı:** **`CONDITIONAL_ON_Cf`**

> O4.6 paketi (`validation/v2.7.11_o46_psi_seed_admissibility/`) **salt-okunur** kalmıştır; 25 iddiası ve manifesti değiştirilmemiştir. Kapsam düzeltmesi bu paketin kendi defterine (`O47-L12`) yazılmıştır.

---

## 1. Karar

**`CONDITIONAL_ON_Cf`**

Tek cümleyle: *O4.6'nın kararı, denetlediği kanonik skaler sektör (M0) için aynen geçerlidir; boyut-5 operatör etkinse (`C_f ≠ 0`, `⟨O_SM⟩ ≠ 0`) ψ = 0 değişmezliği kaybolur ve karar `C_f`'ye koşullu hale gelir. `C_f` metinde sabitlenmediği için kesin fiziksel hüküm verilmez.*

İzinli etiketler içinden seçim gerekçeleri:

| Etiket | Neden seçilmedi / seçildi |
|---|---|
| `CONFIRMED_NOT_ADMISSIBLE` | **Reddedildi.** Operatör `ψ = 0`'da gerçekten kaynak üretir (tadpole); "değişmez altuzay" ifadesi tüm EFT için olduğu gibi korunamaz. |
| `CONFIRMED_NOT_ADMISSIBLE_WITH_SYMMETRY_BREAKING` | **Reddedildi.** Z₂ kırılması ile kaynak yokluğu burada ayrışmıyor; amaç "simetri kırıldı ama tohum yine yok" demek olurdu ve bu, tadpole'un varlığıyla çelişir. |
| `CONDITIONAL_ON_Cf` | **SEÇİLDİ.** Mekanizma kesin (tadpole = `⟨O_SM⟩/Λ`), belirsiz olan yalnızca katsayının değeridir. |
| `REQUIRES_MODEL_SPECIFICATION` | **Reddedildi (kısmen).** Model spesifikasyonu eksikliği doğrudur (M2) ama mekanizma tam olarak belirlidir; bu nedenle ana etiket koşulluluk, alt kayıt ise M2 eksikleridir. |
| `RETRACTED` | **Reddedildi.** O4.6'nın denetlediği `L_PTUM^(0)` skaler sektöründe sonuç doğrudur ve metin `ψ = 0` çözümünün geçerliliğini zaten "SM kaynağı ihmal edilirse" koşuluna bağlar (`main.tex:719–720`). |

---

## 2. Kapsam düzeltmesi (O4.6 iddiasına dokunmadan)

| Öğe | İçerik |
|---|---|
| O4.6 iddiası | `O46-L07`: "ψ = 0 … tam klasik dinamiğin DEĞİŞMEZ ALTUZAYIDIR" |
| İncelenmiş ifade | "ψ = 0, `L_PTUM^(0)` skaler sektörünün tam klasik dinamiğinde, `⟨O_SM⟩` ihmal edildiğinde (veya `C_f = 0` iken) DEĞİŞMEZ ALTUZAYIDIR." |
| O4.6 paketi değiştirildi mi? | **Hayır** (salt-okunur) |
| Nerede kayıtlı? | `O47_CLAIM_LEDGER.json → O47-L12` |

Bu düzeltme, O4.6'nın 25 iddiasından hiçbirini silmez; yalnızca "hangi eylem için" sorusuna açık yanıt ekler.

---

## 3. Durum bazlı karar

| Durum | O4.6 kararı | Bu paketin etiketi |
|---|---|---|
| M0 (operatör yok / `C_f = 0`) | Geçerli | `CONFIRMED_NOT_ADMISSIBLE` |
| M1 (operatör etkin, `⟨O_SM⟩ ≠ 0`) | Skaler sektör için geçerli, tam EFT için değil | `CONDITIONAL_ON_Cf` |
| M2 (katsayı belirsiz — yazılı durum) | Karar verilemez | `REQUIRES_MODEL_SPECIFICATION` |

Birleşik hüküm: **`CONDITIONAL_ON_Cf`** (tek etiket; alt durumlar yukarıdaki tabloda).

---

## 4. Kararı değiştirecek üç gelişme

| # | Gelişme | Sonuç |
|---|---|---|
| W-1 | `C_f = 0` olduğunun gösterilmesi | M0 → `CONFIRMED_NOT_ADMISSIBLE` (kesin) |
| W-2 | `C_f ≠ 0` ve `⟨O_SM⟩ ≠ 0` değerlerinin verilmesi | M1 → ψ tohumu **vardır**; O4.6'nın değişmez-altuzay iddiası o durum için **geçersiz** |
| W-3 | İlgili devirde elektrozayıf simetrik fazın (`⟨H⟩ = 0`) gösterilmesi | kaynak ağaç düzeyinde sıfır → M0'a döner |

Bu üç gelişmenin hiçbiri mevcut metinde yoktur; bu nedenle **kesin** hüküm verilmez.

---

## 5. S1 önkoşulunun durumu

S1 hâlâ **başlatılamaz**:

- M0'da kaynak yoktur (tohum üretimi yok).
- M1'de kaynak katsayıya bağlıdır ve katsayı verilmemiştir.
- M2'de karar verilemez.

Dolayısıyla O4.6'nın `SUSPENDED_PENDING_PREREQUISITE` durumu **değişmez**. Bu rapor S1'i doğrulanmış bir devam yolu olarak **sunmaz**.

---

## 6. Bu değerlendirmenin üretmediği iddialar

- "ψ üretilemez" biçiminde bir **olanaksızlık** iddiası yoktur.
- `C_f` için **hiçbir değer varsayılmamıştır**.
- Tadpole'un **büyüklüğü veya işareti** hesaplanmamıştır (sayı üretilmemiştir).
- Yeni fiziksel parametre, kaynak terimi veya katsayı **eklenmemiştir**.
- Gate 5/6/9 hâlâ **NOT MET**, Gate 8 **PARTIAL**, Stage-5 **CLOSED**, P01 **NOT STARTED** (v1.0 dondurulmuş, v1.1 açılmamıştır).

---

## Kapanış bloğu

**Tamamlananlar**
- O4.6 kararı tek etiketle (`CONDITIONAL_ON_Cf`) yeniden değerlendirildi; diğer dört etiketin neden reddedildiği yazıldı.
- Kapsam düzeltmesi O4.6 paketine dokunmadan O4.7 defterine kaydedildi (`O47-L12`).
- Üç durum için ayrı etiket ve üç "kararı değiştirecek gelişme" tanımlandı.

**Kalanlar**
- `C_f`, `Λ`, `⟨O_SM⟩` değerleri (5 `MISSING_INPUT`); bunlar gelmeden M1 değerlendirilemez.

**Z₂ simetrisi kararı**
- Etkin operatörde kırılmış; yazılı durumda belirsiz (M2).

**ψ = 0 değişmezliği kararı**
- M0: korunur · M1: kaybolur · M2: belirsiz. Bu paketin birleşik ifadesi: *koşullu değişmezlik*.

**O4.6 kararının durumu**
- `CONDITIONAL_ON_Cf`; M0'da geçerli, M1'de askıda, M2'de hükümsüz. `SUSPENDED_PENDING_PREREQUISITE` değişmedi.

**CI test kapsamı**
- O4.6'nın 67 testi için kanıt düzeyi: toplama/geçme **dolaylı**, sayım **kanıtlanmadı** (bkz. `CI_TEST_KAPSAM_DENETIMI_O47.md`).

**Sonraki bilimsel araştırma sorusu**
- `Q47-CF-PROVENANCE`.

**Mühendislik/nümerik doğrulama olgunluğu: %89.5** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu puanı değildir.
