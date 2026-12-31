# Q61 - SINIRLAR VE SONRAKI ARASTIRMA

Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  
Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  
Git HEAD: `9ab5380e06114f6fd49f7be3f18c0259bf7afcbf`  
Kontroller: 32/32 gecti  

Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.

## 1. Bu kampanyanin kapatmadigi seyler
- Gate 5, 6, 9 kapatilmadi; Gate 8 yalnizca kismi; Stage-5 baslatilmadi; P01 yok.
- Sonlu, renormalize ve korunan `<T_mu nu>` **elde edilemedi** (kosullu HAYIR).
- Hicbir 3D kafes / tam nonlineer simulasyon yapilmadi.

## 2. Tespit edilen yapisal engel
Sonlu mertebe adiyabatik cikarma, durumun UV'de kalan subleading yapisini kaldirmaz: residual `Lambda^2 x O(epsilon^2)`. Cikarma mertebesini artirmak (4 -> 8) sonucu degistirmiyor. Bu, PTUM arka planinin `a |m_eff|` olceginin eksponansiyel buyumesinden kaynaklanir: fiziksel (amplifiye) bolge ile adiyabatik bolge kesişmez.

## 3. Sonraki kampanya (Q62) icin somut adaylar
1. **Point-splitting / Hadamard cikarma** (adiyabatik seri yerine): iki-nokta fonksiyonunun Hadamard formu ile dogrudan cikarma; durum bagimsizligi testi.
2. **Exact mode-function subtraction**: her kappa icin `W` yerine tam sayisal cozumle `rho_bare - rho_ref` farki; `rho_ref` all-orders tanimlanir.
3. **Adiyabatik olmayan pencere icin yeni bir olcek**: `Lambda_adiab(t)` ile izgara boyutu arasindaki iliskiyi kapatacak adaptif izgara.
4. **Karsi-terim kapanisi**: `delta m_Phi^2`, `R^2` katsayilari icin kanonik metinden bagimsiz bir renormalizasyon kosulu tanimlanmasi (aksiyom seti).

## 4. Yeniden uretim
```
python3 code/ptum_q61_quantum_renormalization.py
```
Yaklasik 3 dakika; `evidence/` yeniden uretilir, manifest guncellenir.
