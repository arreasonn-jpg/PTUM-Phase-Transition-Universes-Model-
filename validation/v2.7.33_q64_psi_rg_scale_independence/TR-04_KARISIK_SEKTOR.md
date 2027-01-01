# TR-04 Karisik Phi-psi Sektoru (Bolum IV, Dal D)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Sektor yapisi

    m_eff^2(Phi) = m_psi^2 (alpha Phi^2/E_th^2 - 1),   alpha = (E_th/Phi_c)^2

alpha kanonik sabitlerle TANIMLIDIR; bagimsiz bir baglasim degildir. Bu
nedenle karisik sektor yalnizca alpha*m_psi^2 kombinasyonunu gorur ve tek
calisma parametresi (b_m2) yetmez.

## 2. Test noktalari (m_eff^2 > 0 bolgesi)

| Phi/Phi_c | dV/dlnmu | dV/dm^2 |
|---|---|---|


## 3. Kac parametre gerekiyor?

- Tek parametre (b_m2): artik = **0.029801** (kesme duzeyi lam/16pi^2 ~ 2e-4'un
  cok uzerinde) -> YETMIYOR.
- Iki parametre (b_m2, b_alpha): artik = **0.003670** (5 kattan fazla iyilesme,
  ancak tam kapanma yok).
- Gerekli b_alpha ~ **6.11298e-06**.

Bu b_alpha bir KOSULDUR (kapanis icin gerekli deger), kanonik sektorden
TURETILMIS bir deger DEGILDIR. Raporda bu ayrim korunmustur.

## 4. Dal D: eksik girdi siniflandirmasi

| Girdi | Durum | Turetim | Sifir doldurma |
|---|---|---|---|
| b_lambda_psi (oz-etkilesim) | DIS_INPUT | KANONIK SEKTORDEN TURETILEMEZ | HAYIR |
| b_m2psi (kutle) | DIS_INPUT | KANONIK SEKTORDEN TURETILEMEZ | HAYIR |
| gamma_psi (alan anomal boyutu) | DIS_INPUT_1LOOP_SIFIR | 1-loop'da O(lam^2) -> 0; 2-loop degeri hesaplanmadi | SIFIR=1-LOOP SONUCU (gerekce var) |
| b_h (Phi^2 psi^2 katsayisi) | HESAPLANAMAZ | Karisik 4-nokta diverjansi; kanonik metinde karsi-terim yok | HAYIR (sembolik h) |
| karisim matrisi (Phi^2 psi^2 <-> psi^4) | HESAPLANAMAZ | operator bazisi tanimsiz (S1 R07) | HAYIR |
| SM baglasim betalari | KAPSAM_DISI | psi-SM baglasimi kanonik metinde yok (S1 R06) | HAYIR |
| egrilik baglasimi xi (R psi^2) | YOK | kanonik Lagrangiyen'de xi terimi yok | HAYIR |

Hicbir girdi sifirla doldurulmadi. "gamma = 0" istisnasi 1-loop'un KENDI
sonucudur (O(lam^2)) ve gerekcesi tabloda yazilidir.

## 5. Sonuc

Karisik sektor KISMI'dir. Bu, psi sektorunun tek basina (psi^4 + m^2 psi^2)
1-loop'da kapanabildigi, ancak Phi ile baglandigi anda ek bir kanonik olmayan
girdi gerektirdigi anlamina gelir.
