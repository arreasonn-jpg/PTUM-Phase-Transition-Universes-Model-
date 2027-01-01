# Q72 — Önerilen main.tex Düzeltmeleri (ayrı dosya; main.tex değiştirilmedi)

Q71 öneri dosyasına **ek** değişiklikler. Öncelik P1'dir (Q71'den kalan
yapısal kusur).

## P1. EW rejim seçimi dili (kritik düzeltme)

Q71 önerisindeki/basılı metindeki "T_rh<T_EW ise kırılmış faz formülü"
tarzı tek-aday seçim mantığı, iki adayın da öz-tutarlı olabileceği
durumunu gösteremez. Önerilen sınıflandırma:

```
broken-tutarli  <=> T(Gamma_2) < T_EW
unbroken-tutarli <=> T(Gamma_3) > T_EW
ikisi birden     => AMBIGUOUS_BRANCH (v(T) dinamigi gerekir; secim yapma)
hicbiri          => NEITHER_CONSISTENT
```

Keskin 160 GeV anahtarının yaklaşık olduğu (EW crossover, bulanık geçiş)
dipnotlanmalı. Desen bazlı T_rh tablolarında her satırda EW sınıfı
etiketi zorunlu olmalı.

## P2. δψ_k birim etiketi

"dpsi_k genligi ... GeV" ifadeleri "GeV^{-1/2} (Fourier modu;
⟨δψ²⟩=∫dln k³|δψ_k|²/2π²)" olarak düzeltilmeli. Sayılar değişmez.

## P3. Wronskian/lineer-rejim dili

- τ=80 Wronskianı: "50 haneli hesapla korunum doğrulandı (drift <4×10⁻⁸);
  çift hassasiyetli çözüm τ=80'de iptal sınırına ulaşır" cümlesi
  (κ zarfı argümanı artık ikincil).
- Lineer rejim: "bare bant teşhisi ψ_min'i τ≈20–40 arasında aşar;
  renormalize varyans hesaplanmamıştır (NOT COMPUTABLE)" sınırlaması
  korunmalı; kesin nonlinear başlangıç zamanı yazılmamalı.

## P4. Yukawa paragrafı (Q71 P4'e ek)

Geometrik sınırın **flavor ansatzı** olduğu açıkça yazılmalı; matris
kabulünün singular-value testiyle birlikte verilmesi önerilir.
"Hiyerarşik desen Yukawa'yı sağlıyor" cümlesi "kurgu gereği sağlıyor"
kaydıyla verilmelidir.

## P5. EFT geçerlilik koşulu (yeni)

"m_osc<Λ ve T_rh<Λ sağlanır" yerine norm tabanlı koşul eklenmeli:
Λ_eff = Λ/max_f‖C_f‖₂ > m_osc (belirtilen kriter/mertebe). Hiyerarşik
desen ailesinde Λ_eff/m_osc=2.5 (ince marj) notu düşülmelidir.

## P6. Termal dil (Q71 P5 ile aynı yönde, güçlendirilmiş)

Γ=H'in tanım olduğu, Γ₃'ün vakum genişliği olduğu (termal
kütle/Bose-Pauli/finite-T düzeltmeleri eksik girdi), g_*(T) epoch
tablosu ve g_*s ayrımı yazılmalı. Termalizasyon iddiası varsa
NOT COMPUTABLE etiketi zorunludur.

---
*Değişiklikler öneridir; main.tex bu pakette değiştirilmedi.*
