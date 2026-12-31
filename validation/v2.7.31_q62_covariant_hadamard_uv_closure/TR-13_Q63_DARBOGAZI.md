# TR-13 Q63 DARBOGAZI
Bu bolum Q62 kampanyasinda (`validation/v2.7.31_q62_covariant_hadamard_uv_closure`) uretilen sayisal kanitlara dayanir. Tum buyuklukler mu = 1.410674e+12 GeV biriminde; rho,p [mu^4], psi^2 [mu^2], kappa,Lambda [mu]. Isaret (-,+,+,+); psi = u/a; Hcal = aH; prime = d/deta. Her sayisal kayit icin parametre, birim, cozucu, tolerans, izgara, baslangic kosulu ve ham kanit yolu/hash verilir.

Q62'nin kapattigi yol ve biraktigi tek dar bogaz:

## 13.1 Kapanan sorular

- Q61'in 1.79 ussu ve 'Lambda^2 artigi' engeli COZULDU: ikisi de cozunurluk/hassasiyet artefakti.
- Hadamard yerel yapisi bagimsiz olarak dogrulandi (c4, c2).
- Sonlu kismin semaya bagliligi niceliksel gosterildi.
- Korunum, 8. mertebe semasinda 2.4e-3 mertebesinde saglaniyor.

## 13.2 Dar bogaz

**Tek gercek dar bogaz: SONLU KISMI SABITLEYEN BIR RENORMALIZASYON KOSULUNUN KANONIK OLARAK BULUNMAMASI.**

Bu, sayisal bir eksiklik degil, PTUM'un kanonik girdi setinin eksikligidir:

- ln Lambda katsayisi yerel yapi tarafindan sabit; sabit terim ise keyfi.
- Iki durum arasindaki farklar ve logaritmik anomali sema-bagimsiz; mutlak degerler degil.
- Geri tepme iddiasi icin mutlak deger gerekiyor; dolayisiyla Q63'un ilk isi bir kosul ailesi secmek (orn. mu_R = H_ref veya adiabatik duzenleme kosulu) ve bunu KOSULLU olarak isaretlemektir.

## 13.3 Q63 icin onerilen minimum is paketi

1. Kosul ailesinin secimi + ayni kosul altinda rho_ren ve p_ren'in N'ye bagimliligi.
2. Yerel karsi-terimlerin korunum yasasina katkisinin analitik ifadesi ve 8. mertebe artik 2.4e-3'in bu katkiyla aciklanmasi.
3. Noktasal ayirma modulu (sigma -> 0) ile yerel yapinin BAGIMSIZ ikinci kaniti.
4. Ancak bundan SONRA: <T_munu>_ren'in Phi denklemine kaynak olarak eklenmesi (geri tepme).

Q62 bu sirayi bilincli olarak KORUDU: renormalize stres-tensoru kapanmadan geri tepme iddiasi ilan edilmedi.

Kanit: evidence/Q62_VERDICTS.json (sha256 d68b88a89401ed4f...) ; evidence/Q62_SUMMARY.json (sha256 b69696769d301609...)
