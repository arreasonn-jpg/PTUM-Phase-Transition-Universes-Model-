# TR-02 Dallanma (Bolum III-X)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

Bolum bazinda dallanma kararlari ve gerekceleri.

| Bolum | Izlenecek dal | Karar | Gerekce |
|---|---|---|---|
| III | A1/A2/A3 | **A3** | Kanonik mu_R yok (TR-01) |
| III | B (R1/R2/R3) | **B** | Sonlu kosullar eksik; benchmark kanoniklestirilmedi |
| IV | C (turet) | **denendi** | Naif yol mu_R'ye bagimli gorunur calisma verdi |
| IV | D (siniflandir) | **D** | 7 girdi siniflandirildi, sifir doldurma yok |
| V | E (olcek testi) | **E** | Alan-bagimli kalinti makine hassasiyetinde sifir |
| VI | F (sorunlu terim) | uygulanmadi | Kalinti sinir icinde; F'e gerek kalmadi |
| VI | G (0.95 = sinir orani) | **G** | r_max/r_min = Lambda/(100 Hcal) = 0.9460 |
| VI | H1/H2 (UV hedefleri) | onerildi | Pencere icin Lambda/Hcal >= 1e3 onerilir |
| VII | Tablo | **yapildi** | 24 satir, 5 izinli etiket |
| VIII | I (KISMI) | **I** | Iz kimligi tam; sektor korunumu kosullu |
| IX | K / L | **L** | Zincir halka 1'de kopuk |
| X | yeniden uretim | **yapildi** | Bit-bit; ayni sayisal sema sinirlamasi ile |

Not: "Dallanma" burada bir zorunluluk degil, kanit durumuna gore secim
anlamindadir; her dal bir onceki dalin BASARISIZLIK kaniti ile acilmistir.
