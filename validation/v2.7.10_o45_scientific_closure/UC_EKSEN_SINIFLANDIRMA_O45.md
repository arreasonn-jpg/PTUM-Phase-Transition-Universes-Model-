# O4.5 — 21 Satırın Üç Eksenli Birleşik Değerlendirmesi

**Paket:** `validation/v2.7.10_o45_scientific_closure` · **Kaynak:** O4.4.3 `O443_AXES.json`
(salt-okunur; yeni hesap yok).

---

## 1. Üç eksen ayrı tutulur

| Eksen | Anlamı |
|---|---|
| **A** | Arka plan gecerliligi: Phi arka plani ve psi tohumu fiziksel olarak kullanilabilir mi? Iki bilesen: (i) tohum enerjisi orani beta = rho_psi0/rho_Phi0 < 1, (ii) tohum kuantum tabaninin ustunde. INVALID satirlarda bu kosullardan en az biri saglanmaz. |
| **B** | Dogrusal perturrbasyon: psi denkleminin cozumu psi_min'a kadar KANITLANABILIR bicimde buyuyor mu? Sturm alt siniri gereksinim + G_nl'i asarsa GROWTH; Gronwall ust siniri gereksinimin altinda kalirsa buyume KANITLANARAK yoktur (NO_GROWTH). |
| **C** | Enerji aktarimi: net aktarim isaret/buyukluk olarak ne yapiyor? A ekseni gecersizse fiziksel aktarim TANIMSIZ (UNRESOLVED); gecerliyse Q'nun isaret yapisi okunur. |

Etiket **eksenler arası taşınmaz**. A = INVALID bir satır B ekseninde GROWTH olabilir; bu
matematiksel bir ifadedir, fiziksel bir büyüme değildir.

## 2. Tablo

| # | V₀ | m_ψ | A (arka plan) | B (doğrusal) | C (enerji) | G_alt | G_üst | gereksinim | Q>0 oranı | Yorum |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 1e+61 | 1e+11 | VALID | GROWTH | SIGN_CHANGING | 58.0 | 137.0 | 2.142 | 0.496 | ['fiziksel yorum icin yeterli kanit'] |
| 1 | 1e+61 | 1e+11 | VALID | GROWTH | SIGN_CHANGING | 58.0 | 137.0 | 0.991 | 0.496 | ['fiziksel yorum icin yeterli kanit'] |
| 2 | 1e+61 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 58.0 | 137.0 | — | 0.496 | ['arka plan gecersiz: fiziksel buyume cikarimi YAPILAMAZ'] |
| 3 | 1e+63 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 61.1 | 136.6 | — | 0.499 | ['arka plan gecersiz: fiziksel buyume cikarimi YAPILAMAZ'] |
| 4 | 1e+63 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 61.1 | 136.6 | — | 0.499 | ['arka plan gecersiz: fiziksel buyume cikarimi YAPILAMAZ'] |
| 5 | 1e+63 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 61.1 | 136.6 | — | 0.499 | ['arka plan gecersiz: fiziksel buyume cikarimi YAPILAMAZ'] |
| 6 | 1e+63 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 15.1 | 137.1 | 4.445 | 0.469 | ['fiziksel yorum icin yeterli kanit'] |
| 7 | 1e+63 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 15.1 | 137.1 | 3.293 | 0.469 | ['fiziksel yorum icin yeterli kanit'] |
| 8 | 1e+63 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 15.1 | 137.1 | 2.142 | 0.469 | ['fiziksel yorum icin yeterli kanit'] |
| 9 | 1e+64 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 76.0 | 136.5 | — | 0.498 | ['arka plan gecersiz: fiziksel buyume cikarimi YAPILAMAZ'] |
| 10 | 1e+64 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 76.0 | 136.5 | — | 0.498 | ['arka plan gecersiz: fiziksel buyume cikarimi YAPILAMAZ'] |
| 11 | 1e+64 | 1e+11 | INVALID | GROWTH | UNRESOLVED | 76.0 | 136.5 | — | 0.498 | ['arka plan gecersiz: fiziksel buyume cikarimi YAPILAMAZ'] |
| 12 | 1e+64 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 31.1 | 137.3 | 3.293 | 0.488 | ['fiziksel yorum icin yeterli kanit'] |
| 13 | 1e+64 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 31.1 | 137.3 | 2.142 | 0.488 | ['fiziksel yorum icin yeterli kanit'] |
| 14 | 1e+64 | 1e+13 | VALID | GROWTH | SIGN_CHANGING | 31.1 | 137.3 | 0.991 | 0.488 | ['fiziksel yorum icin yeterli kanit'] |
| 15 | 1e+55 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.0 | 18.260 | 0.000 | ['buyume kanitlanarak yok'] |
| 16 | 1e+55 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.0 | 17.109 | 0.000 | ['buyume kanitlanarak yok'] |
| 17 | 1e+55 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.0 | 15.958 | 0.000 | ['buyume kanitlanarak yok'] |
| 18 | 1e+58 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.5 | 14.806 | 0.000 | ['buyume kanitlanarak yok'] |
| 19 | 1e+58 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.5 | 13.655 | 0.000 | ['buyume kanitlanarak yok'] |
| 20 | 1e+58 | 1e+15 | INVALID | NO_GROWTH | UNRESOLVED | — | 0.5 | 12.504 | 0.000 | ['buyume kanitlanarak yok'] |

## 3. Dağılım (doğrulanmış)

| Eksen | Dağılım |
|---|---|
| A | VALID **8** · INVALID **13** · UNRESOLVED 0 |
| B | GROWTH **15** · NO_GROWTH **6** · UNRESOLVED 0 |
| C | SIGN_CHANGING **8** · UNRESOLVED **13** |

## 4. Bu sınıflandırmanın fiziksel anlamı

### A — arka plan geçerliliği (8 VALID / 13 INVALID)
A geçerliliği iki bileşenlidir: tohum enerjisi oranı `β = ρ_ψ0/ρ_Φ0 < 1` ve tohumun kuantum
tabanının üstünde olması. 13 INVALID satırın nedeni **iki ayrı mekanizmadır**:

- 7 satır (2, 3, 4, 5, 9, 10, 11): `seed_below_quantum_floor` — ψ tohumu kuantum tabanının altında;
- 6 satır (15–20): `waterfall_energy_exceeds_phi_sector_full_depth` — tohum enerjisi Φ sektörünün
  tam derinliğini aşıyor.

Bu iki mekanizma **aynı şey değildir** ve tek bir "geçersiz" başlığı altında toplanamaz.

### B — doğrusal pertürbasyon (15 GROWTH / 6 NO_GROWTH)
B ekseni ψ denkleminin **doğrusal** analizidir:

- 15 satırda Sturm alt sınırı `G_lower ≥ gereksinim + G_nl` koşulunu sağlar → büyüme kanıtlı;
- 6 satırda (15–20) Grönwall üst sınırı gereksinimin **altında** kalır → büyüme *kanıtlanarak yok*.

`NO_GROWTH` bir başarısızlık değil, **kanıtlanmış bir olumsuzluktur** — hattın en sağlam
sonuçlarından biri.

### C — enerji aktarımı (8 SIGN_CHANGING / 13 UNRESOLVED)
C ekseni yalnızca A geçerli olduğunda okunur. 8 geçerli satırın **tamamı** `SIGN_CHANGING`'dir:
`Q`, pencere içinde işaret değiştirir ve net değer iki bölgenin kısmi iptalinden oluşur.
Tek işaretli, yakınsamış bir net aktarım **hiçbir satırda** yoktur.

## 5. İki yasak çıkarım (açıkça)

1. **INVALID arka plan satırlarından fiziksel büyüme çıkarımı yapılmaz.** Satır 2, 3, 4, 5, 9, 10,
   11 B ekseninde GROWTH'tur; ancak A = INVALID olduğu için bu bir *fiziksel* büyüme değildir.
   `A=INVALID ∩ B=GROWTH` = **7 satır** ve bu satırların hiçbiri
   `physically_ready` değildir.
2. **VALID satırlardaki doğrusal büyüme, doğrusal olmayan fiziksel evrimle eşitlenmez.**
   `ψ_min` sonrası evrim `UNRESOLVED`'dür (`O45_NONLINEAR`). Doğrusal büyüme kanıtı, "ψ büyür ve
   fiziksel olarak gözlenebilir hale gelir" demek **değildir**.

## 6. Fiziksel yorum için yeterli kanıt

| Küme | Satırlar |
|---|---|
| A = VALID (arka plan kullanılabilir) | 0, 1, 6, 7, 8, 12, 13, 14 |
| A = VALID ∩ B = GROWTH (fiziksel yorum için gerekli asgari) | **0, 1, 6, 7, 8, 12, 13, 14** |
| B = NO_GROWTH (büyüme kanıtlanarak yok) | 15, 16, 17, 18, 19, 20 |
| A = INVALID ama B = GROWTH (yalnızca matematik) | 2, 3, 4, 5, 9, 10, 11 |

Sekiz satır fiziksel yorum için **asgari** koşulu sağlar; enerji aktarım ekseni bu sekiz satırda
bile yalnızca **işaret yapısı** düzeyinde kanıtlıdır.

## 7. Kurallar

1. INVALID arka plan satirlarindan (2,3,4,5,9,10,11) fiziksel buyume cikarimi YAPILMAZ; B = GROWTH yalnizca dogrusal matematik ifadesidir.
2. VALID satirlardaki dogrusal buyume, dogrusal olmayan fiziksel evrimle ESITLENMEZ; psi_min sonrasi evrim UNRESOLVED'dir (bkz. O45_NONLINEAR).
3. C ekseni A'dan bagimsiz etiket tasimaz: A gecersizse C = UNRESOLVED.

Etiket: `NUMERICALLY_REPRODUCED` (O4.4.3'ün salt-okunur devri; yeni hesap yapılmadı).
