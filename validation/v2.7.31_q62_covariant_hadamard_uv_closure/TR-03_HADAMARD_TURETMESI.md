# TR-03 KOVARYANT HADAMARD TURETMESI
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

## 3.1 Kurulum ve konvansiyonlar

Kuresel FRW: ds^2 = a^2(eta)(-deta^2 + dx^2). Gercek skaler, L = -1/2 (d psi)^2 - 1/2 m_eff^2(eta) psi^2, m_eff^2 = m_psi^2/mu^2 + 2 c (Phi/M_Pl)^2/mu^2 (Phi zamana bagli oldugu icin m_eff^2 = m_eff^2(eta) ve mdot^2 != 0). Alan denklemi:

    (box - m_eff^2) psi = 0 ,  box = -a^{-2}(d_eta^2 + 2 Hcal d_eta - lap)

psi = u/a ile mod denklemi u'' + Omega^2 u = 0, Omega^2 = kappa^2 + a^2 m_eff^2 - a''/a. Wronskian kosulu u u'^* - u' u^* = i (kanonik komutator) |u|^2 = 1/(2W) verir; bu Q61'in a^3'lu normalizasyonundan FARKLIDIR ve Q62'de bu fark acikca kaydedilmistir (TR-04, kontrol C5/C9).

## 3.2 Kisa mesafe tekillik yapisi ve Hadamard parametrix

Synge dunya fonksiyonu sigma = 1/2 g_ab (x-x')^a (x-x')^b (sigma -> 0, zamanimsi ayirim negatif). 4 boyutta iki-nokta fonksiyonu Hadamard formu:

    G(x,x') = (1/(8 pi^2)) [ Delta^{1/2}(x,x') / sigma + V(x,x') ln(sigma mu_R^2) + W(x,x') ] ,  V = sum_n v_n sigma^n

Burada Delta van Vleck-Morette determinantidir ve Delta^{1/2}/sigma terimi yalnizca geometriye baglidir; v_0 kutle ve egrilik icerir:

    v_0 = (1/6 - xi) R + m_eff^2/2   (xi = 0 : minimal baglanma)

Zamana bagli kutle durumunda m_eff^2 = m^2(eta) oldugu icin v_0 ve v_1 noktadan noktaya degisir; bu, kutle iceren YEREL karsi-terimlerin (m^2 g_ab, m^2 R, (d m^2)^2, m^2 d^2 tipi) ortaya cikmasinin nedenidir. Bu terimlerin katsayilari YENI bir baglanma sabiti gerektirmez; mod denkleminden turetilirler (envanterde DERIVABLE_FROM_CANONICAL_INPUTS).

## 3.3 Karsi-terim yapisi (tekilliklerin siniflandirilmasi)

| tekillik mertebesi | karsi-terim | kaynak |
|---|---|---|
| Lambda^4 | Lambda_cc g_ab | kozmoloji sabiti tipi |
| Lambda^2 | (m^2 g_ab), (R g_ab), (R_ab), (d m^2 tipi) | kutle + egrilik |
| ln Lambda | a_2 tipi egrilik invaryantlari, m^4, m^2 R, (d m^2)^2 | iz anomalisi + kutle |
| sonlu | g_ab, R g_ab, R_ab, R^2 tipi yerel terimler | SEMAYA BAGLI |

Lambda^4, Lambda^2 ve ln Lambda katsayilari SEMADAN BAGIMSIZDIR (Hadamard yapisi tarafindan sabitlenir); sonlu yerel terimler ise keyfi olarak kaydirilabilir. Bu nedenle:

- Yalnizca (a) katsayilarin kendisi, (b) iki durum arasindaki FARKLAR ve (c) anomalinin logaritmik icerigi sema-bagimsizdir.
- Tek bir renormalize deger ancak bir RENORMALIZASYON KOSULU (referans olcek mu_R + sonlu sabitler) ile anlamlidir. Q62'de bu, Motor B'nin c0 belirsizligi olarak SAYISAL olarak da gosterildi (TR-08).

## 3.4 <psi^2>_ren ve <T_munu>_ren farki

- <psi^2> = G(x,x) : tekillik Lambda^2 + m^2 ln Lambda; karsi-terim kumesi {Lambda^2 g_ab, m^2 ln Lambda, sonlu kutle yeniden normalizasyonu}. Noktasal ayirma GEREKMEZ.
- <T_ab> = lim [ (d_a d'_b - 1/2 g_ab (d.d' + m^2)) G(x,x') ] : tekillik Lambda^4 + Lambda^2 + ln Lambda; karsi-terim kumesi cok daha genistir ve turev yapisi nedeniyle parametrix'in iki turevini de gerektirir.
- Sonuc: iki buyukluk AYRI ele alinmalidir; Q62'de oyle yapildi (ayri cikarma integralleri, ayri fitler, ayri yakinsama tablolari).

## 3.5 Noktasal ayirma ve limitin yapisi

sigma -> 0 limitinde Delta^{1/2}/sigma -> 2/sigma + (egrilik), ln sigma terimi sonlu yerel katki verir. Turev alindiginda 1/sigma^2 ve 1/sigma kutuplari olusur; bunlarin tamami yerel terimlerle (g_ab, R_ab, R g_ab, m^2 g_ab) yok edilir. Geriye kalan sonlu kisim, ln(sigma mu_R^2) icindeki mu_R'ye ve eklenen sonlu yerel terimlere baglidir - yani SEMAYA BAGLIDIR.

Q62'de noktasal ayirma LIMITI sayisal olarak kurulmadi (bu, POINT_SPLITTING_VALIDITY = LOCAL_STRUCTURE_VERIFIED_FULL_SPLIT_NOT_IMPLEMENTED olarak kaydedildi); bunun yerine parametrix'in YEREL KATSAYI icerigi bagimsiz bir Motor B ile sinandi. Eksik olan tek adim, sigma -> 0 limitinde iki-nokta fonksiyonunun dogrudan sayisal degerlendirmesidir; bunun icin gereken girdi arka planin bilinen geometrisi ve mod fonksiyonlaridir (mevcut), eksik olan sey ise iki farkli noktadaki mod korelasyonunu sayisal olarak hesaplayan bagimsiz bir modul ve yeterli duyarliliktir.

## 3.6 Turetmenin saha denklemiyle tutarliligi (sayisal dogrulama)

Asagidaki iki analitik katsayi, bu arka plan ve bu mod denklemi icin sifirdan turetildi ve Motor B'nin bagimsiz fitleriyle sinandi:

| katsayi | analitik ifade | fit/analitik | durum |
|---|---|---|---|
| c4 (rho) | 1/(16 pi^2 a^4) = 1.159866e-04 | 1.0000251 | TUTARLI |
| c2/c4 (rho) | a^2 m^2 + Hcal^2 = 45064.250388 | 0.996049 | TUTARLI |
| c2 (<psi^2>) | 1/(8 pi^2 a^2) = 0.001714 | 0.996819 | TUTARLI |
| Yerel form artik | - | 2.14e-06 (en buyuk terime gore) | TUTARLI |

Bu, hadamard katsayilarinin 'yalnizca alintilanmadigini', bu arka plana ozgu mod denkleminden turetildigini ve bagimsiz sayisal yoldan dogrulandigini gosterir. ln Lambda katsayisi (cL) fit edilebilir ancak sabit terimle dejenere oldugu icin tek basina yorumlanmaz (TR-08).

Kanit: evidence/Q62_ENGINE_B_LOCAL_FIT.json (sha256 09720caadf18bdad...) ; evidence/Q62_BACKGROUND_AND_CONTROLS.json (sha256 31304370fd7d784c...)
