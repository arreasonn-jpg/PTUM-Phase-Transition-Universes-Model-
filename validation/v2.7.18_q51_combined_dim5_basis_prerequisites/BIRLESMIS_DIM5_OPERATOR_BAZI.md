# Birleşmiş Boyut-5 Operatör Bazı (Fermiyonik ⊕ Bosonik)

**Paket:** `validation/v2.7.18_q51_combined_dim5_basis_prerequisites/`
**Karar:** `COMBINED_BASIS_PARTIAL` · **Birleşmiş baz:** **İLAN EDİLMEDİ**

---

## 1. Araştırma sorusu

Fermiyonik ve bosonik dim-5 operatörleri **aynı kanonik boyut** altında birleştirildiğinde ortak uzay
nedir; altı ayrım (ham / gauge-invariant / IBP / EOM / fiziksel bağımsız / genişletilmiş) nasıl korunur
ve Q49'un 27'si Q50.1'in 9'u ile toplanabilir mi?

## 2. Kullanılan kaynaklar

- **main.tex 2149–2155**: `O_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.`,
  `L_ψSM^(5) = −(ψ/Λ) O_SM`.
- **main.tex 2157**: `C_{u,d,e}` — "dimensionless flavour matrices"; **boyut yazılmamış**.
- **main.tex 2181–2184**: dim-5 fermiyon operatörü `ψ`'de **tek** (kanonik ifade).
- **main.tex 2184–2186**: flavour matrisleri ve mixing kısıtları **belirtilmemiş**.
- **main.tex 2256–2260**: `Y_{u,d,e}` "dimensionless complex **3×3**" (yalnızca `Y` için).
- **main.tex 2356**: `[C_f]=[Y_f]=0`; "dimension-five EFT interaction".
- **Q50.1** `Q50_1_OPERATOR_SPACE.json` / `Q50_1_REDUCTION.json`: 9 elemanlı bosonik baz (aynen devralındı).
- **Q49** `Q49_OPERATOR_BASIS.json`: 3 tür × 9 = 27 karmasık giriş (flavour-düzeyi yapısal sayım).

## 3. Matematiksel yöntem

### 3.1 Fermiyonik blok (A)

| Tür | Operatör | SU(3) | SU(2) | Y toplamı | Boyut |
|---|---|---|---|---|---|
| `F_d` | `(ψ/Λ) Q̄_L C_d H d_R` | `3̄×3→1` | `2×2→1` (ε) | `−1/6+1/2−1/3 = 0` | 5 |
| `F_u` | `(ψ/Λ) Q̄_L C_u H̃ u_R` | `3̄×3→1` | `2×2→1` (ε) | `−1/6−1/2+2/3 = 0` | 5 |
| `F_e` | `(ψ/Λ) L̄_L C_e H e_R` | `1×1→1` | `2×2→1` (ε) | `+1/2+1/2−1 = 0` | 5 |

Her tür tek başına Hermitik **değildir**; h.c. ile birlikte Hermitik olur (Q49 ile aynı yapı).

### 3.2 Bosonik blok (B) — Q50.1'den aynen

`ψ(H†H)²`, `ψG²`, `ψGG̃`, `ψW²`, `ψWW̃`, `ψB²`, `ψBB̃`, `ψ³H†H`, `ψ⁵` → **9**.

### 3.3 Kapanış merdiveni (altı seviye korunur)

| Seviye | Ad | Fermiyonik | Bosonik | Birleşik |
|---|---|---|---|---|
| L0 | ham aday | 27 (koşullu) | 13 | 40 |
| L1 | gauge-invariant | 27 | 13 (2 geçersiz: `X1`,`X2`) | 40 |
| L2 | IBP-indirgenmiş | 27 (**0 adım**) | 12 | 39 |
| L3 | EOM-indirgenmiş | 27 (**0 adım**) | 9 | 36 |
| L4 | fiziksel bağımsız | **≤ 27** | 9 | **9 + (≤27)** |
| L5 | genişletilmiş (renorm.) | **tanımsız** | **tanımsız** | **tanımsız** |

**Neden fermiyonik tarafta IBP/EOM adımı yok?**
- IBP: operatörler **türev içermez** → yüzey terimi yok.
- EOM: `ψ`-giydirilmiş Yukawa hareket denklemiyle başka bir **dim-5** operatöre dönüşmez (dönüşüm
  ancak boyut ≥ 6 yapılar üzerinden olurdu). Ayrıntı: `FERMIYONIK_BOSONIK_KARISIM_DENETIMI.md`.

**Neden L4 kesin sayı değil?** Flavour rotasyonlarıyla (`C_f`'nin `Y_f` ile hizalanması) bazı girişler
elenebilir; ancak `Y_f`, `C_f` texture'ları metinde **belirtilmemiştir** (2184–2186). Doğru ifade
`≤ 27`'dir.

### 3.4 Neden 36 ilan edilmiyor?

1. **Koşullu sayım:** `C_f` için 3×3 boyutu metinde yazılmamıştır.
2. **Fiziksel bağımsızlık kanıtlanmadı:** flavour indirgemesi yapılamadı.
3. **L5 tanımsız:** evanescent operatörler, `γ_5` şeması, redundant taban, boyut-3 `ψH†H`.
4. **C kümesi kapsam dışı:** dim-7, diğer PTUM skalerleri, 4-fermiyon — ve **karar duyarlı**.

`9 + 27 = 36` **aritmetik olarak doğru**, **baz olarak ilan edilemez**. Paket bunu açıkça reddeder
(`combined_declared = null`).

### 3.5 Vev indirgemesi (dikey, ayrı seviye)

EWSB sonrası `ψO_SM → ψf̄(y^S + i y^Pγ_5)f` (2160–2173): boyut 5 → 4, 3 tür × 2 bileşen = **6 dim-4
yapı**. Bu, merdivenin *altına* inen ayrı bir indirgemedir ve dim-5 blokla **karışabilir**
(aynı harici alan içeriği) — bir-ilmek ön koşulu olarak kayıtlıdır, **hesaplanmadı**.

## 4. Sonuçlar

| Kalem | Değer | Durum |
|---|---|---|
| Fermiyonik tür | 3 (`F_d`, `F_u`, `F_e`) | kanonik (2149–2155) |
| Fermiyonik karmasık giriş | 27 | **KOŞULLU** |
| Fermiyonik gerçek parametre | 54 | koşullu |
| Bosonik operatör | 9 | Q50.1'den aynen |
| Naif toplam | 36 | **İLAN EDİLMEDİ** |
| Genişletilmiş uzay (L5) | — | **tanımsız** |
| Çapraz blok karışımı | 0 mümkün çift | yasak (R7) |

**Ortak kanonik boyut:** iki blok da **tam olarak 5** (N0). Fermiyonik tarafta `ψ` bir kez, türev yok;
bosonik tarafta Q50.1'in 9'u.

**Çapraz blok:** `Z = Z_ferm(≤27×≤27) ⊕ Z_bos(9×9)`, çapraz blok **0**.

## 5. Doğrulama

| Kontrol | Sonuç |
|---|---|
| N0 boyut 5 (12 yapı) | ✓ |
| N1 hiperyük 0 (`F_d`: `5.6e-17`) | ✓ |
| N9 27 karmasık / 54 gerçek, koşullu | ✓ |
| N10 IBP 0 / 12 | ✓ |
| N15 birleşmiş baz ilan edilmedi | ✓ |
| N18 bosonik blok Q50.1 ile birebir | ✓ |

> Boyut ve sayım kontrolleri **sembolik**tir; operatörlerin doğada gerçekleştiğini kanıtlamaz.

## 6. Fiziksel yorum

- Fermiyonik blok, `ψ`'nin SM fermiyonlarına **Yukawa-benzeri** tek-`ψ` çiftleşmesidir; EWSB sonrası
  `ψf̄f` ve `ψf̄iγ_5f` olarak görünür — yani **skaler ve pseudoskalar** kanallar.
- Bosonik blok, `ψ`'nin Higgs portalı + gauge çifti üretimi + çoklu-`ψ` etkileşimleridir.
- İki blok fiziksel olarak tamamen farklı süreçlere karşılık gelir (fermiyonik: bozunma/saçılma;
  bosonik: bozon üretimi) — bu, R7'nin fiziksel sezgisel karşılığıdır.
- Hiçbir katsayı atanmadı; hangi operatörün etkin olduğu **bilinmiyor**.

## 7. Sınırlamalar

1. `C_f` boyutu metinde yok → 27 **koşullu**.
2. Flavour indirgemesi yapılamadı → L4 `≤ 27`.
3. L5 tanımsız.
4. C kümesi kapsam dışı ve karar duyarlı.
5. Vev indirgemesi kayıtlı ama **hesaplanmadı**.

## 8. Karar

**Birleşmiş baz kapalı değildir → `COMBINED_BASIS_PARTIAL`.** Blok-köşegen yapı doğrudur; sayı
**ilan edilmemiştir**; `36` reddedilmiştir.

## 9. Sonraki araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` — L4'ün kesinleştirilmesi için hangi flavour girdileri gereklidir ve
vev-indirgenmiş dim-4 sektörle karışım bazı nasıl genişletir?

---

## Tamamlananlar

- Fermiyonik (3 tür) ve bosonik (9) envanterler aynı kanonik boyut altında birleştirildi.
- Altı seviyeli kapanış merdiveni sayılarla kuruldu (40 → 40 → 39 → 36 → 9+(≤27) → tanımsız).
- `36`'nın neden ilan edilemeyeceği dört gerekçeyle kaydedildi.
- Vev indirgemesi ayrı bir dikey seviye olarak kaydedildi (6 dim-4 yapı).

## Kalanlar

- `C_f` boyutu/texture'ı ve flavour indirgemesi.
- L5 genişletilmiş uzay tanımı.
- C kümesinin kapsama alınması (dim-7, diğer skalerler).

## Bilimsel karar

Ortak dim-5 uzay: **9 (bosonik) ⊕ ≤27 (fermiyonik, koşullu)**; birleşmiş baz **ilan edilmedi**;
`36` reddedildi. Karar: **`COMBINED_BASIS_PARTIAL`**.

## Mühendislik/nümerik olgunluk (%)

**%93.0** (yalnızca mühendislik/sembolik düzey).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q52 için önerilen araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` (ertelenen: `Q52-EVANESCENT-BASIS`, `Q52-DIM7-COMPLETION`,
`Q52-OTHER-SCALAR-COMBINED-BASIS`).
