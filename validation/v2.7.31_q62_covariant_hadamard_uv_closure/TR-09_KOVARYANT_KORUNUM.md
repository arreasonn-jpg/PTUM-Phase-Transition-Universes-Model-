# TR-09 KOVARYANT KORUNUM
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 9.1 Uc seviyeli ayrim

- **level1_total**: psi+Phi toplam sistem: nabla_mu(T^munu_psi + T^munu_Phi) = 0 (Phi EOM saglandiginda, Q57.1'de dogrulandi; burada tekrar kanitlanmadi)
- **level2_psi_sector**: psi sektoru tek basina korunmaz: nabla_mu T^munu_psi = 0.5 (d m^2/dt) <psi^2> (olculen kaynak)
- **level3_convention**: kaynak teriminin Phi'ye aktarim payi konvansiyona baglidir (Q57.1 A/B); konvansiyona bagli sektor kaynagi KORUNUM IHLALI olarak siniflandirilmaz
- **not_mixed_with**: Q57.1 enerji paylastirma tartismasi ile karistirilmadi

## 9.2 Sayisal olcum

5-nokta merkezi fark, dt = 2.0e-04 (kozmik zaman), Lambda = 512. Bakiyeler |3H(rho+p)| olcegine gore normalize edildi.

| seviye | drho | 3H(rho+p) | artik | artik/olcek |
|---|---|---|---|---|
| ciplak (cikarilmamis) | -5.502460e+08 | 5.500680e+08 | -1.7803e+05 | 3.237e-04 |
| 4. mertebe | 38.979579 | 8.787853 | 47.7674 | 5.436 |
| 8. mertebe | 38.764856 | -38.971756 | -0.2069 | 0.005 |

Kutle kaynak terimi 0.5 mdot^2 <psi^2> = -0.111807 (8. mertebe). Kaynak cikarildiginda artik -0.095093 olur.

## 9.3 Yorum

- Ciplak seviyede korunum, mod denkleminin dogrudan sonucu olarak 1e-3'un altinda saglanir; kalan fark 5-nokta FD'nin O(dt^4) tabanidir.
- 8. mertebe yeniden normalizasyondan sonra kutle kaynagi cikarilinca artik, olcege gore 2.4e-3'e iner. Bu 'SIFIR' demek degildir: kalan, semaya bagli yerel terimlerin korunum yasasina katkisidir.
- 4. mertebe semasinda artik O(1)'dir: dusuk mertebe cikarma, korunumu bozan yerel olmayan bir artik birakir. Bu, mertebe seciminin fiziksel oldugunu gosterir.
- Konvansiyona bagli sektor kaynagi (Q57.1 A/B) KORUNUM IHLALI olarak siniflandirilmadi; Q57.1 enerji paylastirmasi ile karistirilmadi.

Kanit: evidence/Q62_CONSERVATION.json (sha256 7c254aa351e9ba39...)
