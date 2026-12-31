# TR-15 - Karar matrisi (12 satir)

  id    baslik                             durum                 
  ----------------------------------------------------------------------------
  M01   psi tek-sektor 1-loop RG           CLOSED                
  M02   Phi-psi karisik 1-loop RG          CLOSED                
  M03   b_alpha'nin fiziksel turetimi      CLOSED                
  M04   operator karisim matrisi           PARTIAL               
  M05   vakum enerjisi betasi              CLOSED                
  M06   vakum sonlu kosulu                 NOT_CLOSED            
  M07   nokta-ayirma / UV penceresi        NOT_CLOSED            
  M08   <psi^2>_ren                        CONDITIONALLY_CLOSED  
  M09   <T^{psi}_munu>_ren                 NOT_CLOSED            
  M10   kovaryant korunum                  PARTIAL               
  M11   Phi geri tepmesi                   NOT_CLOSED            
  M12   iki-ilmek hazirligi                NOT_CLOSED            

## Gerekceler

  M01 (CLOSED):
      Q64'te kosullu idi; Q65'te topsuz cikarma (subtraction) ile etkin potansiyel farki RG-degismez oldugu KANITLANDI; beta'lar S1'de bagimsiz yeniden turetildi ve beta-on-tree yontemi dogrulandi (C05,C06,C09).

  M02 (CLOSED):
      S4: 2x2 kutle matrisi -> 5 beta tam sembolik turetildi; diyagram sayimi (S3) terim terim ortusuyor; cok noktali RG testi 1e-15 (C25). KISIT: hilltop kuyrugu (boyut-6+) disarida.

  M03 (CLOSED):
      b_alpha = 1.2813e-17 TURETILDI; lambda_psi'den BAGIMSIZ (C28,C29); Q64'un 6.1e-6 degeri 4.771e+11 kat buyuk ve mu_R'ye bagimli (C31) -> beta DEGIL, fit parametresi.

  M04 (PARTIAL):
      1-loop 3x3 karisim (Phi^4, psi^4, Phi^2 psi^2) beta'lardan OKUNUYOR; ancak matris formu (anomali boyutu matrisi) ayrica yazilmadi; boyut-6 operatorler YOK.

  M05 (CLOSED):
      b_V0 = (m_Phi^4 + m_psi^4)/(32 pi^2) sembolik (C26)

  M06 (NOT_CLOSED):
      FINITE_CONDITION_NOT_SPECIFIED (C34); R1/R2/R3 aileleri (C35)

  M07 (NOT_CLOSED):
      Lambda/Hcal = 94.59 < 100; pencere YOK (C37,C38)

  M08 (CONDITIONALLY_CLOSED):
      vakum kosuluna bagli; R2 ile belirlenebilir (S6)

  M09 (NOT_CLOSED):
      halka 1 kirik (S9): sonlu kosul + pencere yok

  M10 (PARTIAL):
      TOPLAM korunum sembolik TAM (C40-C42); SEKTOR bazinda kaynak Q = (h/2)Phi^2 psi psidot; sayisal kalintilar cozunurluk+uretim kaynakli (C43,C44)

  M11 (NOT_CLOSED):
      ilk kirik halka 1 (C46); kucukluk araligi kaydedildi (C47)

  M12 (NOT_CLOSED):
      TWO_LOOP_NOT_READY (C49)

## Sayim

  KAPANDI/KOSULLU: 5 / 12

## GENEL KARAR

  RG_CLOSED_VACUUM_OPEN

  RG sektoru (beta fonksiyonlari, b_alpha, vakum betasi) KAPANDI; yari-klasik kapanis (sonlu kosul, nokta-ayirma penceresi, <T_munu>_ren, geri tepme) KAPANMADI. Tek bir 'basari' etiketi bu farki gizlememeli.

## Gate durumu

  Gate 5 NOT MET / Gate 6 NOT MET / Gate 8 PARTIAL / Gate 9 NOT MET
  Stage-5 CLOSED / P01 NOT STARTED
