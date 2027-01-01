# Q63 - Tam Noktasal Ayirma

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


## Kurulan motor

Es zamanli uzaysal ayirma: r = |x - x'|, Delta eta = 0. Cekirdekler

- S1(r) = <psi psi*>, S2(r) = <psi' psi'*>, S3(r) = Re<psi' psi*>,
  S4(r) = <kappa^2 psi psi*>.

UV penceresi: exp(-(kappa/Lambda)^8) (ayni bicim her Lambda icin). Kosidans
noktasi normalizasyonu ciplak integrallerle **birebir** aynidir (rel ~ 1e-16).

## Sonuc: sigma -> 0 limiti KURULMADI

1/sigma katsayisini r-uzayinda ayirmak icin Lambda*r buyuk olmali; Hadamard
aciliminin gecerli olmasi icin Hcal*r kucuk olmali. Pencere fonksiyonu
F(x) = int t w(t/x) j0(t) dt tablosu:

- Lambda*r = 2.0 -> F = 1.2976
- Lambda*r = 4.0 -> F = 1.6866
- Lambda*r = 6.0 -> F = 0.4071
- Lambda*r = 8.0 -> F = 0.8933
- Lambda*r = 10.0 -> F = 1.3905
- Lambda*r = 12.0 -> F = 0.8169
- Lambda*r = 16.0 -> F = 1.1234
- Lambda*r = 20.0 -> F = 0.9948
- Lambda*r = 30.0 -> F = 0.9954

Gerekli Lambda*r >= 20.0 iken Hcal*r <= 0.2 kosulu, Lambda/Hcal = 94.6 oraninda
yalnizca **faktor 0.95**'lik bir pencere birakir. Bu pencerede yerel log-r
turevleriyle cikarilan katsayilar kararsizdir:

- 1/r^2 katsayi: medyan 4.178e-05, yayilim 1.805e-01 (kanonik deger 3.428e-03)
- log katsayi: medyan -6.579e+03, yayilim 4.512e+04 (cL = -6.760e+01)

Ayrica D(r) = G(r) - G(0) farki Lambda=2048 ve 4096 icin ayni degildir
(max rel sapma 8.26e-01), yani regulator bagimsizligi saglanmamistir.

**Bu nedenle noktasal ayirma TAM olarak yapilmistir denemez.** Yalnizca su iki
olumlu sonuc kayda gecmistir: (i) kosidans noktasi normalizasyonu tutarli,
(ii) kosidans noktasindaki Lambda^2 katsayisi kanonik 1/(8 pi^2 a^2) degeriyle
uyusur (Hadamard kosulu). Devam yolu: analitik parametrix (Delta^{1/2}, V)
veya Lambda/Hcal >= 10^3 mertebesinde bir motor.
