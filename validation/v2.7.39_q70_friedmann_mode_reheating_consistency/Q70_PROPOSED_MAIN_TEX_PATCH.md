# Q70 — Önerilen Makale Düzeltmeleri (AYRI ÖNERİ DOSYASI; main.tex DEĞİŞTİRİLMEDİ)

Bu dosya Q69 öneri dosyasındaki Q70 ile düzeltilen maddeleri de kapsar
(Q69_PROPOSED_MAIN_TEX_PATCH.md superseded olan P5 yönü burada düzeltilir).

## Q70-P1: ε_* tanımı eklenmelidir
`A_s=V_*/(24π²M_Pl⁴ε_*)` denklemindeki ε_* makalede tanımlı değildir.
Öneri: ε_* ≡ ε_V(Φ_*) (potansiyel slow-roll, l.1556 tanımı) açıkça yazılmalı
veya exact-MS normalizasyonu (repo scripti yöntemi) denklemde belirtilmelidir.
Üç normalizasyon arasındaki fark %1–3 mertebesindedir (Q70_T2).

## Q70-P2: Friedmann/H_* ifadesi
H_*²≈V_*/(3M_Pl²) slow-roll kısaltması kullanılıyorsa yanına tam
H²=V/(3M_Pl²(1−X²)) bağıntısı verilmelidir; (1−3X²) formu hiçbir yerde
kullanılmamalıdır (endpoint'te sahte ıraksama).

## Q70-P3: BBN Λ yönü (Q69 P5'teki hatanın düzeltmesi)
Doğru bağıntı: Γ_BBN koşulu **Λ ≤ Λ_max(Σ) = 4.885×10¹⁹√Σ GeV** verir
(Γ∝Σ/Λ² olduğundan büyük Λ, küçük Γ demektir — üst sınırdır).
"Λ ≤ M_Pl ve Σ≲24 ise otomatik BBN uyumu" cümlesi kullanılmamalıdır;
doğru alt sınır Σ_min(Λ)=(Λ/4.885×10¹⁹ GeV)², örn. Σ_min(M_Pl)=2.49×10⁻³.
4 MeV'de g_*=10.75 (Γ_BBN=7.13×10⁻²⁴ GeV); yüksek T'de g_*(T) tablosu.

## Q70-P4: Reheating sıcaklık rejimi
İki-cisim boyut-5 genişliği yalnızca T_rh<T_EW(~160 GeV) ise öz-tutarlıdır.
T_rh>T_EW ise kırılmamış üç-cisim kanalları (ψ→ff̄H) kullanılmalıdır;
Γ₁=|C|²m³/(1536π³Λ²) (kanal başına). Λ,g_ψH,C_f sayısal değerleri
verilmeden T_rh sayısı verilmemelidir (NOT COMPUTABLE).

## Q70-P5: ψ₀ Yukawa kayması uyarısı
ψ=ψ₀+η açılımında ψ₀ bileşeni SM Yukawalarını δy_f=ψ₀C_f/Λ kaydırır;
bu katkı ölçülen fermiyon kütleleriyle tutarlılık koşulu olarak yazılmalıdır
(ayarlı iptal varsayımı açıkça belirtilmeden yok sayılamaz).

## Q70-P6: Tachyonik dil ve faz uzayı
- m_eff²<0 (kütle takyonikliği) ile ω_k²<0 (pump kaynaklı negatif frekans)
  ayrı yazılmalıdır; süper-ufuk ω²<0 otomatik waterfall değildir.
  λ=0.02 benchmarkında eşik, ε_H=1 bitişinden **sonra** geçilir.
- HJ koordinatında (0,0) tekil noktadır (s(x)~−2/x); kozmik-zaman fiziksel
  denge Φ=0'dır. X=±1 sabit nokta değil invariant çizgilerdir.
  SR nullcline'ı invariant manifold değildir.
- n_k yalnızca ω²>0 ∧ adyabatik ∧ Wronskian ∧ out-rejim birlikte sağlanırsa
  raporlanmalıdır; tanımsız n_k "0" yazılmamalıdır.
