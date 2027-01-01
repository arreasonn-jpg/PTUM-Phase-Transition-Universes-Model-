# TR-07 - Iki-alan 1-loop RG sistemi (S4)

  Normalizasyon: V = mP2 Phi^2/2 + lP Phi^4/4 + mS2 psi^2/2 + lS psi^4/4
                     + h Phi^2 psi^2/4

## Turetilen beta fonksiyonlari (SEMBOLIK, tam)

  b_mP2   = (h*mS2 + 6*lP*mP2)/(16*pi**2)
  b_mS2   = (h*mP2 + 6*lS*mS2)/(16*pi**2)
  b_lP    = (h**2 + 36*lP**2)/(32*pi**2)
  b_lS    = (h**2 + 36*lS**2)/(32*pi**2)
  b_h     = h*(2*h + 3*lP + 3*lS)/(8*pi**2)
  vakum  = (-mP2**2 - mS2**2)/(32*pi**2)

## Dogrulamalar

  - Tek-alan limiti (h=0): b_l = 36 l^2/(32 pi^2) = 18 l^2/(16 pi^2)
    -> (lam/4) phi^4 literatur sonucu ile AYNI (C23).
  - Diyagram sayimi (TR-06) ile terim terim ortusme:
      4h^2 (D10 + u-donusu) + 6h lS (D11) + 6h lP (D12)
      -> b_h = h(2h+3lP+3lS)/(8 pi^2) = (4h^2 + 6h lP + 6h lS)/(16 pi^2).
  - Cok noktali RG testi (gamma=0):

      nokta ['1', '2', '0.1', '0.2', '0.01']               F yayilimi 3.29e-15
      nokta ['3', '0.5', '0.05', '0.3', '0.02']            F yayilimi 8.29e-16
      nokta ['1e+26', '1e+26', '2.28e-13', '0.1', '3.47e-11'] F yayilimi 0.00e+00

## gamma = 0 gerekcesi

  D5/D6: 1-loop oz-enerji tadpole-tipi

## Etiketler

  b_V0                       DERIVED
  b_h                        DERIVED
  b_lP                       DERIVED
  b_lS                       DERIVED
  b_mP2                      DERIVED
  b_mS2                      DERIVED
  gamma_Phi                  DERIVED
  gamma_psi                  DERIVED
  hilltop_ust_operatorler    NOT_COMPUTABLE_FROM_CANONICAL_INPUTS

## KISIT

  Hilltop potansiyeli exp(-lam Phi^2/M_Pl^2) YENIDEN-NORMALIZE EDILEMEZ.
  Bu cozum, quartic KESME (m^2 Phi^2/2 + lam Phi^4/4) icinde gecerlidir;
  boyut-6+ operatorlerin betalari NOT_COMPUTABLE_FROM_CANONICAL_INPUTS.
