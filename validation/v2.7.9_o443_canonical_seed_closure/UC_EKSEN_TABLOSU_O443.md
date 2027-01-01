# O4.4.3 — 21 Satırın Üç Eksende Yeniden Sunumu

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure` · **Yeni hesap yok**: bütün girdiler
`raw/readonly_input/` altındaki salt-okunur kopyalardan okunur.

---

## 1. Neden üç eksen?

O4.4.1 ve O4.4.2 tek bir "geçerli/geçersiz" etiketi üretti. Bu etiket **üç ayrı soruyu**
tek bir hücreye sıkıştırıyordu:

| Eksen | Soru | Bağımsızlık |
|---|---|---|
| **A** — arka plan geçerliliği | Φ arka planı ve tohum fiziksel olarak kullanılabilir mi? | O4.4.2 birleşik kararı (salt-okunur) |
| **B** — doğrusal pertürbasyon | ψ denklemi `ψ_min`'a kadar kanıtlanabilir biçimde büyüyor mu? | **A'dan bağımsız** (Sturm/Grönwall) |
| **C** — enerji aktarımı | Net enerji aktarımı işaret/büyüklük olarak ne yapıyor? | A geçersizse **tanımsız** |

Eksenler arası etiket **taşınmaz**: A = INVALID olan bir satır B ekseninde GROWTH olabilir
(matematik doğrudur, fizik geçersizdir).

## 2. Yöntem

- **A**: `O442_BACKREACTION.per_row[].combined_verdict` → VALID / INVALID / UNRESOLVED
  (13 INVALID, 8 VALID).
- **B**: `G_lower_sturm ≥ gereksinim + G_nl` ⇒ GROWTH; `G_upper < gereksinim` ⇒ NO_GROWTH
  (büyüme **kanıtlanarak yok**); arada kalan ⇒ UNRESOLVED.
- **C**: `Q > 0` oranı `(0,1)` aralığında ise SIGN_CHANGING; tek işaretli ise eşik
  `|R_Q| < 0.01` ile NEGLIGIBLE / POSITIVE / NEGATIVE.
  A = INVALID ise C = UNRESOLVED (fiziksel aktarım tanımsız).

## 3. Tablo

| # | V₀ | m_ψ | A (arka plan) | B (doğrusal) | C (enerji) | G_alt | G_üst | gereksinim | Q>0 oranı |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 1e+61 | 1e+11 | VALID | GROWTH | SIGN_CHANGING | 58.0 | 137.0 | 2.142 | 0.496 |
| 1 | 1e+61 | 1e+11 | VALID | GROWTH | SIGN_CHANGING | 58.0 | 137.0 | 0.991 | 0.496 |
| 2 | 1e+61 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 58.0 | 137.0 | — | 0.496 |
| 3 | 1e+63 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 61.1 | 136.6 | — | 0.499 |
| 4 | 1e+63 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 61.1 | 136.6 | — | 0.499 |
| 5 | 1e+63 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 61.1 | 136.6 | — | 0.499 |
| 6 | 1e+63 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 15.1 | 137.1 | 4.445 | 0.469 |
| 7 | 1e+63 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 15.1 | 137.1 | 3.293 | 0.469 |
| 8 | 1e+63 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 15.1 | 137.1 | 2.142 | 0.469 |
| 9 | 1e+64 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 76.0 | 136.5 | — | 0.498 |
| 10 | 1e+64 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 76.0 | 136.5 | — | 0.498 |
| 11 | 1e+64 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 76.0 | 136.5 | — | 0.498 |
| 12 | 1e+64 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 31.1 | 137.3 | 3.293 | 0.488 |
| 13 | 1e+64 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 31.1 | 137.3 | 2.142 | 0.488 |
| 14 | 1e+64 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 31.1 | 137.3 | 0.991 | 0.488 |
| 15 | 1e+55 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.0 | 18.260 | 0.000 |
| 16 | 1e+55 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.0 | 17.109 | 0.000 |
| 17 | 1e+55 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.0 | 15.958 | 0.000 |
| 18 | 1e+58 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.5 | 14.806 | 0.000 |
| 19 | 1e+58 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.5 | 13.655 | 0.000 |
| 20 | 1e+58 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.5 | 12.504 | 0.000 |

## 4. Sayımlar

| Eksen | Dağılım |
|---|---|
| A | VALID **8**, INVALID **13**, UNRESOLVED 0 |
| B | GROWTH **15**, NO_GROWTH **6**, UNRESOLVED 0 |
| C | SIGN_CHANGING **8**, UNRESOLVED **13**, diğer 0 |

### Çapraz tablo A × B

| Hücre | Sayı |
|---|---|
| A=INVALID · B=GROWTH | 7 |
| A=INVALID · B=NO_GROWTH | 6 |
| A=VALID · B=GROWTH | 8 |

### Çapraz tablo A × C

| Hücre | Sayı |
|---|---|
| A=INVALID · C=UNRESOLVED | 13 |
| A=VALID · C=SIGN_CHANGING | 8 |

## 5. Okuma

1. **A = VALID ∩ B = GROWTH = {0, 1, 6, 7, 8, 12, 13, 14}** — O4.4.1'in `RESOLVED_GROWTH`
   kümesiyle birebir aynı. 8 satır.
2. 7 satır (2, 3, 4, 5, 9, 10, 11) **A = INVALID ama B = GROWTH**: tohumları kuantum tabanının
   altında olduğu için gereksinim tanımsız, buna karşın Sturm alt sınırı `G_nl`'i aşıyor.
   Matematiksel büyüme vardır, fiziksel yorumu yoktur.
3. 6 satır (15–20) **A = INVALID, B = NO_GROWTH**: Grönwall üst sınırı gereksinimin altında
   kaldığı için büyüme *kanıtlanarak* yoktur. Bu satırlarda `G_alt` tanımsızdır
   (`requirement = −∞`), tabloda "—" ile gösterilmiştir.
4. **C ekseni incedir**: 8 geçerli satırın tamamı SIGN_CHANGING; tek işaretli, yakınsamış bir
   net aktarım yoktur. Enerji ekseninde sağlam olan tek yapı **işaret yapısıdır**
   (`sign Q = sign(Φ Φ̇)`).

## 6. Kanonik φ tohumu A eksenini değiştirir mi?

**Hayır** (`axis_A_survives_canonical_seed = True`).

A ekseninin iki bileşeni vardır: (i) tohum enerjisi oranı `β = ρ_ψ0/ρ_Φ0 < 1`,
(ii) tohum kuantum tabanının üstünde. Kanonik φ tohumu yalnızca (i)'yi etkiler:
`β_rest` ile `β_canonical` aynı taraftadır (8 satırda ≪ 1, 15–20'de ≫ 1), dolayısıyla
sınıflandırma değişmez. (ii) ψ tarafının büyüklüğüne bağlıdır, φ tohumundan bağımsızdır.

## 7. Etiketler

- A ekseni: `NUMERICALLY_REPRODUCED` (salt-okunur devir)
- B ekseni: `ANALYTICALLY_DERIVED` (Sturm/Grönwall, O4.4/O4.4.1'de kanıtlanmış)
- C ekseni: `CONDITIONALLY_SUPPORTED` (yalnızca işaret yapısı)

**Bu tablo yeni bir fiziksel sonuç üretmez; mevcut kanıtı üç ayrı eksende yeniden düzenler.**
