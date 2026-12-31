# TR-14 - Iki-ilmek hazirligi ve eksik girdi matrisi (S10/S10B)

## Iki-ilmek diyagram siniflari

  sinif                                          yeni karsi-terim             alt-diverjans
  iki-ilmek gunes batimi (sunset)                delta h (2-loop)             1-loop kitle/alan yeniden normalize
  cift tadpole (kutu)                            delta m^2 (2-loop)           yok
  1-loop balik uzerine 1-loop                    delta lambda (2-loop)        1-loop lambda, h
  karisik operator karisimi (Phi^2 psi^2 <-> psi karisim matrisi (2-loop)     1-loop matris

## Operator karisimi

  1-loop'da 3x3 karisim (Phi^4, psi^4, Phi^2 psi^2) kapali; 2-loop'da boyut-6 operatorler (Phi^6, psi^6, Phi^4 psi^2, ...) devreye girer -> baz GENISLER

## Sema/olcek kosullari

  - MS-bar 2-loop sabitleri mevcut DEGIL (bu pakette)
  - mu_R bagimsizligi 2-loop'da O(hbar^3) kalinti verir

## Engel

  (i) psi vakum sonlu kosulu belirtilmemis, (ii) hilltop kuyrugu yeniden-normalize EDILEMEZ (boyut-6+ operatorler), (iii) 2-loop sabitleri bu calismada turetIlmedi

  KARAR: TWO_LOOP_NOT_READY

## Eksik girdi matrisi

  girdi                              durum                          b_alpha etkisi
  lambda_psi (psi^4)                 NOT_SPECIFIED                  YOK (6 lambda_psi terimi TAM IPTAL, C28/C29)
  lambda_Phi^eff (Phi^4)             RG_DERIVED (hilltop acilimi)   6 lambda_Phi/(16 pi^2)
  m_Phi^2, m_psi^2                   CANONICAL                      h m_Phi^2/m_psi^2 terimi
  h (Phi^2 psi^2)                    CANONICAL_TURETILMIS           4h terimi (baskin)
  hilltop ust-operatorler (boyut 6+) NOT_COMPUTABLE_FROM_CANONICAL_ dolayli: O(Phi^2/M_Pl^2) duzeltme; yeniden-n
  psi vakum sonlu kosulu             NOT_SPECIFIED                  YOK (RG betasi degil)
  mod merdiveni tavani Lambda_r      NUMERICAL (4096)               YOK
  sigma->0 (nokta cakismasi) limiti  NOT_COMPUTABLE                 YOK
  2-loop sabitleri                   NOT_COMPUTABLE (bu calismada t O(h^3) duzeltme

  Ozet: {'CANONICAL': 3, 'NOT_COMPUTABLE': 3, 'NOT_SPECIFIED': 2, 'toplam': 9}

  b_alpha icin gerekli TUM girdiler kanonik (lambda_psi disinda ve o
  tamamen iptal ediyor). Dolayisiyla b_alpha KOSULLU degil, TURETILMIS
  bir katsayidir - kesme (quartic truncation) icinde.
