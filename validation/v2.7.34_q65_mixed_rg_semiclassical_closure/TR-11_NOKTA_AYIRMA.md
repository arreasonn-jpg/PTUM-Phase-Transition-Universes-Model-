# TR-11 - Nokta-ayirma ve UV penceresi (S7)

  Lambda_r      = 4096 (kod birimi, merdiven tavani)
  H_r siniri    = 0.20 (UV perturbatif kontrol)
  Hcal_ref      = 43.30180
  Lambda/Hcal   = 94.591911
  pencere_orani = 0.9459
  esik          = 100
  pencere var mi: False
  eksik         = 5.41 %
  Q63 dinamik aralik = 0.9459189996 (ayni tanim, dogrulandi)

## Nereden geliyor?

  H_r_siniri             Hr <= 0.2 (UV perturbatif kontrol, ayri bir sinir; kod birimi)
  Lambda_r_tavani        mode merdiveni ust noktasi 4096 -> Lambda_r SABIT
  ayri_oran              Lambda_r/Hr = 4096/0.2 = 20480 (bu, Hcal_ref orani DEGIL)
  pencereyi_acmak_icin   Lambda_r >= 100*Hcal_ref = 4330.18 (> 4096 merdiveni)
  sonuc                  Mevcut merdiven tavani 100 esigine YETMIYOR: 94.59 < 100. Yuzde 5.40 eksik. Merdiven 4330'un uzerine cikarilmadan Lambda/H >= 100 SAGLANAMAZ.
  tanim                  Lambda/Hcal = 4096/43.30180 = 94.5919 (Q63 ile ayni tanim)

## Dal A - pencereyi kurmak

  gercek_sigma_to_0_limiti     KANITLANMADI: Lambda_r sonlu bir tavan
  hedef                        Lambda/H >= 100 (tercihen 1e3)
  yapilabilir_mi               KISMI
  yerel_perturbatif_kontrol    saglanabilir (nokta-ayirma yerel)
  yol                          Lambda_r'yi 4330'un uzerine cikarmak (merdiven tavani) VEYA daha kucuk Hcal_ref; ancak bu ORANSAL bir duzeltmedir, sigma->0 limiti DEGILDIR

## Dal B - analitik Hadamard neleri dogrular?

  DOGRULANABILIR:
    - yerel UV diverjans yapisi (a_1, a_2 katsayilari) ve karsi-terimler
    - <T_munu> izinin anomali parcasi (trace anomaly)
    - yerel nokta-ayirma perturbatif acilimi (buyuk k icin)
  HESAPLANAMAYAN:
    - IR (super-horizon) modlarin <T_munu>'ye katkisi -> Lambda/H orani sinirli
    - gauge-bagimsiz olmayan bilesenlerin tam seti
    - sigma->0 (nokta cakismasi) limitinin duzenli parcasi

  UYARI: yerel perturbatif kontrolu 'kapanis' olarak SUNMA

## Karar

  PARTIAL: yerel perturbatif kontrol var, pencere YOK

  Yerel perturbatif kontrol (nokta-ayirma yerel) saglanabilir; ancak
  bu, sigma->0 (nokta cakismasi) limitinin kaniti DEGILDIR ve
  'kapanis' olarak sunulmamalidir.
