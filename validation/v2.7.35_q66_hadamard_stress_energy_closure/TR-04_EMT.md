# TR-04 - Stres-enerji tensou, iz kimligi ve karsi-terimler (S3)

## Nokta-ayirma operatoru

  D_munu' = (1/2)(nabla_mu nabla'_nu + nabla_nu nabla'_mu) - (1/2) g_munu' (nabla_alpha nabla'^alpha + m^2) + xi (g_munu' Box - nabla_mu nabla_nu + G_munu)

## Kovaryant korunum

  Sabit kutle     : rhodot + 3H(rho+p) = 0 TAM saglandi (C19)
  Zaman bagimli   : kalinti = phi(t)**2*Derivative(m2(t), t)/2

  Sabit kutlede korunum, EMT'nin varyasyondan dogru turetildiginin KANITIDIR. Zaman bagimli kutlede kalan terim Phi-psi aktarim kaynagidir (S6).

  UYARI (S3'te yakalanan hata): nabla_i nabla_i phi^2 = 0 varsayimi korunumu
  BOZAR; dogru baglanti terimi -2 a^2 H phi phidot'tur.

## Iz kimligi

  iz = -rho + 3p  (EOM kullanildiktan sonra):
    T = (6xi-1)[-phidot^2 + xi R phi^2] + (6xi-2) m^2 phi^2
  Konformal limit (m=0, xi=1/6): m=0, xi=1/6 -> iz = 0 (DOGRULANDI)
  Duz uzay, xi=0 kontrolu: iz = phidot^2 - 2 m^2 phi^2

  NOT: onceki taslakta bu kimlik 'phidot^2' isaretiyle yazilmisti;
  S3 turetimi yeniden kontrol edildi ve isaret DUZELTILDI (C21).

## Karsi-terim siniflari

  Lambda^2 G_munu        : Newton sabiti; sonlu parca SEMAYA BAGLI
  Lambda^4 g_munu        : kozmoloji sabiti; sonlu parca SEMAYA BAGLI
  ln Lambda * a1         : R g_munu / G_munu; iz anomali ile FIXLENIR
  ln Lambda * a2         : Weyl^2 / Euler / BoxR; anomali katsayilari (SEMA-BAGIMSIZ)
  m^2 ln Lambda g_munu   : kutle karsi-terimi; <psi^2>_ren ile iliskili

  Kural: sema-BAGIMSIZ olan yalnizca ln Lambda * a1 ve ln Lambda * a2
  katsayilaridir (anomali). Lambda^4 ve Lambda^2 G siniflari ile m^2 ln Lambda
  sinifinin SONLU parcalari semaya BAGLIDIR -> S8'in konusudur.
