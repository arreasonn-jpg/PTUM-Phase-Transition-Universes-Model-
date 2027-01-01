# TR-05 - Operator envanteri ve boyut analizi (S2)

  Alan boyutlari: [Phi] = [psi] = 1 (kutle)

  operator                boy katsayi                                        durum         
  --------------------------------------------------------------------------------------------
  Phi^2                     2 m_Phi^2 (hilltop egriligi)                     KANONIK       
  psi^2                     2 m_psi^2                                        KANONIK       
  Phi^4                     4 lambda_Phi^eff = 2 V_0 lambda_Phi^2/M_Pl^4     KANONIK_TURETILMIS
  psi^4                     4 lambda_psi (BENCHMARK; kanonik YOK)            BENCHMARK     
  Phi^2 psi^2               4 h/4 = alpha m_psi^2/(2 E_th^2) = m_psi^2/(2 Ph KANONIK       
  Phi^3 psi                 5 yok                                            KANONIK_DEGIL 
  Phi psi^3                 5 yok                                            KANONIK_DEGIL 
  Phi psi                   2 yok                                            YASAK         
  (dPhi)^2, (dpsi)^2        4 1/2 (kanonik)                                  KANONIK       
  dPhi dpsi                 4 yok                                            YASAK         

## Siniflandirma (EOM / IBP / simetri / alan yeniden tanimlama)

  EOM-indirgenebilir         Phi^2 Box Phi, psi^2 Box psi, Box(Phi^2) -> BAZDAN CIKAR
  IBP-iliskili               Phi^3 d^2 Phi, dPhi dpsi Box kenarlari   -> BAZDAN CIKAR
  Simetri-yasak              Phi psi, dPhi dpsi, tek sayida psi       -> YASAK
  Alan yeniden tanimlama     Phi -> Phi(1+c psi^2)                    -> KULLANILMAZ
  BAGIMSIZ baz               Phi^4, psi^4, Phi^2 psi^2                -> BAZ (3 eleman)

## Kritik yapisal sonuc

  Kanonik Phi-psi sektoru BAGIMSIZ baglasim icermez: h = 2 m_psi^2/Phi_c^2 ve alpha = (E_th/Phi_c)^2 TANIMDIR. Bu nedenle 'b_alpha' bagimsiz bir betayi degil, turetilmis bir kombinasyonu ifade eder (S5).

  h = 2 m_psi^2/Phi_c^2 = 3.467987e-11
  lambda_Phi^eff = 2 V_0 lambda_Phi^2/M_Pl^4 = 2.275591e-13
  m_Phi^2 = 2 V_0 lambda_Phi/M_Pl^2 = 6.746244e+25

  Yani Phi-psi karisik sektorde BAGIMSIZ bir baglasim YOKTUR;
  'alpha' bir TANIMDIR ve b_alpha turetilmis bir kombinasyondur.
  Bu, Q64'un 'b_alpha bagimsiz bir beta olabilir mi?' sorusunun
  matematiksel cevabidir: HAYIR, turetilmis bir niceliktir.
