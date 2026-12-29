# O4.5 — Birleşik Kanıt Defteri (45 iddia)

**Paket:** `validation/v2.7.10_o45_scientific_closure`
**Kaynak:** `v2.7.9_o443_canonical_seed_closure/O443_LEDGER.json` (salt-okunur devir;
hiçbir etiket değiştirilmedi, hiçbir geri çekme yeniden etkinleştirilmedi).

---

## 1. Defterin alanları

Her iddia dokuz zorunlu alanı taşır: **ID**, **matematiksel ifade**, **başlangıç koşulu**,
**arka plan dalı**, **kanıt kaynağı**, **bağımsız doğrulama türü**, **geçerlilik alanı**,
**bilimsel durum**, **kalan belirsizlik**. Ek olarak `arm_scope` (hangi kol) alanı taşınır.

## 2. Durum etiketleri

| Etiket | Sayı | Anlamı |
|---|---|---|
| `ANALYTICALLY_DERIVED` | **2** | analitik gerekçeyle çıkarım (tam kanıt değil) |
| `CONDITIONALLY_SUPPORTED` | **2** | yalnızca belirtilen koşullar altında desteklenir |
| `MATHEMATICALLY_PROVEN` | **20** | tam türetim / cebirsel kanıt |
| `NUMERICALLY_REPRODUCED` | **10** | iki bağımsız sayısal yol aynı sonucu verir |
| `RETRACTED` | **8** | geri çekildi; yeniden etkinleştirilmedi |
| `UNRESOLVED` | **3** | açık; kanıt yok |

## 3. Bağımsızlık ölçeği

| Kod | Anlam |
|---|---|
| `IND-1` | bagimsiz sembolik kanit (bu hatta yeniden turetildi) |
| `IND-2` | bagimsiz sayisal yol (farkli yontem/uygulama) |
| `IND-3` | ayni formulun tekrar kodlanmasi (bagimsiz dogrulama SAYILMAZ) |
| `IND-4` | yalnizca onceki paketin sonucuna salt-okunur atif |

`IND-3` (aynı formülün tekrar kodlanması) **bağımsız doğrulama sayılmaz**; defterde bu kod
yalnızca şeffaflık için taşınır.

## 4. Kol dağılımı

| Kol kapsamı | Sayı |
|---|---|
| `BOTH` | 13 |
| `CONTROL` | 15 |
| `DENKLEM_DUZEYI` | 14 |
| `PRIMARY` | 3 |

## 5. Geri çekilmiş iddialar

`O44-L18, O44-L32, O44-L37, O43-L38, O43-L39, O43-L40, O43-L41, O43-L42` — **hiçbiri yeniden etkinleştirilmedi.**
onceki asamada RETRACTED olan iddia yeni kanit olmadan yeniden etkinlestirilmedi; O441-14 -> O44-L32 ve O44-6 -> O44-L18 satirlarinda geri cekme KORUNUR, yerlerine yeni kanitla yeni satirlar (O44-L31, O44-L17) yazildi

## 6. Defter

### MATHEMATICALLY_PROVEN (20)

| ID | Matematiksel ifade | Başlangıç koşulu | Dal | Kanıt kaynağı | Bağımsızlık | Geçerlilik alanı | Kalan belirsizlik |
|---|---|---|---|---|---|---|---|
| `O4-L01` | Omega^2 = m_eff^2 - (9/4)H^2 + (3/4)(Phi_dot^2+psi_dot^2)/M_Pl^2 | herhangi | A | O44-1, O441-1 | IND-1 | tam (dogrusal denklem) | yok |
| `O4-L02` | Omega^2_B = m^2 - (9/4)H^2 (psi=0 dilimi) | herhangi | A/B | O441-2, O441-4 | IND-1 | tam | yok |
| `O4-L03` | E_psi = psidot^2/2 + m_eff^2 psi^2/2 + lam psi^4/4, Q = (1/2) m2dot psi^2 | herhangi | A | O441-13 | IND-1 | tam (kuvartik dahil) | yok |
| `O4-L04` | dE_psi/dt = -3H psidot^2 + Q | herhangi | A | O44-10, O43-B1 | IND-1 | dogrusal teori (kuvartik ihmal) | yok |
| `O4-L05` | W = psi1 psi2' - psi2 psi1' | herhangi | A | O44-7 | IND-4 | tam | yok |
| `O4-L06` | psi ~ e^{G} | herhangi | A | O43-C1 | IND-4 | dogrusal | yok |
| `O41-L07` | psi(t) = 0 (tek cozum) | psi_0 = psi_dot_0 = 0 | A | O41_EVIDENCE_LEDGER.verdicts.strongest | IND-4 | tam | kuantum tohumlama bu iddianin DISINDADIR |
| `O41-L08` | mu = A + q^2 mu_2 + O(q^4) | — | A | O43-A1 | IND-1 | q/A <= 0.5 perturbtif rejim | yuksek q rejimi kapsam disi |
| `O42-L11` | q = Q/2, R = 1-1/Q, w = (Qy-1)/(3Qy-4y+1) | — | A | O43-D1,D2,D3,D6 | IND-1 | tanim kumesi | yok |
| `O42-L12` | Q_sub = Q - (dV_min/dPhi) Phi_dot | herhangi | A | O43-B3, O43-B4 | IND-1 | tam | yok |
| `O42-L13` | G <= G_upper | herhangi | A | O43-C2 | IND-1 | tam | yok |
| `O44-L16` | G <= inf_{k0} int (-3H/2 + sqrt(9H^2+(k0-m^2/k0)^2)/2) dt | herhangi | A | O44-5, O441-6, O442-1 | IND-1 | her H(t), m^2(t) | keskin degil |
| `O44-L17` | inf_{W in K_B} mu_W = alpha(A) = -3H/2 + sqrt(9H^2-4m^2)/2 | herhangi | A | O442-1, O442-2, O442-3, O442-4 | IND-1 | sabit katsayilarda TAM, degiskende alt sinir | degisken katsayida taban asilamaz |
| `O44-L19` | m^2 <= (9/4)H^2 (1 - (2/3) eps_H); ·m· <= 1.5H yalnizca eps_H=0 ozel hali | herhangi | A | O441-3 | IND-1 | tam | yok |
| `O44-L20` | Omega^2_A vs Omega^2_B | herhangi | A/B | O441-4 | IND-1 | tam | B dilimi nicel olarak A'yi temsil etmez |
| `O44-L23` | G >= ... | hizalanmis tohum | A | O44-8 | IND-1 | tachyonik bolge | hizalama varsayimi |
| `O44-L25` | psi_0/psi_min = sqrt(1-rho^2) = 0.14106736 | kontrol kolu g=1 (kanonik psi normalizasyonu) | A | O441-11, O443 §6 | IND-1 | tam | yok |
| `O44-L26` | omega^2 = m^2 - (9/4)H^2 | — | A | O442-11, O443 §5 | IND-1 | omega^2>0, cok periyot, yavas degisen katsayi, gecis sona ermis | PTUM penceresinde UYGULANAMAZ |
| `O44-L29` | 1/2 Phi_dot^2/V = 0 vs 0.66 vs 0.49 | — | A | O443 §2, O442-13 | IND-1 | tam | yok |
| `O44-L44` | psi_0/psi_min_local(Phi_0) = 0.99497; kuvartik/kuadratik(t=0) = 0.4950 | kontrol kolu g=1, kanonik phi | A | O443 §6 | IND-1 | tam (cebirsel) | iki esik tanimi 1.96 e-kat ayrisir; hangisinin fiziksel oldugu ACIK |

### ANALYTICALLY_DERIVED (2)

| ID | Matematiksel ifade | Başlangıç koşulu | Dal | Kanıt kaynağı | Bağımsızlık | Geçerlilik alanı | Kalan belirsizlik |
|---|---|---|---|---|---|---|---|
| `O44-L24` | G_lower > req + G_nl | kontrol kolu g=1 | B | O441-12 | IND-2 | dogrusal rejim | 'psi_min'a kadar yeter' demektir, 'fiziksel buyume' DEMEK DEGILDIR |
| `O44-L27` | omega^2/H^2(t=0) ~ -1.0, pencere basina ~0 periyot | kanonik + kontrol g=1 | A | O443 §5 | IND-2 | GECERSIZ (omega^2<0) | uyum zorlanmadi |

### NUMERICALLY_REPRODUCED (10)

| ID | Matematiksel ifade | Başlangıç koşulu | Dal | Kanıt kaynağı | Bağımsızlık | Geçerlilik alanı | Kalan belirsizlik |
|---|---|---|---|---|---|---|---|
| `O42-L14` | G_lower >= req | kontrol kolu (5x5) | B | O43-C4 | IND-2 | sayisal | 9 satir cozulmemis |
| `O42-L15` | N_per = int omega dt / 2pi | — | B | O43-C5 | IND-2 | sayisal | yok |
| `O44-L21` | beta_rho <= 5.57e-34, r_Omega <= 5.18e-36 (tavanda) | kontrol kolu g=1 | A/B | O441-5 | IND-2 | tavan aninda | tavan sonrasi kapsam disi |
| `O44-L22` | G_lower/G_upper vs req+G_nl; tohum tabani ve tohum enerjisi | kontrol kolu g=1 | B | O441-9, O442-8 | IND-2 | sayisal | 13 gecersiz satirin nedeni iki ayri mekanizma |
| `O44-L28` | state_at_field_value((1+0.01)Phi_c) | P01 attractor | A | O443 §2 | IND-2 | sayisal (60 e-kat + olay cozumu) | offset=0.1 icin ayri deger |
| `O44-L30` | I_Q = int Q dt, D = int 3H psidot^2 dt | P01 attractor + kontrol g=1 | A | O443 §4, O442 §4 | IND-2 | dogrusal; pencere sonunda kuvartik/kuadratik ~ 70 | buyukluk lineer taniya ve PENCERE UZUNLUGUNA bagli (O4-L43) |
| `O44-L31` | R_Q(Phi_dot_0=0) = -0.3914, R_Q(-V'/3H) = +0.0485 | ayni pencere/tohum | A | O442-9 (O441-14'un yerine) | IND-2 | sayisal | yok (kaynak tanimlandi) |
| `O44-L33` | X(Phi_c) = -1/sqrt(3), eps_H = 3X^2 = 1, N = 60.000 | attractor | A | O443 §2 epsH_endpoint_check (O43-E1'in kapanisi) | IND-2 | sayisal (1e-8 mertebesi) | eps_V=1 kriteri 1.387 M_Pl verir ve DISLANIR |
| `O44-L43` | R_Q(0.25T_c)=-7.47, R_Q(0.5T_c)=-1.08, R_Q(T_c)=+0.00618, R_Q(1.036T_c)=+0.03542, R_Q(T_full)=+0.01312 | kanonik phi + kontrol g=1 | A | O443 §4 (pencere duyarliligi) | IND-2 | sayisal | psi genligi pencere icinde ~106 kat artar; gec zaman baskin |
| `O44-L45` | lam psi^2/(2·m_eff^2·) >= 1 pencerenin %95.9-96.9'unda; oran tavan ~1e116 (T_full) | kontrol kolu g=1 | A | O443 §6 | IND-2 | sayisal (n=16001) | kuvartik cozum YAPILMADI: R_Q 'fiziksel enerji aktarimi' olarak okunamaz |

### CONDITIONALLY_SUPPORTED (2)

| ID | Matematiksel ifade | Başlangıç koşulu | Dal | Kanıt kaynağı | Bağımsızlık | Geçerlilik alanı | Kalan belirsizlik |
|---|---|---|---|---|---|---|---|
| `O41-L09` | mu < A | — | A | O43-A2 | IND-2 | q/A <= 0.5 | rejim disinda isaret kanitli degil |
| `O41-L10` | y = w_exc | — | A | O43-D5 | IND-1 | y < 18.2 | y >= 18.2 icin ic ice olma kanitlanmadi |

### UNRESOLVED (3)

| ID | Matematiksel ifade | Başlangıç koşulu | Dal | Kanıt kaynağı | Bağımsızlık | Geçerlilik alanı | Kalan belirsizlik |
|---|---|---|---|---|---|---|---|
| `O44-L34` | veff_phi (L178-186) vs on-kayit | — | — | O43-E2 | IND-4 | kismen: IC yolu cozuldu, V_eff karsilastirmasi yapilmadi | potansiyel ifadesi satir satir karsilastirilmadi |
| `O44-L35` | ·psi· > psi_min(Phi) | kontrol kolu | A | O44-16, O441-16, O443 §6 | — | — | kuvartik doyum ve geri tepme kapanisi hesaplanmadi |
| `O44-L36` | Delta psi ~ H/(2 pi) | psi=0 | A | O42_EVIDENCE_LEDGER.verdicts.weakest, O41 ayni | — | — | klasik analizin tamamen disinda |

### RETRACTED (8)

| ID | Matematiksel ifade | Başlangıç koşulu | Dal | Kanıt kaynağı | Bağımsızlık | Geçerlilik alanı | Kalan belirsizlik |
|---|---|---|---|---|---|---|---|
| `O44-L18` | inf = -3H/2 | herhangi | A | O44-6 -> O441-7 | IND-1 | GECERSIZ | yerine O44-L17 gecerli (yeni kanit: Jordan tabani) |
| `O44-L32` | — | O4.4.1'in kendi denemesi | A | O442-9 | IND-2 | ARTIK GECERSIZ | yerine O44-L31; yeni kanit: Phi_dot_0=0 ile -0.3914 uretildi |
| `O44-L37` | ·R_Q· <= 0.015 | — | A | O442-16 | IND-2 | GECERSIZ | isaret yapisi korunur, buyukluk degil (O44-L30, O44-L45) |
| `O43-L38` | — | — | A | O43-A3 | IND-1 | — | perturbtif rejimde azaltir (O41-L09) |
| `O43-L39` | — | — | A | O43-A6 | IND-1 | — | yok |
| `O43-L40` | — | — | A | O43-B5 | IND-1 | — | isaret ters (O44-L03) |
| `O43-L41` | — | — | A | O43-C6 | IND-2 | — | tachyon gorevi olculdu, evrensel degil |
| `O43-L42` | — | — | A | O43-A4 | IND-2 | — | yok |

## 7. Tutarlılık

| Kontrol | Sonuç |
|---|---|
| counts_match_source | True |
| same_ids | True |
| same_labels | True |

Kapı durumu **değişmedi**: Gate 5 NOT MET · Gate 6 NOT MET · Gate 8 PARTIAL · Gate 9 NOT MET.
