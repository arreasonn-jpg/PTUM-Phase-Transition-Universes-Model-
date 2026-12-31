# TR-13 - Yol haritasi ve nihai sorular (S12)

## Yol haritasi

- **Kol A - Minimum kapanis (reheating + enerji paylasimi)** (6-12 ay): problemler NEW-02, NEW-03, NEW-05. Etki: F11/F21 alanlarini 0-1'den 2-3'e tasir; Delta N_fluid ve T_rh turetilebilir hale gelir
- **Kol B - Numerik kapanis (lattice + termalizasyon)** (12-18 ay): problemler NEW-01, NEW-08, NEW-10. Etki: tachyonic buyume ve duvar agi; G5/G6/G9 kapilarinin onkosulu
- **Kol C - Gozlemsel kapanis (CLASS/Cobaya + forecast)** (6-9 ay): problemler NEW-04, NEW-07, NEW-12. Etki: olabilirlik analizi bagimsiz hale gelir; (n_s,r) bandi haritalanir

## Nihai 20 soru

| id | soru | cevap |
|---|---|---|
| S1 | Phi potansiyeli makalede turetildigi gibi mi? | EVET (M01/M15 sembolik, S3l sayisal) |
| S2 | tab:exactscan sekiz satiri yeniden uretilebilir mi? | EVET (24 sayisal sutun, <=1.2% sapma) |
| S3 | Phi_c = 0.986228 M_Pl exact-background'dan cikiyor mu? | EVET (x_end=0.98623) |
| S4 | n_s ~ 0.957-0.961 iddiasi dogru mu? | EVET ama alt kenar 0.9559 (ERR-04) |
| S5 | r < 0.036 saglanir mi? | EVET (r_max=0.02196) |
| S6 | Planck n_s ile uyum kac sigma? | 1.19-2.01 sigma (sistematik olarak dusuk) |
| S7 | Mukhanov-Sasaki tilt farki 3.5-5.7e-4 mi? | EVET (3.95-5.65e-4, pivot konvansiyonu) |
| S8 | Spektrum genligi A_s'e oturuyor mu? | EVET (+3.0-3.2%, ikinci mertebe) |
| S9 | Yari-klasik kapanis guvenli mi? | EVET (|V_CW|/V<=1.1e-10, m_eff/H=2.9-9.1) |
| S10 | Domain wall/BBN bloku dogru mu? | EVET (6/6 nicelik <=3%) |
| S11 | One-loop beta eslesmesi tam mi? | EVET (bes kanal, fark=0) |
| S12 | DE taramasi %89.6/%95.1 tekrar edilebilir mi? | EVET (89.5%/95.0%) |
| S13 | Delta N_fluid katsayisi dogru mu? | HAYIR (ERR-02, faktor ~1.45-2.45) |
| S14 | birim tablosu dogru mu? | HAYIR (ERR-01, z boyutu) |
| S15 | Enerji paylasimi turetildi mi? | HAYIR (metin kendisi 'turetilmis cikti degil' diyor) |
| S16 | Reheating sicakligi hesaplandi mi? | HAYIR (Gamma ve termalizasyon yok) |
| S17 | Lattice/nonlineer kapanis var mi? | HAYIR (G5/G6/G9 NOT MET) |
| S18 | UV tamamlanma var mi? | HAYIR (acikca ertelenmis) |
| S19 | Model tek-nokta tahmin mi? | HAYIR (>=10 serbest parametre, (n_s,r) bandi) |
| S20 | Makale butun olarak dogrulandi mi? | KISMI: niceliksel cekirdek EVET, enerji paylasimi HAYIR |
