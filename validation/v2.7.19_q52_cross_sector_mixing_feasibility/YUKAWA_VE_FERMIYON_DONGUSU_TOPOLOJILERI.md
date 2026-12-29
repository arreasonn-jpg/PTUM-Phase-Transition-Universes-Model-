# Yukawa ve Fermiyon Dongusu Topolojileri: Yedi Diyagram Sinifi

**Kritik ayrim:** Bir diyagramin **cizilmesi** ile o diyagramin **diverjansinin sifirdan farkli
olmasi** ayni sey degildir. Bu belgede yalnizca **fizibilite** kaydedilir; hicbir genlik
hesaplanmadi (`n_computed = 0`, `coefficient_produced = false`, tum siniflar icin).

## 0. Kanonik girdiler

`U_{\rm tot,Y} = U_{{\rm SM},Y} + U_Y`, `U_Y = psi O_SM / Lambda` (`main.tex:2402`).
Fermiyon denklemleri `i gamma^mu D_mu f = dU_tot,Y / d fbar` (`main.tex:2407`)
- yani fermiyonik operator **tam eylemde etkindir** ve fermiyon denklemlerini degistirir.
psi denklemi (`main.tex:2096`) `- O_SM/Lambda` terimini icerir.

## 1. Yedi sinif

### D1 - Yukawa vertex'leriyle fermiyon cizgilerinin kapanmasi (halka)
- **Vertexler:** `Qbar_L H d_R` (Yukawa), `(psi/Lambda) Qbar_L H d_R` (psi-giydirilmis).
- **Dis alanlar:** psi 1, fermiyon 2, Higgs 1.
- **Dongu topolojisi:** fermiyon halkasi + n Yukawa bacagi.
- **Boyut sayimi:** n = 0..4 icin karsiterim `1 psi + 2 fermiyon + (1+n) H` tasir (T1 tablosu).
- **Simetri engeli:** **YOK**.
- **Eksik girdiler:** `C_f`, `Y_f`, `Lambda`, sema.
- **Capraz sektor ciktisi mumkun mu?** **Hayir** (karsiterim fermiyonik kalir).
- **Katsayi uretildi mi?** Hayir. Kanit duzeyi: `ESTABLISHED_ARGUMENT_NOT_FORMALISED`.

### D2 - Higgs dis alanlari ureten fermiyon donguleri
- **Vertexler:** Yukawa, `lambda_H (H^dag H)^2`.
- **Dis alanlar:** psi 1, fermiyon 0, Higgs 4.
- **Boyut sayimi:** `psi (H^dag H)^2 = 5` - **bosonik eklemeden bosonik cikti**.
- **Simetri engeli:** yok.
- **Capraz sektor ciktisi mumkun mu?** **Hayir** (bu bir bosonik -> bosonik kanaldir).
- Kanit duzeyi: `ESTABLISHED_MATHEMATICS`.

### D3 - Gauge vertex'leri iceren fermiyon donguleri
- **Vertexler:** `gauge f f`, Yukawa, `g_{psi H} psi^2 H^dag H`.
- **Dis alanlar:** psi 1, fermiyon 0, gauge 2.
- **Dongu topolojisi:** iki ilmekli fermiyon dongusu.
- **Boyut sayimi:** `psi F^2 = 5`.
- **Simetri engeli:** yok. **Capraz cikti mumkun mu?** Hayir.
- Kanit duzeyi: `ESTABLISHED_MATHEMATICS`.

### D4 - Skaler etkilesimlerle ek Higgs bacaklari
- **Vertexler:** `lambda_psi psi^4`, `g_{psi H} psi^2 H^dag H`, `lambda_H (H^dag H)^2`.
- **Dis alanlar:** psi 1, fermiyon 0, Higgs 4.
- **Dongu topolojisi:** balik / sekiz topolojisi.
- **Boyut sayimi:** `psi^3 H^dag H` ve `psi (H^dag H)^2` = 5.
- **Simetri engeli:** yok. **Capraz cikti mumkun mu?** Hayir.
- Kanit duzeyi: `ESTABLISHED_MATHEMATICS`.

### D5 - CP-tek / CP-cift ayrimi (`gamma_5` ve dual operatorler)
- **Vertexler:** `psi fbar i gamma_5 f` (c^P), `psi F Ftilde`, `gauge f f`.
- **Dis alanlar:** psi 1, fermiyon 2.
- **Dongu topolojisi:** tek ilmek + epsilon tensor.
- **Boyut sayimi:** `psi F Ftilde = 5`.
- **Simetri engeli:** yok; ama **`gamma_5` semasi secilmeden TANIMSIZ**.
- **Eksik girdiler:** `gamma_5` recetesi, evanescent taban, `C_f`.
- **Capraz cikti mumkun mu?** Hayir (bu bir siniflandirma sinifidir, karisim kanali degil).
- Kanit duzeyi: `DEFINITIONAL`.

### D6 - EOM ve IBP donusumlerinin karisim uzerindeki etkisi
- **Vertexler:** `Box psi` (psi EOM), `O_SM / Lambda` (psi EOM terimi).
- **Dis alanlar:** psi 2, fermiyon 2.
- **Dongu topolojisi:** yok (yeniden yazim).
- **Boyut sayimi:** alan sayisi **>= 8** -> dim-5 baz **disi** (CH4).
- **Simetri engeli:** yok; ama **baz disi**.
- **Eksik girdiler:** redundant operator tabani, `m_eff^2` ifadesi.
- **Capraz cikti mumkun mu?** Hayir (dim-5 EFT bazina girmez).
- Kanit duzeyi: `ESTABLISHED_ARGUMENT_NOT_FORMALISED`.

### D7 - Vev sonrasi dim-4 `psi fbar f` sektoru
- **Vertexler:** `psi fbar (y^S + i y^P gamma_5) f`, `gauge f f`, Yukawa.
- **Dis alanlar:** psi 1, fermiyon 2.
- **Dongu topolojisi:** tek ilmek (dim-4 operator karisimi).
- **Boyut sayimi:** dim-4 x dim-4 -> dim-4 (`psi fbar f`).
- **Simetri engeli:** **YOK** - ayni harici alan icerigi -> karisim **mumkun**.
- **Eksik girdiler:** `y^S, y^P`, `C_f`, esik semasi, `mu`.
- **Capraz cikti mumkun mu?** **EVET** - ve **hesaplanmadi**.
- Kanit duzeyi: `ESTABLISHED_ARGUMENT_NOT_FORMALISED`.

> **Q51 ile fark:** Q51 `D7` sinifini `exists: False` olarak kaydetmisti. Q52 ayni sinifi
> **dort gozlu** olarak ayristirir: boyut koruyan UV karisimi (engellenmis, `DEFINITIONAL`),
> boyut dusuren Yukawa kontraksiyonu (mumkun/hesaplanmamis), boyut dusuren vev katkisi
> (mumkun/esik isi) ve dim-4 sektor karisimi (mumkun/hesaplanmamis). Bunlardan yalnizca sonuncusu
> "capraz cikti mumkun" isaretini alir; hicbiri hesaplanmistir.

## 2. Diyagram siniflarinin ozet tablosu

| Sinif | Dis alan | Simetri engeli | Capraz cikti | Hesaplandi |
|---|---|---|---|---|
| D1 halka | psi 1, f 2, H 1+n | yok | hayir | hayir |
| D2 fermiyon dongusu -> Higgs | psi 1, H 4 | yok | hayir | hayir |
| D3 gauge dongusu | psi 1, A 2 | yok | hayir | hayir |
| D4 skaler bacaklar | psi 1, H 4 | yok | hayir | hayir |
| D5 CP-tek/CP-cift | psi 1, f 2 | yok (ama sema yok) | hayir | hayir |
| D6 EOM/IBP | psi 2, f 2 | yok (baz disi) | hayir | hayir |
| D7 dim-4 sektor | psi 1, f 2 | **yok** | **evet** | hayir |

## 3. Kanal tablosu (cift matrisinden ayri)

| Id | Kanal | Once | Sonra | Dongu | UV karisim mi? | Durum |
|---|---|---|---|---|---|---|
| CH1 | vev indirgemesi | `(psi/Lambda) Qbar C_d H d_R` (dim 5) | `psi fbar (y^S + i y^P gamma_5) f` (dim 4) | 0 | **Hayir** | `OPEN_UNCOMPUTED` |
| CH2 | kontraksiyon | dim 5 | `psi H^dag H` (dim 3) | 0 | Hayir | `OPEN_UNCOMPUTED` |
| CH3 | psi EOM iliskisi | `Box psi - ... - O_SM/Lambda = 0` | `psi <-> O_SM/(Lambda m_eff^2)` | - | Hayir | `EOM_RELATION_EXISTS_NOT_ADM` |
| CH4 | EOM alan yeniden tanimi | `delta psi ~ O_SM/Lambda` | `O_SM (H^dag H)^2/(Lambda m^2)` | - | Hayir | `EXCLUDED_BY_POWER_COUNTING` |

**Acik/hesaplanmamis kanal: 2** (CH1, CH2). **UV karisim kanali: 0.**

### CH2 hakkinda uyari
Iki fermiyon bacagi **tek bir Yukawa vertex'iyle** kapatilirsa dis alan sayisi 3'e duser; dongu
olmadigi icin **diverjans yoktur** - yalnizca esik/matching katkisi vardir. Bu, "karisim
hesaplandi" demek degildir.

### CH3 hakkinda uyari
psi denklemi iki sektoru **EOM duzeyinde baglar**; bu Q51'in atladigi olgudur. Ama (i) bu bir
**esik/matching** iliskisidir, anormal boyut matrisi degildir; (ii) alan yeniden tanimi >= 8 alanli
yapilar urettigi icin (CH4) **dim-5 bazinda capraz ADM girisi dogurmaz**.

## 4. Okuma kurallari

1. Topoloji **mumkun** != diverjans **sifirdan farkli**.
2. Dongu **cizildi** != genlik **hesaplandi**.
3. Vev indirgemesi != UV karisim.
4. Bu belgedeki hicbir satir bir Z, gamma veya beta degeri **icermez**; hepsi "hesaplanmamis"dir.
