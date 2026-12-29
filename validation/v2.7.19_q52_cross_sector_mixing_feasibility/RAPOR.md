# Q52 - Capraz Sektor Operator Karisimi: Secim Kurallari ve Bir-Ilmek Fizibilitesi

**Paket:** `validation/v2.7.19_q52_cross_sector_mixing_feasibility/`
**Kapsam:** Q51'in merkezi iddiasinin **bagimsiz** yeniden denetimi.
**Durum:** Tamamlandi (muhendislik kapsami). **Fiziksel tamamlanma: %0.0** - hicbir Z, gamma, beta veya Wilson katsayisi hesaplanmadi.

---

## 0. Tek paragraf ozet

Q51, fermiyonik dim-5 operatorlerin bosonik dim-5 operatorlere karismasinin **R7** kurali ile
("her vertex 0 veya 2 fermiyon bacagi tasir, dolayisiyla harici fermiyon bacak sayisi korunur")
tum mertebelerde yasaklandigini iddia ediyordu. Q52 bu kurali **kanitlanmis kabul etmeden** denetledi.
Sonuc: R7'nin **onculu dogrudur, sonucu degildir**. Bir fermiyon bacak cifti kendi arasinda
kontrakte edilebilir (dort bacak -> iki bacak), yani etkilesimli diyagramlarda **bacak sayisi degil,
yalnizca paritesi** korunur. Parite ise iki blokta **ayni** (+1) oldugu icin bloklari ayirt etmez.
Dolayisiyla **R7 geri cekildi**, Q51'in `FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS` etiketi
**geri alindi** ve 9/9 yasak sonucu **dogrulanmamis** olarak yeniden siniflandirildi. Yerine yeni bir
kural **konmadi**. 27 capraz ciftin tamami `NOT_ASSESSED` durumundadir: hicbiri kurulmus bir
simetriyle yasaklanmis degildir, hicbiri hesaplanmamistir.

## 1. Soru ve cevap

**Soru:** PTUM'nin mevcut etkilesimleri altinda fermiyonik dim-5 operator eklemeleri, bosonik dim-5
operatorlere **UV diverjansi** yoluyla karisabilir mi; mumkunse hangi diyagram topolojileri ve hangi
eksik fiziksel girdiler gerekir?

**Cevap (uc ayri bulgu, birbirine karistirilmadan):**

1. **Simetri tabanli yasaklama YOK.** Test edilen alti aday (U(1)_F, mod-2 fermiyon paritesi,
   psi-paritesi, CP, gauge temsili, Lorentz yapisi) iki blogu **ayirt etmiyor**. Bu nedenle hicbir
   cift `FORBIDDEN_BY_ESTABLISHED_SYMMETRY` etiketi **alamaz** (0/27).
2. **Ayni boyutlu UV karisimi hesaplanmadi.** Yalnizca *karisim matrisinin tanimi* geregi
   (karsiterim, 1PI Green fonksiyonunun **tum** harici bacaklarini tasimalidir) ayni boyutlu capraz
   giris beklenmez. Bu bir **tanim**dir, simetri degildir; `DEFINITIONAL` kanit duzeyindedir ve
   sifirdan farkli bir diverjans hesabinin yerine gecmez.
3. **Boyut dusuren kanallar MUMKUN ama hesaplanmamis.** (a) Higgs vakum beklenti degeri ile dim-5
   -> dim-4 `psi fbar f`; (b) iki fermiyon bacaginin tek Yukawa vertex'iyle kapanmasi ile dim-5 ->
   dim-3 `psi H^dag H`. Ikisi de topolojik olarak mumkundur, hicbiri hesaplanmadi.

**Ana karar:** `INSUFFICIENT_CANONICAL_INPUTS` (gerekce: Bkz. `Q52_VERDICT.json -> why_this_label`).

## 2. Neden bu karar, neden `POSSIBLE` ya da `FORBIDDEN` degil

| Aday karar | Neden secilemedi |
|---|---|
| `CROSS_SECTOR_MIXING_FORBIDDEN_BY_ESTABLISHED_SYMMETRY` | Iki blogu ayirt eden kurulmus bir simetri **yok** (0/27). Yasak gostermek icin tam simetri ve iki operatorun donusumleri gerekir; sunulamaz. |
| `CROSS_SECTOR_MIXING_POSSIBLE` | Karisimin **gercekten** oldugu da gosterilmedi; topoloji cizimi ile sifirdan farkli diverjans ayri seylerdir. |
| `CROSS_SECTOR_MIXING_COMPUTED` | Hicbir Z/gamma/beta elemani hesaplanmadi; 0 katsayi uretildi. |
| `DIAGRAM_TOPOLOGY_POSSIBLE_BUT_UNCOMPUTED` | Yalnizca **alt karar** olarak kullanildi (CH1, CH2, D7). Tum soruyu kapsamaz, cunku ayni boyutlu ADM sorusu ayri kalir. |
| `INSUFFICIENT_CANONICAL_INPUTS` | **Secildi.** 16 on kosul kaleminin 0'i tam belirtilmis; hesaplamaya gecmek icin kanonik girdi yetersiz. |

## 3. Q51 neyi kacirdi: psi denklemi iki sektoru baglar

`main.tex:2096-2102` (`eq:psi_full_reheating_eom`):

```
Box psi - m_psi^2 (alpha Phi^2 / E_th^2 - 1) psi - lambda_psi psi^3
        - g_{psi H} psi H^\dag H - O_SM / Lambda = 0
```

Bu denklemde **`-O_SM/Lambda`** terimi vardir, yani fermiyonik operator **psi icin kaynak** gorevi
yapar. Iki sektor **dinamik olarak bagimsiz degildir**. Q51 bu terimi hic tartismadi (Q52-L01, Q52-L02,
Q52-L23).

Ancak buradan **UV karisim cikarilmaz**: psi alanini bu denklemle yeniden tanimlamak
`O_SM (H^dag H)^2 / (Lambda m^2)` gibi **sekiz alanli** yapilar uretir; alan sayisi 8 oldugu icin
dim-5 EFT bazina **girmez** (`EXCLUDED_BY_POWER_COUNTING`, CH4). Yani psi EOM'u **esik/eslestirme**
icin kritik, **anormal boyut matrisi** icin degildir.

## 4. Cift matrisi (27 cift)

Uc fermiyonik tur (`F_d`, `F_u`, `F_e`) x dokuz bosonik operator (A1, G1, G2, W1, B1, W2, B2, M1, M2)
= **27 cift**. Her cift icin kaydedilen alanlar: boyut, gauge temsili ve singlet kosulu, Lorentz
yapisi, CP kosullari, psi-paritesi ve gercekten tanimli diger simetriler, ilgili Yukawa/gauge/skaler
etkilesimleri, olasi topoloji, ilk mumkun dongu mertebesi, eksik girdiler ve **tek** bir karar.

Dagilim: `NOT_ASSESSED` = 27, digerleri = 0. `COMPUTED` = 0.
Ayrinti: `DOKUZ_CAPRAZ_OPERATOR_CIFTI.md`, `Q52_PAIR_MATRIX.json`.

## 5. Yedi diyagram sinifi ve `D7` karsiornegi

Q51'in `D7` sinifi "capraz blok diyagrami **yok**" diyordu (`exists: False`). Q52'de ayni sinif
**dort gozlu** olarak ayristirildi: boyut koruyan UV karisimi (engellenmis, tanim duzeyinde),
boyut dusuren Yukawa kontraksiyonu (mumkun, hesaplanmamis), boyut dusuren vev katkisi (mumkun,
esik isi), ve dim-4 sektor karisimi (mumkun, hesaplanmamis). Ayrinti:
`YUKAWA_VE_FERMIYON_DONGUSU_TOPOLOJILERI.md`, `Q52_DIAGRAM_CLASSES.json`.

## 6. Vev indirgemesi: dort nesne ayri tutuldu

`V1` dim-5 tanim -> `V2` vev sonrasi dim-4 etkin etkilesim (6 yapi: 3 tur x {c^S, c^P}) ->
`V3` gercek UV karisim (`Z`, `gamma`) -> `V4` dusuk enerji eslestirmesi. **Vev indirgemesi UV
karisim kaniti olarak KULLANILMADI.** Ayrinti: `VEV_INDIRGEMESI_DIM4_ESLESTIRMESI.md`.

## 7. On kosullar: 16 kalem, 0'i tam

`NOT_SPECIFIED` = 11, `PARTIALLY_SPECIFIED` = 5, `SPECIFIED` = 0. Bunlar arasinda `C_f` tanimi ve
flavour yapisi, CP(psi), psi-paritesinin tam/kirik olmasi, `gamma_5` recetesi, evanescent taban,
EOM/IBP redundant tabani, gauge fixing ve esik kosullari vardir. Ayrinti:
`RENORMALIZASYON_ONKOSULLARI.md`, `Q52_PREREQUISITES.json`.

## 8. Q51 duzeltmesi

| Q51 iddiasi | Q52 durumu |
|---|---|
| mod-2 parite / U(1)_F / psi-paritesi iki blokta ayni | **ONAYLANDI** (4 kalem) |
| R7 tek yasaklayici kuraldir (`only_rule_forbidding = R7`) | **GERI CEKILDI** |
| R7 kinematik bir secim kuralidir | **REVIZE** (ne simetri ne kanitli kural) |
| 9/9 cift R7 ile yasak | **REVIZE** (27 cift `NOT_ASSESSED`) |
| Capraz blokta izinli cift yok | **REVIZE** (gosterilmedi) |
| Capraz blok diyagrami yok | **REVIZE** (T1 alan sayimi kayitli, sifir diverjans hesabi yok) |
| Karsiterim harici bacaklari tasimalidir | **ONAYLANDI** ama `DEFINITIONAL` |
| `cross_sector_mixing.decision = FORBIDDEN_ALL_PAIRINGS` | **DUZELTILDI** -> `NOT_ESTABLISHED` |
| psi EOM'unun ihmal edilmesi | **EKSIK BULUNDU** |

Q51 paketi **degistirilmedi** (`q51_package_modified = false`); Q51 ana karari
(`COMBINED_BASIS_PARTIAL`) capraz iddiaya dayanmadigi icin **etkilenmez**. Ayrinti:
`Q51_KARAR_DUZELTMESI.md`, `Q52_Q51_CORRECTION.json`.

## 9. Kabul edilmeyen seyler (negatif liste)

- Hicbir Z, gamma, beta, Wilson katsayisi, karisim katsayisi, anormal boyut elemani **hesaplanmadi**.
- Hesaplanmamis nicelikler "sifir" degil, **"hesaplanmamis"** olarak kaydedildi.
- Hicbir yeni etkilesim, simetri veya terim modele **eklenmedi**.
- 3x3 `C_f` boyutu, tam eleman bagimsizligi ve her turlu flavour texture **kosullu** kaldi.
- Vev indirgemesi UV karisim kaniti olarak **kullanilmadi**.
- Topoloji cizmek ile diverjans hesaplamak **karistirilmadi**.
- 36 = 27 + 9 otomatik ilan **edilmedi**.

## 10. Dosya dizini

| Dosya | Icerik |
|---|---|
| `RAPOR.md` | bu rapor |
| `R7_SECIM_KURALI_BAGIMSIZ_DENETIMI.md` | alti soru, karsi ornek CX1, topoloji T1 |
| `DOKUZ_CAPRAZ_OPERATOR_CIFTI.md` | 27 ciftlik matris ve etiketler |
| `YUKAWA_VE_FERMIYON_DONGUSU_TOPOLOJILERI.md` | yedi diyagram sinifi + kanal tablosu |
| `VEV_INDIRGEMESI_DIM4_ESLESTIRMESI.md` | V1-V4 ayrimi, 6 dim-4 yapi |
| `RENORMALIZASYON_ONKOSULLARI.md` | 16 kalem on kosul |
| `Q51_KARAR_DUZELTMESI.md` | 11 kalem duzeltme defteri |
| `PROVENANS_VE_DEGISMEZLER_Q52.md` | provenans, degismezler, olgunluk |

Makine okunur JSON'lar: `Q52_MAIN.json`, `Q52_VERDICT.json`, `Q52_R7_AUDIT.json`,
`Q52_PAIR_MATRIX.json`, `Q52_CHANNEL_TABLE.json`, `Q52_DIAGRAM_CLASSES.json`,
`Q52_VEV_REDUCTION.json`, `Q52_PREREQUISITES.json`, `Q52_Q51_CORRECTION.json`,
`Q52_NUMERIC_IDENTITIES.json`, `Q52_INVARIANTS.json`, `Q52_CLAIM_LEDGER.json`,
`Q52_COMPLETION.json`, `Q52_PROVENANCE.json`, `Q52_SOURCE_MAP.json`, `Q52_SHA256_MANIFEST.txt`.

## 11. Olgunluk

- **Muhendislik/numerik olgunluk: %93.0** (yalnizca test/provenans/kapsam kalitesi; agirligin
  %7'si gercek bir-ilmek hesabina ayrildi ve **0** puan aldi).
- **Fiziksel tamamlanma: %0.0** - Z/gamma/beta/Wilson katsayisi hesaplanmadigi surece bu deger
  **artmaz**.

## 12. Sonraki adim

`Q53-EXPLICIT-ONE-LOOP-AMPLITUDE`: secilen tek bir cift icin `gamma_5` ve evanescent semasi
sabitlenmis, `C_f` ve `Y_f` yapisi belirlenmis, dim-reg duzenleyicisi secilmis bir **acik bir-ilmek
genlik** hesabi. Girdiler saglanmadan bu hesap baslatilamaz.

---

# Kapanis

## Tamamlananlar

1. Q51'in merkezi iddiasinin **bagimsiz** denetimi: alti alt soru, bir karsi ornek (CX1) ve bir
   yapici topoloji (T1) ile R7'nin onculu/sonucu ayri ayri test edildi.
2. R7 **geri cekildi** (`WITHDRAWN_AS_STATED`); `FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS` etiketi
   **geri alindi**; yerine yeni bir kural **konmadi**.
3. 27 capraz cift (3 fermiyonik tur x 9 bosonik operator) icin tam matris: boyut, gauge, Lorentz, CP,
   psi-paritesi, etkilesimler, topoloji, eksik girdiler ve **tek** karar.
4. Yedi diyagram sinifi + dort kanal (CH1-CH4), `D7` dort gozlu olarak ayristirildi.
5. Vev indirgemesi dort ayri nesneye (V1-V4) bolundu; UV karisim kaniti olarak **kullanilmadi**.
6. 16 kalemlik renormalizasyon on kosulu matrisi (0'i tam belirtilmis).
7. Q51 duzeltme defteri: 11 kalem (4 onay, 1 geri cekme, 4 revizyon, 1 duzeltme, 1 eksik).
8. 25 capa, 11 ifadelik yokluk taramasi (hepsi 0 isabet), 21 kontrol (hepsi gecti), 31 iddia.
9. 9 onceki paket manifesti yeniden dogrulandi (**0 uyusmazlik**); Q51 paketi **degistirilmedi**.

## Kalanlar

1. Gercek bir-ilmek genlik hesabi: hicbir `Z`, `gamma`, beta veya Wilson katsayisi **hesaplanmadi**.
2. `C_f` tanimi ve flavour yapisi (3x3 boyutu dahi metinde yazili degil).
3. `CP(psi)` donusumu ve psi-paritesinin tam/kirik durumu.
4. `gamma_5` recetesi ve evanescent operator tabani (dual sektor icin zorunlu).
5. EOM/IBP redundant operator tabani; gauge fixing ve gauge bagimsizligi kontrolleri.
6. Esik eslestirmesi (`mu ~ v`) ve finite matching kosullari.
7. `D7` (dim-4 `psi fbar f`) sektorunun dim-5 operatorlerle karisim hesabi.

## Bilimsel karar

**Ana karar: `INSUFFICIENT_CANONICAL_INPUTS`.** Capraz karisimin **yasagi kanitlanmamistir**:
hicbir kurulmus simetri iki blogu ayirt etmiyor (0/27 cift `FORBIDDEN_BY_ESTABLISHED_SYMMETRY`).
Ayni boyutlu UV karisimi yalnizca *karisim matrisinin tanimi* geregi beklenmez (`DEFINITIONAL`);
bu bir simetri kaniti degildir. Boyut dusuren iki kanal (vev, Yukawa kontraksiyonu) topolojik olarak
**mumkundur** ama **hesaplanmamistir**. psi denklemi (`main.tex:2096-2102`) `-O_SM/Lambda` terimiyle
iki sektoru **EOM duzeyinde baglar**. Q51'in R7 dayanakli 9/9 yasak sonucu **dogrulanmamis** olarak
yeniden siniflandirildi; Q51 alt karari `NOT_ESTABLISHED` olarak duzeltildi, Q51 ana karari
(`COMBINED_BASIS_PARTIAL`) **etkilenmedi**.

## Mühendislik/nümerik olgunluk (%)

**%93.0** - yalnizca test/provenans/kapsam kalitesi. Agirligin %7'si gercek bir-ilmek hesabina
ayrildi ve **0 puan** aldi. Bu yuzde fizik hesabini gizlemez.

## Fiziksel tamamlanma (%)

**%0.0** - hicbir `Z`, `gamma`, beta veya Wilson katsayisi hesaplanmadigi surece bu deger **artmaz**.
Hesaplanmamis nicelikler "sifir" degil, **"hesaplanmamis"** olarak kayitlidir.

## Q53 için önerilen araştırma sorusu

**Q53-EXPLICIT-ONE-LOOP-AMPLITUDE:** `C_f`/`Y_f` yapisi, `CP(psi)`, psi-paritesi durumu, `gamma_5`
recetesi ve evanescent taban **sabitlendikten sonra**, secilen **tek bir** cift icin (ornegin
`F_d` <-> `A1`) dim-reg duzenleyicisinde acik bir-ilmek 1PI genligi hesaplanarak `1/epsilon` kutbunun
sifirdan farkli olup olmadigi belirlenebilir mi? Bu hesap yapilmadan hicbir karisim katsayisi
bildirilemez.
