# TR-09 - Phi geri tepme zinciri ve gecerlilik araligi (S7)

  Sema: main.tex eq:veff (V_0(1-exp(-lam Phi^2/Mpl^2)) + CW, n_psi=1, c=3/2, mu_R=E_th)

## Zincir

  halka                                        durum              sonuc
  psi vakum enerjisi -> V_eff                  hesaplandi         |V_cw|/V_0 <= 1.3e-12 (Phi<=3 Phi_c)
  V_eff -> Phi_c kaymasi                       hesaplandi (sembol bir-ilmekte dV_cw/dPhi|_{Phi_c} = 0 -> dPhi_c/Phi_c = 0
  Phi_c -> alpha=(E_th/Phi_c)^2 kaymasi        turetilmis         dalpha/alpha = -2 dPhi_c/Phi_c = 0 (bir-ilmek, bu sema)
  V_eff -> yuvarlanma hizi (3H Phi_dot = -V_ef hesaplandi         egim orani <= 2.0e-11
  kayma -> gozlemlenebilirler (n_s, r, ...)    EKSIK              bu pakette hesaplanmadi; gozlemlenebilir iddiasi YOK

## Sayisal tablo

   Phi/Phi_c m_eff^2/m_psi^2     |V_cw|/V_0   |V_cw'|/|V'|
        1.00         -0.000       0.00e+00       tanimsiz
        1.25          0.562       7.96e-15       1.45e-12
        1.50          1.250       3.73e-14       3.10e-12
        2.00          3.000       2.03e-13       7.24e-12
        3.00          8.000       1.34e-12       1.98e-11

  Kritik nokta (Phi=Phi_c): m_eff -> 0 limitinde m^4(ln - 3/2) -> 0 ve
  TUREVI de 0'dir; dolayisiyla bir-ilmekte dPhi_c/Phi_c = 0 (C38).
  Bu bir KORUMA (protection) sonucudur: esik bir-ilmekte kaymaz.

## Sema bandi (kritik uyari)

  adyabatik Hadamard rho_ren : 2.33e-10 m_psi^4
  kanonik CW/MS rho          : 2.03e+51 GeV^4
  oran                       : 8.70e+08

  Hadamard/adyabatik semada rho_ren ~ 0 cikar; kanonik CW/MS semada O(m^4/64pi^2) cikar. Ikisi de ayni fiziksel durumun farkli CARPANLARIDIR.

## Gecerlilik araligi

  Neden kucuk: V_0 = 1e64 GeV^4, m_psi = 1e13 GeV, mu_R = E_th = 1e16 GeV -> log kucuk
  Kosullar:
    - |Phi| <= 3 Phi_c (test edilen aralik)
    - tek ilmek (2-ilmek HAZIR DEGIL, S9)
    - adiyabatik kutle degisimi (S4 adyabatik tabani)
    - sikistirilmis (Hadamard olmayan) durumlar HARIC (S5/C34)
    - m_eff^2 > 0 bolgesi; Phi < Phi_c'de CW tanimsiz (tachyonik)

  Kucuk geri tepme YALNIZCA bu parametre/durum araliginda gecerlidir; sonlu renormalizasyon kosulu bulunmadigi icin 'rho_psi = 0' OKUNAMAZ (S8).
