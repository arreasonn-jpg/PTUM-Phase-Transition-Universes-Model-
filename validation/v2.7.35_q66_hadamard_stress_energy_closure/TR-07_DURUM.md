# TR-07 - Kuantum durum bagimliligi (S5)

Uc durum karsilastirildi (ayni model, ayni gozlem zamani):

  (i)   4. mertebe adyabatik baslangic (Hadamard)
  (ii)  2. mertebe adyabatik baslangic (Hadamard, farkli durum)
  (iii) sikistirilmis durum r=0.5 (Hadamard DEGIL)

  durum                   rho_ren(N=1024)  rho_ren(N=2048)
  adyabatik4                  -7.2760e-12       2.3283e-10
  adyabatik2                  -1.4552e-11       2.3283e-10
  sikistirilmis_r0.5           2.3693e+04       3.7856e+05

  <psi^2>_ren: (i) 5.6190e-10 ; (ii) 5.7054e-10  (ikisi de merdiven-bagimsiz)

## Yorum

  - (i) ve (ii) AYNI Hadamard UV yapisini paylasir (W kuyrugu farkli),
    ikisi de merdiven-bagimsizdir ve olculebilir bicimde FARKLIDIR.
    => durum bagimliligi gercektir, ama UV yapisi evrenseldir.
  - (iii) sikistirilmis durum: 1024 -> 2048 arasinda rho_ren 15.0 kat
    BUYUR -> merdivene BAGIMLI -> fiziksel vakum olarak KABUL EDILMEDI.

  Bu, 'sikistirilmis durumlar fiziksel degildir' demek degildir; yalnizca
  bu paketin cikarma semasinda (adyabatik siparis 4) UV-davranisi kontrol
  edilemedigi icin SAYISAL OLARAK KULLANILMADI.
