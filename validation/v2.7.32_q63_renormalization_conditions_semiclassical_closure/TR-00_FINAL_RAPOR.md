# Q63 - Nihai Rapor (Bolum XIII)

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


Bu rapor, kampanya sartnamesinin XIII. bolumunde istenen alanlarin TAMAMINI
sirayla ve yalnizca Turkce olarak verir. Ayrintilar icin ilgili TR dosyalarina
bakilir.

## 1. Genel karar

**PARTIALLY_CLOSED**

UV yakinsamasi ve mertebe-8 adiyabatik renormalizasyon kapaniyor; ancak (i) psi sektorunun renormalizasyon olcegi kanonik kaynakta tanimli olmadigi icin sonlu degerler ve Phi kaynagi sema-bagimli, (ii) noktasal ayirmada sigma->0 limiti kurulamadi, (iii) korunum residuali bu cozunurlukte olculemedi. Bu nedenle ne CANONICALLY_CLOSED ne de CONDITIONALLY_CLOSED (Q62) ilan edilebilir; sonuc PARTIALLY_CLOSED.

## 2. Kanonik renormalizasyon kosullari

On girdilik denetim (TR-02): psi sektorunun renormalizasyon olcegi `mu_R`
kanonik kaynakta TANIMSIZ (main.tex bunu yalnizca Phi sektorunun Coleman-Weinberg
potansiyelinde, mu_R ~ E_th ve MS-bar c_i = 3/2 olarak tanimlar); ayirma mertebesi
(K06) ve baslangic durumu (K08) hicbir kanonik metinde tanimli degildir. Bu
nedenle Dal A (tek kanonik sema) elendi ve Dal B (R1/R2/R3 kosul aileleri)
izlendi. Keyfi bir benchmark kanonik ilan EDILMEDI.

## 3. Hadamard baslangic durumu

B0 (1. mertebe adiyabatik vakum) kullanildi. Kosidans noktasindaki Lambda^2
katsayisi orani B0 icin 1.0000 (kanonik 1/(8 pi^2 a^2) ile uyumlu), Hadamard
olmayan B4 icin 0.4982. Iki adiyabatik aile (B0, B2) ayni sonlu parcayi verir
(rel < 1e-6); B5 farklidir. Hadamard olmayan durumlarda standart renormalize
T_munu tanimli degildir; bu kural sayisal olarak dogrulandi.

## 4. Tam noktasal ayirma

**YAPILMADI.** Kosidans normalizasyonu birebir tutarli (rel 1e-16) ve kosidans
Lambda^2 katsayisi kanonik degerle uyusuyor, ancak Lambda/Hcal = 94.6 oraninda
sigma->0 limiti kurulamadi (gerekli Lambda*r >= 20.0, gecerlilik Hcal*r <= 0.2;
kullanilabilir dinamik aralik faktor 0.95). Yerel katsayilar kararsiz
(1/r^2: 4.178e-05 +- 1.805e-01). T_munu icin tam parametrix (Delta^{1/2}, V) kurulmadi.

## 5. Adiyabatik / noktasal karsilastirma

Kosidans Lambda^2 katsayisi iki yontemde de kanonik degeri verir. Ancak
noktasal ayirma sigma->0 limitine ulasmadigi icin **mutlak sonlu parcasi
cikarilamadi**; iki yontemin mutlak degerleri karsilastirilmadi ve fark
ortalanmadi. kappa-uzayi log katsayisi cL(psi^2) = -65.4357, analitik beklenti
-67.6041 (rel 0.0321).

## 6. <psi^2>_ren

As-subtracted (mertebe 8, Lambda=8192): 2.775699e-04. Sema aileleri (R1/R2/R3)
arasindaki fark, degerin kendisinin ~1.6e+06 katidir: sayisal deger kanonik
olarak tanimli DEGILDIR (KOSULLU_KAPANDI).

## 7. rho_ren

As-subtracted: 0.44140625 (Q62: 0.44146730, rel 1.38e-04). Mertebe ailesi (6 vs 8) yakinsak,
mu_R ailesi degil; sema yayilimi rel 1.5e+06 (KOSULLU_KAPANDI).

## 8. p_ren

Mertebe 8 ile hesaplandi, sonlu ve N'e bagimli (TR-08). Bagimsiz noktasal
ayirma dogrulamasi YOK (KISMI).

## 9. UV yakinsamasi

Ciplak us 4.00; c4 = 1.160644e-04 (analitik 1.159866e-04), c2(psi^2) = 1.710126e-03 (analitik 1.714052e-03);
cikarilmis ussu (mertebe 8) 4.3829e-03; mertebe-4 ve mertebe-8 yuzde 2.7 icinde ortusur;
Lambda merdiveni 512...8192. Q62'nin yakinsak degeri bagimsiz yeniden uretildi
(rel 1.4e-4). KAPANDI.

## 10. Kovaryant korunum

R = Hcal[d rho/dN + 3(rho+p)]: R(h=0.2) = 25.87, R(h=0.1) = 2.74, Richardson
= 1.20 +- 1.54 (FD belirsizligi). Order-4 truncation baskin; Lambda olceklemesi
ayirt edilemiyor. **Residual OLCULEMEDI** (sifirdan ayirt edilemiyor);
korunum KAPANMADI. En olasi kaynak sonlu-mertebe adiyabatik cikarmanin
kovaryant olmamasi (teshis). Q62'nin -0.095 degeri dogrulanamadi. Residual
kucultulmedi; Phi/psi enerji bolusumu (Q57.1 A/B) toplam korunumla
karistirilmadi.

## 11. Phi kuantum kaynagi

Kaynak = 2 C Phi <psi^2> (ve (1/2)<psi^2> dm^2/dPhi). <psi^2>_ren sema
ailesine bagli oldugundan kaynak da kanonik degildir; aileler arasi yayilim
2.1e+06.

## 12. Yari-klasik geri tepme

**KURULMADI.** Kaynak belirsizligi kaynagin kendisinden buyuktur; "rho_ren /
rho_bg kucuk" argumani kanit sayilmadi.

## 13. Kanonik girdiler

main.tex: m_psi = 1e13 GeV, lambda_Phi = 0.02, V_0 ~ 1e64 GeV^4, E_th = 1e16 GeV,
M_Pl = 2.435e18 GeV, mu = 1.4106736e12 GeV; psi sektoru xi = 0 (minimal),
Z = 1. Eksik: mu_R, ayirma mertebesi, baslangic durumu secimi.

## 14. Kosullu sonuclar

Eger mu_R = E_th kabul edilirse rho_ren = 8.61196e+05 ve <psi^2>_ren = 580.171093 olur (kosul,
turetim degil). Eger ayirma mertebesi >= 8 alinirsa rho_ren Lambda ile
yakinsar. Kosullardan bagimsiz olarak korunum ve geri tepme kapanmamistir.

## 15. Dallanma gunlugu

TR-13_DALLANMA_GUNLUGU.md: her dugum (S0...S9) icin baslangic kosulu, gozlenen
sonuc, secilen dal, calistirilan islemler, elenen dallar ve gerekce, basarisiz
islemler, alternatif yontemler, sonuc ve kanit referansi verilmistir.

## 16. Muhendislik ve provenance

Commit `c1e1826fcbd97d40b948e0cde9c8c6a07b04184d`, dal `arena/df1d29e2-ptum-phase-transition-universe`; Q62 referans commit `c1e1826`; motor kontrolleri 55/55;
yeni testler 57 (stdlib); yerel tam regresyon 3086 gecti / 1 atlandi / 2 kaldi
(kalan iki test, manifest'in kod duzenlemesinden sonra tazelenmemesinden
kaynaklandi ve manifest yeniden uretildikten sonra 57/57 gecti); manifest
`SHA256SUMS` + `Q63_MANIFEST.json` (en son yazilir, kendisini icermez); onceki
paket hash denetimi uyusmazlik 0 / eksik 0; main.tex sha256 prefix `0d326d5ed388a3bd`
(degismedi); PR #37 DRAFT (merge edilmedi), PR #36 dokunulmadi. CI durumu bu
rapor uretildiginde **iddia edilmemistir**.

## 17. Tamamlananlar

Bagimsiz cekirdek ve UV kapanisi; Q61 ussunun birebir yeniden uretimi ve
artefakt siniflandirmasi; 10 girdilik kanonik denetim; R1/R2/R3 aileleri ve
logaritmik katsayilar; noktasal ayirma motoru (kosidans testleri); Hadamard
durum ayrimi; N-taramasi; korunum ayristirmasi; Phi kaynagi testi.

## 18. Kalanlar

Tam T_munu noktasal ayrimi (analitik parametrix veya Lambda/Hcal >= 1e3);
korunumun kovaryant cikarma ile kapatilmasi ve Phi degisimi teriminin
hesaplanmasi; geri tepmenin sema-bagimsiz kaynakla kurulmasi; p_ren'in bagimsiz
dogrulamasi.

## 19. Q64 icin tek dar bogaz

**psi sektorunun renormalizasyon olceginin (mu_R) kanonik bir tanimi yoktur.**
Bu tanim olmadan sonlu parcalar, korunum kaynagi ve geri tepme sayisal olarak
anlamsizdir.
