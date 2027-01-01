# TR-08 Korunum Ozdesligi ve Kalinti (Bolum VIII)

Kampanya: Q64 (psi sektoru RG, olcek bagimsizligi, kovaryant kapanis)
Paket: validation/v2.7.33_q64_psi_rg_scale_independence
Sema: ptum.q64/v1.0

## 1. Sektor defterleri

    psi: eps_dot + 3H(eps+p) = -Q
    Phi: Phi_ddot + 3H Phi_dot + V_,Phi = +Q
    toplam: (eps+p)_tot_dot + 3H(eps+p)_tot = 0

Q57.1 A/B konvansiyonlari korunmustur: A'da Q psi defterinde, B'de Phi
defterinde tutulur; TOPLAM aynidir, sektor dagilimi farklidir. Sektor
degisimi ile toplam korunum ASLA birbirine karistirilmamistir.

## 2. Iz (trace) kimligi

Radyasyon caginda w = 1/3 -> eps - 3p = 0. Iz baglasimli her kaynak
Q = K_ (eps - 3p) bu nedenle TANIM GEREGI sifirdir (K_'den bagimsiz):

| w | (eps-3p)/eps | Q (K_=1) |
|---|---|---|
| 0.3333 | 0 | 0 |
| 0 | 1.0000 | 1.000000 |
| -1.0000 | 4.0000 | 4.000000 |
| 0.2500 | 0.2500 | 0.250000 |

## 3. Q63 kalinti serisi (olculen)

- kaba -> ince: 25.869 -> 2.7418 (oran 9.435043)
- ampirik yakinsama mertebesi p = 3.238029 (pozitif, duzenli)
- Richardson: 1.199980 +- 1.541829 -> sifirla TUTARLI, ancak hata cubugu degerden BUYUK

Yani kalinti kapanmis SAYILMAZ. Ayrisim: kalinti bir discretizasyon hatasi
gibi davranir (p > 1) fakat siniri sifirdan ayirt edilemez. Bu bir "yetersiz
cozunurluk" bulgusudur, "korunum saglanmiyor" iddiasi degildir.

## 4. Q62 ile uyusmazlik

Q62'nin -0.095 degeri yeniden URETILMEDI. Iki deger ortalanmadi; fark bir
bulgu olarak korunmustur (kampanya kurali: yontem anlasmazligi ortalama ile
kapatilmaz).

## 5. Sonuc

Toplam korunum ozdesligi KAPANDI; psi sektorunun tek basina korunumu sonlu
kosullara bagli oldugu icin KISMI'dir (Dal I).
