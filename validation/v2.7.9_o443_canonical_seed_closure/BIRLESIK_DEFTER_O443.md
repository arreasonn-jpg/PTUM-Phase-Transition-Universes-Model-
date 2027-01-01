# O4.4.3 — Birleşik O4 İddia Defteri

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure` · **45 iddia**

---

## 1. Amaç

O4 → O4.1 → O4.2 → O4.3 → O4.4 → O4.4.1 → O4.4.2 zincirinde iddialar paket paket üretildi;
hiçbir yerde **tek bir defterde** birleştirilmedi. Bu defter dört zorunlu alanı birlikte taşır:
**matematiksel ifade**, **başlangıç koşulu**, **geçerlilik alanı**, **kanıt kaynağı**; ayrıca
**bağımsızlık derecesi** ve **kalan belirsizlik**.

## 2. Bağımsızlık ölçeği

| Kod | Anlam |
|---|---|
| `IND-1` | bağımsız sembolik kanıt (bu hatta yeniden türetildi) |
| `IND-2` | bağımsız sayısal yol (farklı yöntem/uygulama) |
| `IND-3` | aynı formülün tekrar kodlanması — **bağımsız doğrulama sayılmaz** |
| `IND-4` | yalnızca önceki paketin sonucuna salt-okunur atıf |

## 3. Dağılım

| Etiket | Sayı |
|---|---|
| `ANALYTICALLY_DERIVED` | 2 |
| `CONDITIONALLY_SUPPORTED` | 2 |
| `MATHEMATICALLY_PROVEN` | 20 |
| `NUMERICALLY_REPRODUCED` | 10 |
| `RETRACTED` | 8 |
| `UNRESOLVED` | 3 |

| Paket | Dağılım |
|---|---|
| O4 | MATHEMATICALLY_PROVEN=6 |
| O41 | CONDITIONALLY_SUPPORTED=2, MATHEMATICALLY_PROVEN=2 |
| O42 | MATHEMATICALLY_PROVEN=3, NUMERICALLY_REPRODUCED=2 |
| O43 | RETRACTED=5 |
| O44 | ANALYTICALLY_DERIVED=2, MATHEMATICALLY_PROVEN=9, NUMERICALLY_REPRODUCED=8, RETRACTED=3, UNRESOLVED=3 |

## 4. Geri çekme kuralı

onceki asamada RETRACTED olan iddia yeni kanit olmadan yeniden etkinlestirilmedi; O441-14 -> O44-L32 ve O44-6 -> O44-L18 satirlarinda geri cekme KORUNUR, yerlerine yeni kanitla yeni satirlar (O44-L31, O44-L17) yazildi

Geri çekilen satırlar (`O44-6` → `O44-L18`, `O441-14` → `O44-L31`, `O442-16` → `O44-L37`,
`O43-A3/A4/A6/B5/C6` → `O43-L38`–`L42`) yeniden etkinleştirilmedi; yerlerine **yeni kanıtla
yeni satırlar** yazıldı.

## 5. Defter

### MATHEMATICALLY_PROVEN (20)

| ID | İddia | Bağımsızlık | Kalan belirsizlik |
|---|---|---|---|
| `O4-L01` | psi = a^{-3/2} chi, chi'' + Omega^2 chi = 0 | IND-1 | yok |
| `O4-L02` | A ve B dallari: Omega^2_A - Omega^2_B = (3/4) psi_dot^2/M_Pl^2 >= 0 | IND-1 | yok |
| `O4-L03` | dE_psi/dt = -3H psi_dot^2 + Q, kuvartik terim EOM ile iptal | IND-1 | yok |
| `O4-L04` | Q = (1/2)(dm_eff^2/dt) psi^2 tek capraz-sektor kanalidir | IND-1 | yok |
| `O4-L05` | Wronskian Wdot = -3H W: ikinci bir buyuyen mod YOK | IND-4 | yok |
| `O4-L06` | G bir GENLIK ustu; Delta rho = rho_delta(0)(e^{2G}-1) | IND-4 | yok |
| `O41-L07` | sifir-tohum degismezligi: psi=0 baslangic psi=0 kalir | IND-4 | kuantum tohumlama bu iddianin DISINDADIR |
| `O41-L08` | Mathieu O(q^2) parametrik duzeltme mu_2 = -1/(4A(1+A^2)) | IND-1 | yuksek q rejimi kapsam disi |
| `O42-L11` | uc kriter (T1,T2,T3) BAGIMSIZ DEGIL: tek istatistigin fonksiyonu | IND-1 | yok |
| `O42-L12` | min-afili konvansiyonu Q - dV_min/dPhi * Phi_dot aktarir; ham ve afili konvansiyonlar fiziksel olarak esdeger | IND-1 | yok |
| `O42-L13` | ust sinir tek basina YETERLILIK kanitlayamaz | IND-1 | yok |
| `O44-L16` | Gronwall/log-norm siniri (Set A, diyagonal agirlik) | IND-1 | keskin degil |
| `O44-L17` | infimum kumeye baglidir: Set A gamma(m^2<0)/0(m^2>0); Set B alpha(A) TAM; -3H/2 Set B'de m^2>=9H^2/4 icin dogru; Set C dongusel | IND-1 | degisken katsayida taban asilamaz |
| `O44-L19` | tachyon notrlesmesinin TAM kosulu | IND-1 | yok |
| `O44-L20` | kanonik PTUM modeli A dalidir; O4.4'un sayisallari A'nin psi=0 dilimidir | IND-1 | B dilimi nicel olarak A'yi temsil etmez |
| `O44-L23` | Sturm alt siniri: Omega^2 <= -kappa^2 bolgesinde G >= kappa Delta tau - (3/2) int H dt - ln 2 | IND-1 | hizalama varsayimi |
| `O44-L25` | G_nl = ln(psi_min/psi_0) = -0.5 ln(1-rho^2) = 1.9585177736; kanonik tohumda DEGISMEZ | IND-1 | yok |
| `O44-L26` | R_Q = m2dot/(6 H omega^2) adiabatik virial formulu | IND-1 | PTUM penceresinde UYGULANAMAZ |
| `O44-L29` | O4.4 (Phi_dot_0=0) ve O4.4.1 (Phi_dot_0=-V'/(3H)) tohumlari KANONIK DEGILDIR | IND-1 | yok |
| `O44-L44` | kontrol kolu tohumu t=0'da YEREL dogrusal olmayan esigin %99.5'inde; G_nl=1.9585 yalnizca GLOBAL (tam derinlik) esik icindir | IND-1 | iki esik tanimi 1.96 e-kat ayrisir; hangisinin fiziksel oldugu ACIK |

### NUMERICALLY_REPRODUCED (10)

| ID | İddia | Bağımsızlık | Kalan belirsizlik |
|---|---|---|---|
| `O42-L14` | 45 satirlik P01 taramasi: 29 yeterli / 0 yetersiz / 9 cozulmemis / 7 klasik-gecersiz | IND-2 | 9 satir cozulmemis |
| `O42-L15` | Floquet indirgemesi cok periyot ister; 45 pencerenin 27'sinde < 1 periyot | IND-2 | yok |
| `O44-L21` | dal duzeltmesi buyume satirlarinda ihmal edilebilir | IND-2 | tavan sonrasi kapsam disi |
| `O44-L22` | 21 satirin siniflandirmasi: 8 buyume / 13 gecersiz | IND-2 | 13 gecersiz satirin nedeni iki ayri mekanizma |
| `O44-L28` | kanonik P01 tohumu: Phi_0 = 1.01 Phi_c, Phi_dot_0 = -4.394e30 GeV^2, eps_H,0 = 0.988 | IND-2 | offset=0.1 icin ayri deger |
| `O44-L30` | kanonik tohumda enerji aktarimi: kontrol kolu g=1 icin R_Q(T_c) = +0.0062, isaret degistiren; birincil kolda (psi=0) aktarim YOK | IND-2 | buyukluk lineer taniya ve PENCERE UZUNLUGUNA bagli (O4-L43) |
| `O44-L31` | '-0.394 ile +0.0485 arasindaki fark': ilk hiz (Phi_dot_0) kaynaklidir | IND-2 | yok (kaynak tanimlandi) |
| `O44-L33` | Phi_c, tek-alan yorungesinin eps_H = 1 uc noktasidir | IND-2 | eps_V=1 kriteri 1.387 M_Pl verir ve DISLANIR |
| `O44-L43` | R_Q tek bir yakinsamis fiziksel buyukluk DEGILDIR: ayni tohum/pencere taniminda %3.6 daha uzun pencere R_Q'yu 5.7 kat buyutur | IND-2 | psi genligi pencere icinde ~106 kat artar; gec zaman baskin |
| `O44-L45` | kontrol kolu psi cozumu pencerenin ~%97'sinde dogrusal rejimin DISINDADIR; R_Q integralleri bu gec zamanlarca bastirilir | IND-2 | kuvartik cozum YAPILMADI: R_Q 'fiziksel enerji aktarimi' olarak okunamaz |

### ANALYTICALLY_DERIVED (2)

| ID | İddia | Bağımsızlık | Kalan belirsizlik |
|---|---|---|---|
| `O44-L24` | 8 buyume satirinda alt sinir hem req hem req+G_nl'i asar | IND-2 | 'psi_min'a kadar yeter' demektir, 'fiziksel buyume' DEMEK DEGILDIR |
| `O44-L27` | virial formulunun PTUM penceresinde uygulanabilirligi | IND-2 | uyum zorlanmadi |

### CONDITIONALLY_SUPPORTED (2)

| ID | İddia | Bağımsızlık | Kalan belirsizlik |
|---|---|---|---|
| `O41-L09` | perturbtif rejimde modulasyon buyumeyi AZALTIR | IND-2 | rejim disinda isaret kanitli degil |
| `O41-L10` | kriter ic ice: T3 => T2 (y < 18.2) | IND-1 | y >= 18.2 icin ic ice olma kanitlanmadi |

### UNRESOLVED (3)

| ID | İddia | Bağımsızlık | Kalan belirsizlik |
|---|---|---|---|
| `O44-L34` | on-kayit metni ile kod ayni V_eff'i kullanir | IND-4 | potansiyel ifadesi satir satir karsilastirilmadi |
| `O44-L35` | psi_min sonrasi dogrusal olmayan evrim ve A dalinin iki-alan entegrasyonu | — | kuvartik doyum ve geri tepme kapanisi hesaplanmadi |
| `O44-L36` | kuantum-tohumlu buyume (psi=0 birincil kol) | — | klasik analizin tamamen disinda |

### RETRACTED (8)

| ID | İddia | Bağımsızlık | Kalan belirsizlik |
|---|---|---|---|
| `O44-L18` | O4.4'un 'm^2>0 icin infimum = -3H/2' ifadesi | IND-1 | yerine O44-L17 gecerli (yeni kanit: Jordan tabani) |
| `O44-L32` | O441-14: '-0.394 bagimsiz olarak yeniden uretilemedi' | IND-2 | yerine O44-L31; yeni kanit: Phi_dot_0=0 ile -0.3914 uretildi |
| `O44-L37` | '-net enerji aktarimi kucuktur' FIZIKSEL bir sonuctur | IND-2 | isaret yapisi korunur, buyukluk degil (O44-L30, O44-L45) |
| `O43-L38` | parametrik modulasyon buyumeyi ASLA pompalamaz | IND-1 | perturbtif rejimde azaltir (O41-L09) |
| `O43-L39` | a<0 icin Mathieu denklemi her zaman kararsizdir | IND-1 | yok |
| `O43-L40` | kuyu derinlesirken uyarma enerjisi ARTAR | IND-1 | isaret ters (O44-L03) |
| `O43-L41` | m_eff^2 < 0 her satirda her zaman | IND-2 | tachyon gorevi olculdu, evrensel degil |
| `O43-L42` | P01 taramasi q/A <= 0.5 kosulunu ihlal eder (6% rakami kontrolsuz ekstrapolasyon) | IND-2 | yok |

## 6. Kapı durumu (değişmedi)

| Kapı | Durum |
|---|---|
| Gate 5 | **NOT MET** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Gate 9 | **NOT MET** |

Aşama-5 **KAPALI**. P01 v1.0 **korunmuştur**, P01 v1.1 **açılmamıştır**, P01 **BAŞLAMADI**.

**Bu defterin hiçbir satırı fiziksel doğrulama iddiası taşımaz.**
