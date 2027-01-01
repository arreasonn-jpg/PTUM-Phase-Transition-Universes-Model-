# Q68 — Φ–ψ Etkileşimi ve Enerji Aktarımının Tam Kapanışı (S1+S4)

## Soru ve yanıt
**Soru:** Kanonik eylem, Φ sektöründen ψ sektörüne fiziksel ve hesaplanabilir bir
enerji aktarım mekanizması tanımlıyor mu?
**Yanıt: KOŞULLU — klasik homojen kesitte hesaplanabilir; kanonik yokuşta yön
tersidir (ψ→Φ) ve doğal ψ=0 başlangıcında kanal tam etkisizdir. Kuantum kesitte
tohum genliği ve ψ→SM akışı için girdi eksiktir (GİRDİ EKSİK).**

## Türetim (S1, sembolik, makine-doğrulamalı)
U_Φψ=cΦ²ψ², c=αm_ψ²/(2E_th²)=8.67×10⁻¹².
- Etkin-kütle bölünmesi (B): Q_ψ^B=+2cΦψ²Φ̇=−Q_Φ^B.
- Ayrılabilir bölünme (A): Q_ψ^A=−2cΦ²ψψ̇.
- **Kritik özdeşlik: Q_ψ^B−Q_ψ^A=dU/dt.** Yani B'deki "kaynak"ın bir kısmı etkileşim
  enerjisinin zaman türevidir; konvansiyon etiketsiz "aktarım" ifadesi tanımsızdır.
- İşaret kuralı: sign(Q_ψ^B)=sign(ΦΦ̇). Kanonik yokuşta (Φ>0, Φ̇<0) Q_ψ^B<0:
  ψ sektörü enerji **kaybeder**. Toplam korunum özdeş olarak sağlanır
  (dissipatif bozunma değildir; iki-alanlı kütle-akışıdır).
- ψ=0 değişmez alt-manifoldu: ψ̇=ψ̈=0 ve Q≡0.

## Sayısal doğrulama (S4, kanonik GeV benchmarku, seed taraması)
∫Q dt / V₀ (η):

| ψ_init | η_B | η_A |
|---|---|---|
| 0 | 0 (tam) | 0 (tam) |
| 10⁻⁶ψ₀ | −3.9×10⁻²⁴ | +2.1×10⁻²¹ |
| ψ₀ | −3.9×10⁻¹² | +2.1×10⁻⁹ |
| 200ψ₀ (kontrol) | −1.9×10⁻⁷ | +8.3×10⁻⁵ |

QB−QA=dU/dt sayısal oranları 1.0000000000 (seed≠0). Büyük-seed kontrolünde A ve B
**zıt işaret** verir — yön iddiası konvansiyon-bağımlıdır. Q57'nin η∼−2.5×10⁻¹¹
(V₀=10⁶⁴ benchmarku) ile işaret ve mertebe aynıdır (bizde V₀ A_s-normalize 2.4×10⁶³).

## Kuantum/lineer uzantı (S5 ile bağlantı)
ψ tohumunu verecek mekanizma lineer kuantum modlarıdır; S5'te 25 modun 14'ü sonda
tachyonik olduğundan "parçacık sayısı" tanımsızdır, ama alan-varyans büyümesi
hesaplanabilir ölçüdedir (⟨ψ²⟩_bare eğimi). Parametrik rezonans: m_Φ/m_ψ=0.427
olduğundan eşik-sonrası modülasyon adyabatik değildir; ancak lineer rejim
∼0.1 efold sürdüğü için Floquet bantları klasik rezonans olarak ayrıştırılamaz
(Q58/Q59 ile tutarlı).

**Hüküm:** Kanal yapısal olarak var ve klasik kesitte kapalı; fakat Φ→ψ yönünde
pozitif aktarım kanonik yokuşta yoktur. Reheating'e enerji ψ kuantum tohumundan
gelmeli; bu tohumun homojen genliği kanonik olarak **hesaplanmamıştır**.
