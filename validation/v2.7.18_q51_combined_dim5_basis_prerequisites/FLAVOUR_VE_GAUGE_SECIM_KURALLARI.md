# Flavour, Gauge ve Seçim Kuralları

**Paket:** `validation/v2.7.18_q51_combined_dim5_basis_prerequisites/`
**Karar:** `COMBINED_BASIS_PARTIAL` · **Fermiyonik sayım:** KOŞULLU (27 / 54)

---

## 1. Araştırma sorusu

Fermiyonik blokta flavour yapısı **gerçekten kaç bağımsız operatör** üretir? Üç nesil ve 3×3 matris
varsayımı kanonik kaynakla **doğrulanabilir mi**? Gauge seçim kuralları (temsil, hiperyük, teklicik)
hangi çiftleri eler?

## 2. Kullanılan kaynaklar

- **main.tex 2196** — "three fermion generations, and no right-handed neutrino".
- **main.tex 2201–2206** — fermiyon temsilleri (`Q_L`, `u_R`, `d_R`, `L_L`, `e_R`, `H`).
- **main.tex 2157** — `C_{u,d,e}`: "dimensionless flavour matrices" — **boyut yazılmamış**.
- **main.tex 2256–2260** — `Y_{u,d,e}`: "dimensionless complex **3×3**" — yalnızca `Y` için.
- **main.tex 2159–2160** — `C_{f,ii}=c^S_{fi}+i c^P_{fi}` (tek-flavour kütle tabanı, **köşegen** varsayımı).
- **main.tex 2184–2186** — "flavour matrices and their mixing constraints are **unspecified**".
- **Q49** `Q49_OPERATOR_BASIS.json` — `flavour_counting`: 3 tür × 9 = 27, "C matrisinin boyutu metinde
  YAZILMAMIŞTIR".

## 3. Matematiksel yöntem

### 3.1 Gauge seçim kuralları (temsil düzeyi)

| Kural | Uygulama | Sonuç |
|---|---|---|
| SU(3) tekil | `3̄ × 3 → 1` (δ_ij) `F_d`, `F_u`; `1 × 1 → 1` `F_e` | geçer |
| SU(2) tekil | `2 × 2 → 1` (ε_{αβ}) her üç türde | geçer |
| U(1)_Y nötr | `F_d`: `−1/6+1/2−1/3`; `F_u`: `−1/6−1/2+2/3`; `F_e`: `+1/2+1/2−1` | hepsi `0` |
| Lorentz skaler | `f̄ … f`, `H` skaler | geçer |
| Kiralite | sol-elli × sağ-elli (H ile korunur) | geçer |

### 3.2 Flavour sayımı — koşullu

| Soru | Kaynak | Durum |
|---|---|---|
| Nesil sayısı 3 mü? | 2196 | **evet (kanonik)** |
| `Y_f` 3×3 karmaşık mı? | 2256–2260 | **evet (kanonik)** |
| `C_f` 3×3 mü? | 2157 | **belirtilmemiş** (yalnızca "flavour matrices") |
| Texture seçilmiş mi? | 2184–2186 | **hayır** (açıkça "unspecified") |
| `c^S`/`c^P` köşegen mi? | 2159–2160 | yalnızca **tek-flavour kütle tabanında** varsayım |

**Sayım:** 3 tür × 9 karmaşık giriş = **27 karmaşık** = **54 gerçek** parametre.
**Durum:** `CONDITIONAL_FLAVOUR` — `C_f` için 3×3 yapısı, `Y_f`'nin 3×3 olmasına dayanan **yapısal bir
benzetmedir**, kanonik bir ifade **değildir**.

### 3.3 Neden flavour indirgemesi yapılamıyor?

`C_f` matrisleri, `Y_f` ile aynı indeks yapısını paylaşır; `Y_f` tabanında yapılan dönüşümlerle `C_f`'nin
bazı girişleri yeniden parametrelenebilir. Ancak bu, **`Y_f` texture'ının bilinmesini** gerektirir.
Metin bunu vermediği için (2184–2186) indirgeme **yapılamaz** → fiziksel bağımsız sayı yalnızca
**≤ 27** olarak ifade edilebilir.

## 4. Sonuçlar

| Kalem | Değer | Etiket |
|---|---|---|
| Fermiyonik tür | 3 | kanonik |
| Karmaşık flavour girişi | 27 | **koşullu** |
| Gerçek parametre | 54 | koşullu |
| Fiziksel bağımsız üst sınır | **≤ 27** | indirgeme yapılamadı |
| Gauge seçim kuralıyla elenen | 0 (üç tür de singlet) | — |
| Hiperyük ihlali | 0 | — |

**Gauge seçim kuralları fermiyonik blokta hiçbir türü elemez**: üçü de `SU(3)×SU(2)×U(1)` singletidir
(`3̄×3`, `2×2→1`, `Y=0`). Bu, bosonik blokta `ψBW`'nin elenmesinden (Q50.1: `B` `I` indeksi taşımaz)
**yapısal olarak farklıdır**: orada temsil hatası vardı, burada yok.

**Çapraz seçim kuralı:** iki blok arasındaki tek ayırt edici kural **R7** (harici fermiyon bacağı
sayısı `2` vs `0`) — ayrıntı `FERMIYONIK_BOSONIK_KARISIM_DENETIMI.md`.

**Flavour ve blok yapısı ilişkisi:** flavour yapısı **blok içi** karışımı etkiler (D1/D2 diyagramları
`C_f` izlerine duyarlıdır), **bloklar arası** karışımı etkilemez (R7 flavour'dan bağımsızdır). Bu
önemli bir ayrımdır: belirsiz flavour, blok-köşegen sonucunu **zayıflatmaz**.

## 5. Doğrulama

| Kontrol | Sonuç |
|---|---|
| N1 hiperyük toplamı 0 (`F_d`: `5.6e-17`) | ✓ |
| N2 `3̄×3→1`, `1×1→1` | ✓ |
| N3 `2×2→1` (ε) | ✓ |
| N9 27 karmaşık / 54 gerçek, `conditional: true` | ✓ |
| N5 R7 flavour'dan bağımsız | ✓ |

> Sembolik doğrulama; flavour sayısının fiziksel olarak gerçekleştiğini kanıtlamaz.

## 6. Fiziksel yorum

- Üç nesil kanonik bir ifadedir; ancak **`C_f`'nin 3×3 olduğu kanonik değildir**. Bu nedenle 27 sayısı
  "hesaplanmış" değil "koşullu" olarak raporlanır — Q49'un `SYMBOLIC_STRUCTURE_ONLY` kararıyla
  tutarlıdır.
- 54 gerçek parametre, EFT'nin flavour yapısının ne kadar zengin olduğunu gösterir; ölçümle
  sınırlanmadan hiçbir fiziksel çıkarım yapılamaz.
- Gauge seçim kuralları bu blokta **hiçbir şeyi elemez** — yani fermiyonik blok, gauge açısından
  "temiz" bir bloktur; tartışma tamamen flavour ve harici bacak düzeyindedir.

## 7. Sınırlamalar

1. `C_f` boyutu metinde yok → 27 koşullu.
2. Texture'lar bilinmiyor → indirgeme yapılamadı.
3. `c^S`/`c^P` köşegenliği yalnızca tek-flavour kütle tabanında geçerli bir varsayım.
4. Flavour karışım matrisleri (`V_CKM` benzeri) metinde yok.

## 8. Karar

Gauge seçimi: fermiyonik blokta **eleme yok**. Flavour: **27 koşullu / 54 gerçek / ≤ 27 bağımsız üst
sınır**. Bloklar arası ayırt edici: **R7**. Ana karar: **`COMBINED_BASIS_PARTIAL`**.

## 9. Sonraki araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` — flavour indirgemesi için gereken asgari `Y_f`/`C_f` girdi seti nedir
ve bu girdiler blok-içi karışmayı nasıl değiştirir?

---

## Tamamlananlar

- Gauge seçim kuralları üç tür için tek tek uygulandı; hiçbiri elenmedi.
- Flavour sayımı kanonik kaynaklarla karşılaştırıldı: nesil ve `Y_f` kanonik, `C_f` **değil**.
- 27/54 sayıları **koşullu** olarak etiketlendi; fiziksel bağımsız üst sınır `≤ 27` verildi.
- Flavour belirsizliğinin blok-köşegen sonucunu zayıflatmadığı gösterildi.

## Kalanlar

- `C_f` boyutu ve texture'ları.
- Flavour indirgemesi ve `V_CKM` benzeri karışım girdileri.
- Blok-içi karışmanın `C_f` izlerine duyarlılığı (D1/D2).

## Bilimsel karar

Fermiyonik sayım **koşulludur** (27 karmaşık / 54 gerçek); gauge seçimi blokta eleme yapmaz; bloklar
arası tek ayırt edici **R7**'dir. Karar: **`COMBINED_BASIS_PARTIAL`**.

## Mühendislik/nümerik olgunluk (%)

**%93.0** (mühendislik/sembolik düzey).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q52 için önerilen araştırma sorusu

`Q52-CROSS-BLOCK-DIAGRAM-PROOF` (ertelenen: `Q52-OTHER-SCALAR-COMBINED-BASIS`).
