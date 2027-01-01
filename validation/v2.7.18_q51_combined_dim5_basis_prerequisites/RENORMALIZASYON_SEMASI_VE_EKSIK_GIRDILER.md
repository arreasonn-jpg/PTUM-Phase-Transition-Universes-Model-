# Renormalizasyon Şeması ve Eksik Girdiler

**Paket:** `validation/v2.7.18_q51_combined_dim5_basis_prerequisites/`
**Karar:** `COMBINED_BASIS_PARTIAL` · **Tam belirtilmiş girdi: 0 / 14**

---

## 1. Araştırma sorusu

Kanonik metin düzenleyici, şema, ölçek, gauge sabitleri, Yukawa/flavour matrisleri, alan
renormalizasyon sabitleri, operatör karışım matrisi, EOM/redundant operatör işlemi, evanescent
gereksinimi, `γ_5` şeması ve Wilson başlangıç koşulları hakkında **ne söylüyor**? Eksik olan tam
olarak hangileri?

## 2. Kullanılan kaynaklar

| Satır | İçerik | Kapsam |
|---|---|---|
| 318–320 | Coleman–Weinberg: `μ_R` renormalizasyon ölçeği, `c_i` şema-bağımlı sabit, `c_i = 3/2` MS-bar | **skaler etkin potansiyel** |
| 337–341 | `μ_R ~ E_th` seçimi; `c_i = 3/2` MS-bar | **skaler etkin potansiyel** |
| 5532–5543 | `d=4−ε` düzenleyici, skaler kütle kutbu ve karşıterimi (`−a_2/(16π²ε)`), "no renormalization scale or MS-bar finite constant is inserted" | **ısı çekirdeği tek-ilmek** |
| 5853–5857 | "one-loop MS-bar beta-function oracle **for the polynomial scalar control model only**"; "No EFT cutoff, renormalized boundary values, finite matching conditions, SM/gauge/fermion loops … **selected here**" | **skaler kontrol modeli** |
| 2157, 2184–2186 | `C_f` "dimensionless flavour matrices"; texture'lar **unspecified** | **dim-5 fermiyonik** |
| 2256–2260 | `Y_f` 3×3 karmaşık | **Yukawa** |
| 2250–2253, 356–358 | `μ_H²>0`, `λ_H>0`, `m_ψ`, `λ_ψ` (işaret/sembol) | **potansiyeller** |

**Yokluk taraması (0):** `anomalous dimension`, `evanescent`, `NDR`, `Feynman gauge`, `gauge-fixing`,
`gauge fixing`, `Z_{ij}`, `mixing matrix`, `operator mixing`, `naive dimensional`, `running coupling`,
`four-fermion`, `flavour mixing matrix`, `C_d^†`.

## 3. Matematiksel yöntem

14 kalemlik matris; her kalem üç durumdan biriyle işaretlendi:

- `SPECIFIED` — tam tanımlı,
- `PARTIALLY_SPECIFIED` — sözcük/yapı var ama **dim-5 operatör karışımını kapsamıyor**,
- `NOT_SPECIFIED` — metinde yok.

## 4. Sonuçlar

| # | Kalem | Durum | Kaynak | Sonuç |
|---|---|---|---|---|
| S01 | düzenleyici | **PARTIAL** | 5532 | `d=4−ε` yalnızca skaler ısı çekirdeği için |
| S02 | şema (MS/MS-bar) | **PARTIAL** | 320, 341, 5543, 5857 | yalnızca CW ve skaler beta oracle |
| S03 | ölçek `μ` | **PARTIAL** | 338 | `μ_R ~ E_th`, yalnızca CW logaritmaları |
| S04 | gauge sabitleri | NOT | — | `gauge-fixing` hiç geçmiyor |
| S05 | `Y_f` | **PARTIAL** | 2256–2260 | 3×3 karmaşık, **değerler yok** |
| S06 | `C_f` | NOT | 2157, 2184–2186 | boyut, texture, değer **yok** |
| S07 | Higgs potansiyeli | **PARTIAL** | 2250–2253 | işaretler var, sayı yok |
| S08 | `ψ` potansiyeli | **PARTIAL** | 356–358 | sembolik |
| S09 | alan `Z`'leri | NOT | — | `Z_H, Z_ψ, Z_f, Z_A` yok |
| S10 | operatör karışım `Z_ij` | NOT | — | Q49 sembolik; eleman yok |
| S11 | EOM / redundant operatör | NOT | — | taban seçilmemiş |
| S12 | evanescent | NOT | — | tanım yok |
| S13 | `γ_5` şeması | NOT | 2160–2173 | `γ_5` geçiyor, **NDR/HV yok** |
| S14 | Wilson başlangıç koşulu | NOT | 2154–2155 | `Λ` değeri ve sınır koşulu yok |

**Özet:** `SPECIFIED = 0`, `PARTIALLY_SPECIFIED = 6`, `NOT_SPECIFIED = 8`.

### 4.1 Kritik nüans

Metin MS-bar ve `d=4−ε` **içerir**; bu, "hiç şema yok" demek **değildir**. Ancak:

1. bunlar **skaler** etkin potansiyel ve ısı çekirdeği bağlamındadır;
2. `main.tex:5543` açıkça "no renormalization scale or MS-bar finite constant is inserted" der;
3. `main.tex:5857` kendi EFT girdilerinin **seçilmediğini** beyan eder.

Dolayısıyla dim-5 operatör karışımı için şema **seçilmemiştir** — Q48 `RENORMALIZATION_INCOMPLETE`
kararının doğrudan kaynağı budur.

## 5. Doğrulama

| Kontrol | Sonuç |
|---|---|
| N16 14 kalem, tam belirtilen 0 | ✓ |
| N19 şema sözcüğü skaler sektörle sınırlı | ✓ |
| Yokluk taraması 14 kalem, hepsi 0 | ✓ |
| N13–N14 konvansiyon matematiği | ✓ |

> Bu tablo **girdi envanteridir**; hiçbir sayısal değer üretmez veya varsaymaz.

## 6. Fiziksel yorum

- Bir EFT'de operatör karışımı, şema ve ölçek seçilmeden **tanımsızdır**: anormal boyut matrisi
  şemaya bağlıdır (özellikle `γ_5` ve evanescent sektöründe). Metnin kendi beyanı (5857) bu seçimin
  yapılmadığını söylüyor.
- Skaler sektörde MS-bar kullanılması, dim-5 operatör sektörüne **taşınamaz**: farklı nesneler
  (etkin potansiyel kutbu vs bileşik operatör karışımı).
- `Λ`'nın sabit mi aktığı (S14) belirsiz: bu, Wilson katsayısı RG akışının tanımını doğrudan etkiler.
- Hiçbir eksik girdi **varsayımla doldurulmadı**.

## 7. Sınırlamalar

1. Metnin başka bölümlerinde şema sözcüğü geçebilir; tarama `main.tex` üzerinde yapıldı.
2. `PARTIALLY_SPECIFIED` etiketi kapsam yargısı içerir (skaler ≠ operatör karışımı).
3. `Z` matrisi ve anormal boyut için hiçbir sembolik eleman üretilmedi.
4. Evanescent/`γ_5` seçimi Q52'ye bırakıldı.

## 8. Karar

**Eksik girdi matrisi: 14 kalem, tam belirtilen 0.** Q48 kararı **korunur**; Q51 onu değiştirmez,
yalnızca **kaynağını** belgeler. Ana karar: **`COMBINED_BASIS_PARTIAL`**.

## 9. Sonraki araştırma sorusu

`Q52-EVANESCENT-BASIS` — evanescent operatör tabanı ve `γ_5` şeması seçilmeden CP-odd (dual) sektörde
anormal boyut tanımlanabilir mi?

---

## Tamamlananlar

- 14 kalemlik eksik girdi matrisi makine-okunur biçimde kuruldu.
- Şema sözcüğünün **skaler sektörle sınırlı** olduğu üç satırla kanıtlandı (320, 5543, 5857).
- 14 kalemlik yokluk taraması (anormal boyut, evanescent, `Z_ij`, karışım matrisi…) yapıldı; hepsi 0.
- Hiçbir eksik girdi varsayımla doldurulmadı.

## Kalanlar

- `Z` elemanları, anormal boyut, `β` fonksiyonları.
- Evanescent ve `γ_5` şeması.
- `Λ` ölçek akışı kararı.

## Bilimsel karar

Şema dim-5 operatör karışımı için **seçilmemiştir**; Q48 kararı korunur. Karar:
**`COMBINED_BASIS_PARTIAL`**.

## Mühendislik/nümerik olgunluk (%)

**%93.0** (mühendislik/sembolik düzey).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q52 için önerilen araştırma sorusu

`Q52-EVANESCENT-BASIS` (ertelenen: `Q52-CROSS-BLOCK-DIAGRAM-PROOF`, `Q52-DIM7-COMPLETION`).
