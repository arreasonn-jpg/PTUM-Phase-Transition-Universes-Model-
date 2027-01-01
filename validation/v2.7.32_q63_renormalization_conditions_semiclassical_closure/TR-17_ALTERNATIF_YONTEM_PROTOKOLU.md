# Q63 - Alternatif Yontem ve Hata Duzeltme Protokolu (Bolum IX)

Kampanya: fiziksel renormalizasyon kosullari, noktasal ayirma ve yari-klasik geri tepme kapanisi.
Surum: v2.7.32 | Sem a: ptum.q63/v1.0 | Commit: c1e1826fcbd9 | Dal: arena/df1d29e2-ptum-phase-transition-universe


Bes problem tipi ve kampanyada uygulanan otomatik davranis:

| # | Problem tipi | Uygulanan protokol | Kanit / ornek |
|---|---|---|---|
| 1 | Sayisal kararsizlik / iraksama | Once teshis: faz cozunurlugu olutu `kappa*deta <= 0.4` (`nsteps_for`), sonra hassasiyet (clongdouble). Ikisi ayri ayri olculur, birlikte raporlanir. | S2 2x2 ayristirmasi: hassasiyet tek basina 0.6225 -> 0.6225; cozunurluk tek basina -0.0023 |
| 2 | Yontem uyusmazligi | Iki yontem ORTALANMAZ; fark bulgu olarak kayda gecirilir ve hangi buyuklugun karsilastirilabilir oldugu yazilir. | Noktasal vs adiyabatik: yalniz kosidans Lambda^2 katsayisi karsilastirildi; mutlak sonlu parca karsilastirilmadi |
| 3 | Tanimsiz / eksik kanonik girdi | `null` yazilir, sifir ikamesi YAPILMAZ; kosul ailesi (Dal B) tanimlanir ve varsayim acikca isaretlenir. | K07 KAPSAM_DISI; korunumda `phi_degisimi: null` |
| 4 | UV / regulator artefakti | Lambda merdiveni (512...16384), mertebe merdiveni (0...8), Richardson ekstrapolasyonu ve analitik ongoru ile karsilastirma. | S1/S4 Lambda merdiveni; S8 Richardson; S5 F(x) pencere tablosu |
| 5 | Manifest / provenance uyusmazligi | Hash denetimi iki kokten (paket ve depo koku) cozulur; motor kendi paketini denetim disinda tutar (kendine referans dongusu olmasin); manifest EN SON yazilir. | S0 `verify_manifests`; C04 ok=143 uyusmazlik=0 eksik=0 |

Ek kurallar:

- Basarisiz bir islem sessizce gecistirilmez; `basarisiz islemler` alani
  dallanma gunlugunde doldurulur (TR-13).
- Bir yontem sinir limitine ulasmadiysa "yapildi" denmez; Dal D gibi acik bir
  olumsuz dal secilir ve devam yolu yazilir.
- Sonucu iyilestirmek icin esik gevsetilmez; esik degisikligi gerekliyse
  gerekcesi ve sayisal kaniti raporlanir.
