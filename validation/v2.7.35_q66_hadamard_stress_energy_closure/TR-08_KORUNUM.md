# TR-08 - Kovaryant korunum ve psi<->Phi aktarimi (S6)

## Klasik kimlik (sayisal dogrulama)

  rho_dot + 3H(rho+p) = (1/2) mdot^2 <psi^2>

       t    drho/dt (ham) (1/2)mdot^2<psi2>    bagil sapma
    10.0      3.48254e-01      3.48200e-01        1.5e-04
    15.0      1.49855e-01      1.49809e-01        3.0e-04
    20.0      5.85905e-02      5.85687e-02        3.7e-04

  Sapmalar 1e-4 mertebesi -> klasik aktarim kimligi dogrulandi (C35).

## Renormalize seviyede kimlik

  RENORMALIZE niceliklerde ek KARSI-TERIM AKISI gerekir: rho_ren ~ 0 iken <psi^2>_ren != 0 olabilir (bu modelde oluyor), dolayisiyla 'kaynak = (1/2)mdot^2<psi^2>_ren' YANLIS olur. Bu, Q65'in klasik sembolik kimliginin kuantum versiyona KOSULSUZ tasinamayacagini gosterir.

  Olculen: rho_ren bu pencerede ~ 0 iken <psi^2>_ren ~ 1e-8..1e-10
  mertebesindedir. Yani 'kaynak = (1/2) mdot^2 <psi^2>_ren' ifadesi
  KARSI-TERIM AKISI olmadan YANLISTIR (C35b, C35c).
  Bu, Q65'in klasik sembolik kimliginin kuantum versiyona KOSULSUZ
  tasinamayacagini gosterir.

## Toplam vs sektor

  Toplam : zaman bagimli kutlede bile TOPLAM (alan + kutle kaynagi) korunur
  Sektor : psi sektoru tek basina korunmaz; kaynak (1/2) mdot^2 <psi^2>

## Q57/Q62/Q63/Q64/Q65 artiklari (AYRI; ORTALAMA YOK)

  Q57.1    : enerji aktarim konvansiyonu yeniden turetildi (klasik kimlik)
  Q62      : -0.095
  Q63      : [25.869, 2.7418]
  Q64      : 9.435
  Q65      : toplam korunum sembolik sifir (klasik)
  karar    : HICBIRI ortalanmadi. Q62 farkli normalizasyonda; Q63/Q64 cifti kendi icinde tutarli (oran 9.435); Q65 kimligi klasiktir ve renormalize versiyona kosulsuz tasinamaz.

## Vakum varsayimi <psi psidot> = 0

  Gecerli  : (i) duz uzayda zaman-tersinir simetrik durumlar, (ii) duragan/termal durumlar, (iii) sabit kutle fazlari
  Gecersiz : kutlenin hizla degistigi (adiyabatik olmayan) fazlar ve sikistirilmis durumlar; orada aktarim SIFIR DEGIL
