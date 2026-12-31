# TR-14 Dallanma Gunlugu (Bolum XIV)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

| # | Bolum | Karar | Kanit | Sonuc |
|---|---|---|---|---|
| 1 | III | Dal A3 | Q64_SOURCE_AUDIT.json | psi icin kanonik mu_R yok (KAPSAM_DISI) |
| 2 | III | Dal B | Q64_SCALE_FAMILIES.json | R1/R2/R3, hepsi CONDITIONAL_SCHEME |
| 3 | IV | Dal C denendi | Q64_BETA_FUNCTIONS.json | Naif cozum mu_R'ye bagimli -> BASARISIZ |
| 4 | IV | Dal D | Q64_DAL_D.json | 7 girdi siniflandirildi, sifir doldurma yok |
| 5 | IV | Sembolik | Q64_SYMBOLIC_CHECK.json | Kapali form + leading-log ozdesligi |
| 6 | IV | Karisik sektor | Q64_MIXED_SECTOR.json | 1 parametre yetmiyor; b_alpha KOSUL |
| 7 | V | Dal E | Q64_SCALE_INDEPENDENCE.json | Alan-bagimli kalinti ~1e-13 |
| 8 | V | Vakum | Q64_SCALE_INDEPENDENCE.json | beta_V0 = m^4/(32 pi^2) |
| 9 | VI | Dal G | Q64_POINT_SPLITTING_WINDOW.json | 0.95 = sinir orani, pencere YOK |
| 10 | VII | Tablo | Q64_FINITE_COUNTERMS.json | 24 satir, 5 etiket |
| 11 | VIII | Dal I | Q64_CONSERVATION.json | Iz kimligi tam; sektor KISMI |
| 12 | IX | Dal L | Q64_BACKREACTION.json | Zincir halka 1'de kopuk |
| 13 | X | Yeniden uretim | Q64_Q63_REPRODUCTION.json | Bit-bit; ayni sema sinirlamasi |
| 14 | XI | Testler | tests/...q64...py | 27 adlandirilmis test |
| 15 | XII | Matris | Q64_DECISION_MATRIX.json | 12 satir; genel karar kosullu |

Geri donus noktalari: Dal C'nin basarisizligi (adim 3) bu kampanyanin en
belirleyici adimidir; bu olmadan beta'lar "turetilmis" gibi sunulabilirdi.
Adim 6'da iki parametrenin de tam kapatmadigi goruldu ve bu bir bulgu olarak
korundu (ortalama alinmadi).
