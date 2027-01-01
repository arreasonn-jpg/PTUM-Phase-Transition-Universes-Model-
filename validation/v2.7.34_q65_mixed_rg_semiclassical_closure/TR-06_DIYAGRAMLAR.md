# TR-06 - 1-loop diyagram envanteri ve acik diverjanslar (S3)

## Master integraller (Euclidean, olcek 1/(8 pi^2) int k^3 dk)

  tadpole: 1.0*(0.0625*Lambda**2 + 0.125*m1**2*log(m1) - 0.0625*m1**2*log(Lambda**2 + m1**2))/pi**2
  standart kapali form dogrulandi: True
  ln(Lambda) katsayisi: -m^2/(8 pi^2)
  balik  : ln(Lambda) katsayisi = 1.2665147955e-02  (beklenen 1/(8 pi^2) = 1.2665147955e-02)
  (log Lambda^2 basina degerler 2 katidir; konvansiyon JSON'da kayitli)

## Diyagram tablosu

  id   topoloji                               dis alanlar        simetri  diverjans                    karsi-terim
  ----------------------------------------------------------------------------------------------------------------------
  D1   psi-psi 2-nokta, Phi-dongu tadpole     psi psi            1/2      h m_Phi^2/(16 pi^2) ln L     d m_psi^2
  D2   psi-psi 2-nokta, psi-dongu tadpole     psi psi            1/2      6 lS m_psi^2/(16 pi^2) ln L  d m_psi^2
  D3   Phi-Phi 2-nokta, psi-dongu tadpole     Phi Phi            1/2      h m_psi^2/(16 pi^2) ln L     d m_Phi^2
  D4   Phi-Phi 2-nokta, Phi-dongu tadpole     Phi Phi            1/2      6 lP m_Phi^2/(16 pi^2) ln L  d m_Phi^2
  D5   psi-psi 2-nokta p^2 kanali             psi psi            -        YOK: 1-loop oz-enerji tadpol YOK
  D6   Phi-Phi 2-nokta p^2 kanali             Phi Phi            -        YOK (ayni gerekce)           YOK
  D7   Phi^4 balik (s/t/u)                    Phi x4             1/2 x3   36 lP^2/(32 pi^2) ln L       d lP
  D8   Phi^4 balik (psi dongulu)              Phi x4             1/2      h^2/(16 pi^2) ln L           d lP
  D9   psi^4 balik (Phi dongulu)              psi x4             1/2      h^2/(16 pi^2) ln L           d lS
  D10  Phi Phi psi psi: (t,u) Phi-psi ic      Phi Phi psi psi    1 x2     2 h^2/(16 pi^2) ln L         d h
  D11  Phi Phi psi psi: s-kanal psi dongusu   Phi Phi psi psi    1/2      6 h lS/(16 pi^2) ln L        d h
  D12  Phi Phi psi psi: s-kanal Phi dongusu   Phi Phi psi psi    1/2      6 h lP/(16 pi^2) ln L        d h

## Gerekce

  Diyagram sayimi S4'un sembolik cozumuyle TERIM TERIM ortusur: 4h^2 (D10 + u-donusu x2), 6h lS (D11), 6h lP (D12).

## Onemli nokta

  D5 ve D6 (p^2 kanali) YOKTUR: 1-loop oz-enerji tadpole-tipidir.
  Bu, gamma^(1) = 0 demektir ve TR-03'teki dejenerasyonu cozer.
