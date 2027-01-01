# Q68 — Kuantum Üretimi ve Nonlineer Gelişim (S5)

Zincir: ψ kuantum durumu → mod fonksiyonları → parçacık üretimi → enerji yoğunluğu → geri tepme.
İlk üç halka kısmen, son ikisi tanımsızdır.

## Hesaplananlar (evidence/Q68_S5_QUANTUM.json)
- 25 komoving mod (κ_c∈[10⁻³,50], a_c m_ψ biriminde) N̄ değişkeninde, adyabatik
  başlangıçla (mertebe 0/1/2) entegre edildi. Sonda 14 mod tachyonik (Ω²_f≤0):
  bu modlarda adyabatik parçacık basisi ve sayı operatörü **tanımlı değildir**
  (Q58'in 21-kriteri ile aynı sonuç; Q68'de 11/25 modda formel |β_k|²∈[0.075,0.60]).
  Hesaplanamayan modlar sıfır sayılmadı; "tanımsız" olarak işaretlendi.
- Eşikte ⟨ψ²⟩_bare/m_ψ² kesme taraması: κ_c=0.5→1.87×10⁻³, 2→6.6×10⁻², 8→1.56,
  32→34.7; log-log eğim 2.34. Çıplak varyans UV-diverjanstır; kesmeye bağlıdır.
- Hartree öz-kütle düzeltmesi (çıplak proxy, κ_c≤2): δm²/m_ψ²=3λ_ψ⟨ψ²⟩/m_ψ²≈2.0×10⁻².
  Kesme büyüdükçe proxy 1'i aşar → çıplak Hartree anlamsızdır; renormalize
  ⟨ψ²⟩_ren gerekir (Q66: şema-bagımlı).

## Parçacık sayısının anlam koşulu
Zaman-bağımlı arka planda n_k ancak (i) sonda Ω²_f>0, (ii) adyabatiklik
|Ω̇|/Ω²≪1, (iii) Wronskian korunumu ve (iv) ölçülebilir adyabatik pencere
sağlandığında tanımlıdır. Tachyonik bantta bu koşullar sağlanamaz; o bölgede
anlamlı nesne mod **alan fonksiyonunun kendisidir** (büyüme hızı Γ_k), parçacık
sayısı değil.

## Nonlineer ve Hartree ötesi
Homojen klasik kesitte λ_ψψ³ terimi genliği ψ₀,loc ile sınırlar; kuartik-baskın
w=1/3 rejimi kanonik seedlerle sağlanmaz (S4). Hartree ötesi (2PI) düzeltmeler ve
inhomojen nonlineer evrim Stage-5 kapısı kapalı olduğundan bu kampanyada
**başlatılmadı** (sınır gereği). Q60–Q63'ün durum/UV hükümleri korundu:
yalnızca ikinci-mertebe adyabatik durumlar yakınsar; Hadamard koşulu kanonik
metinde sağlanmaz.

**Hüküm:** Kuantum üretim nicelikleri mod-bazında hesaplanabilir ama toplam
enerji/duyarlılık sonlu renormalizasyon koşulu olmadan **NOT COMPUTABLE**'dır.
