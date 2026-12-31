# TR-01 Kaynak Denetimi (Bolum III)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## Amac

psi sektorunun renormalizasyon yapisini kanonik metinde konumlandirmak. Her
girdi icin konum (main.tex satiri), matematik tanim, kanit duzeyi ve eksik
bilgi kaydedildi. On girdi zorunludur.

## Tablo

| No | Girdi | Durum | main.tex | Not |
|---|---|---|---|---|
| R01 | psi renormalizasyon olcegi mu_R | KAPSAM_DISI | 300 | mu_R yalnizca Phi sektorunun CW potansiyelinde gecer (S2'de dogrulanir); psi sektorunun kendi olcegi yok. |
| R02 | psi alan normalizasyonu Z_psi | KANONIK_SESSIZ | - | Kanuniki kinetik terim 1/2(dpsi)^2; karsi-terim/alan yeniden normalizasyonu metinde yok (Z=1 varsayimi). |
| R03 | psi kutlesi m_psi | KANONIK | 1242 | m_psi = 1e13 GeV kanonik sabit listesinde. |
| R04 | psi oz-etkilesimi lambda_psi | OPERATOR_KANONIK_DEGER_BENCHMARK | 358 | Operator Lagrangiyen'de var (lambda_psi psi^4/4) ancak deger yalnizca 'quoted benchmark' olarak ~0.1; kanonik deger YOK. |
| R05 | Phi-psi etkilesim katsayisi | KANONIK | 414 | alpha = (E_th/Phi_c)^2 kanonik sabitlerle tanimli; Phi^2 psi^2 katsayisi alpha m_psi^2/(2 E_th^2). |
| R06 | psi-SM baglasimi | YOK | 280 | Lagrangiyen'de psi'nin SM operatorlerine baglasimi tanimli degil. |
| R07 | operator karisim matrisi | TANIMSIZ | - | psi operator bazisi ve karisim matrisi hicbir kanonik metinde yok. |
| R08 | karsi-terimler (psi) | TANIMSIZ | 5258 | psi sektoru icin karsi-terim listesi/tanimi yok. |
| R09 | renormalizasyon semasi | KISMI | 320 | MS-bar (c_i = 3/2) yalnizca Phi CW potansiyeli icin belirtilmis; psi sektorunun semasi tanimsiz. |
| R10 | referans fiziksel gozlenebilir (psi) | TANIMSIZ | - | psi kutlesini fiziksel olarak sabitleyen bir kosul (kutup kutlesi vb.) tanimli degil. |

Ozet: tanimsiz veya kapsam-disi = 4 ; benchmark = 1.
Dallanma: **A3+B** (olcek yalnizca Phi sektorune ait -> Dal A3; sonlu kosullar
eksik -> Dal B kosullu aileler).

## Sonuc

psi sektorune kanonik bir mu_R atanamaz. Bu bir "hesaplanamadi" sonucu degil,
kanonik metnin bir EKSIKLIGIDIR ve raporda oyle isaretlenmistir. Bu nedenle
Dal A1/A2 (kanonik olcek bulundu) yollari KAPALIDIR; Dal A3 + Dal B izlenir.

## Ayrim (korunmustur)

mu_R SECMEK, sonlu karsi-terimleri BELIRLEMEK degildir. Ayni mu_R icin iki
farkli sonlu kosul farkli gozlenebilir verir (kontrol C22; kanit
Q64_SCALE_FAMILIES.json alan i ayni_mu_farkli_sonlu_kosul_farki).
