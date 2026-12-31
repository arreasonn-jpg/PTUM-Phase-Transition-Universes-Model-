# TR-08 - b_alpha'nin fiziksel turetimi ve Q64 ile karsilastirma

## Girdiler (hepsi kanonik)

  m_Phi^2       = 6.746244e+25
  lambda_Phi^eff= 2.275591e-13
  m_psi^2       = 1.000000e+26
  h             = 3.467987e-11  (h = 2 m_psi^2/Phi_c^2 = 2 alpha m_psi^2/E_th^2)
  alpha         = 1.733994e-05
  lambda_psi    = 0.100  (BENCHMARK: kanonik deger YOK)

## Turetilen betalar

  b_V0             = 4.607322e+49
  b_alpha          = 1.281320e-17
  b_h              = 1.317677e-13
  b_lambda_Phi     = 3.813975e-24
  b_lambda_psi     = 1.139863e-03
  b_m_Phi2         = 2.254458e+13
  b_m_psi2         = 3.799544e+23
  gamma_Phi        = 0.000000e+00
  gamma_psi        = 0.000000e+00

## b_alpha

  tanim: alpha = h E_th^2/(2 m_psi^2)  =>
     b_alpha/alpha = b_h/h - b_m_psi2/m_psi^2
                   = (4h + 6 lambda_Phi - h m_Phi^2/m_psi^2)/(16 pi^2)
                   = 7.38941410e-13
     b_alpha       = 1.28131964e-17

  KRITIK: 6 lambda_psi terimi b_h ve b_m_psi2 arasinda TAM IPTAL eder.
  Bu nedenle b_alpha, kanonik olarak BELIRTILMEMIS olan lambda_psi'ye
  BAGIMSIZDIR (50 basamakta tarama, C29).

  Baskin terim 4h'dir: 4h = 1.3872e-10 ; 6 lambda_Phi = 1.3654e-12 ; h m_Phi^2/m_psi^2 = 2.3396e-11

## Q64 ile karsilastirma

  Q64 (kosullu fit) : 6.1129e-06
  Q65 (turetilmis)  : 1.281320e-17
  Oran              : 4.7708e+11
  Mutlak fark       : -6.1129e-06

  Q64 degeri gercek betanin 4.771e+11 katidir; mutlak fark -6.113e-06. Q64 yontemi b_alpha'yi mu_R'ye bagimli uretir (asagidaki tarama) -> bir beta fonksiyonu DEGILDIR; kesilmis tek-ozdeger CW ansatz'inin fit parametresidir.

## Q64 yonteminin mu_R taramasi (beta olmadiginin KANITI)

  mu_R                       b_m2          b_alpha  2-param artik
  1.0000e+11         9.198119e+24     1.449504e-06     2.4192e-03
  1.0000e+12         1.595220e+25     4.731215e-06     3.5080e-03
  1.4107e+12         1.791727e+25     6.112985e-06     3.6700e-03
  1.0000e+13         5.961654e+25     9.245176e-05     3.2079e-02
  1.0000e+14        -3.381599e+25     1.236218e-05     1.8167e-02

  Gercek bir beta fonksiyonu semaya bagli olabilir, ancak bu denli
  serbest degildir. Bu deger, kesilmis ansatz'in FIT PARAMETRESIDIR.

## Sema/olcek bagimliligi (dogru sema icinde)

  - 1-loop + gamma^(1)=0 icin MS ve MS-bar aynidir (1-loop'da sema farki yok).
  - Yuksek mertebede (2-loop) fark olur; bu pakette 2-loop sabitleri YOK.
  - b_alpha/alpha = 7.39e-13, yani alpha 1 e-katinda 7.39e-13 goreli kayar.

## Etiketler

  Q64_b_alpha              Q64_FIT_PARAMETER (beta degil)
  b_V0                     DERIVED
  b_alpha                  DERIVED
  b_alpha_kapali_form      DERIVED
  b_h                      DERIVED
  b_lambda_Phi             DERIVED
  b_lambda_psi             CONDITIONALLY_DERIVED (lambda_psi kanonik degil)
  b_m_Phi2                 DERIVED
  b_m_psi2                 DERIVED
  gamma                    DERIVED (1-loop: 0)
