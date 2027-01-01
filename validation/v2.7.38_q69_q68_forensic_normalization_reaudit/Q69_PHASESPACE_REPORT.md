# Q69 — Faz Uzayı Sınıflandırmasının Düzeltilmesi (Φ–X sistemi)

Sistem (HJ/N̄ değişkenleri): x' = √6 X, X' = (1−X²)(√(3/2) s(x) − 3X),
s(x) = −dlnV/dx = −2λx e^{−λx²}/(1−e^{−λx²}) ≤ 0 (x≥0 dalı).

## Dört ayrı geometrik nesne (Q68 raporu bunları karıştırmıştı)
1. **Fiziksel bölge:** |X| ≤ 1 (3X² = ε_H ≤ 3; |X|=1 kinasyon sınırı, ε_H=3 kabarma yok).
2. **Değişmez çizgiler X=±1:** X'=0 her x'te (faktör 1−X²). Ancak x' = √6X = ±√6 ≠ 0:
   sınırlar **sabit nokta değildir**; yörünge boyunca x kayarak ilerler (sayısal doğrulama:
   X sürüklenmesi <1e-10, x(3)=2±3√6 beklentisiyle birebir — Q69_T2b).
3. **SR eğrisi (yavaş yuvarlanma kolu):** X_*(x) = s(x)/√6, X'=0 koşulunun kökü.
   Enine özdeğer analitik olarak λ_t = −3(1−X_*²) (sayısal Jacobian ile ≤5.9e-8 uyum — Q69_T2a).
   Çekici ⟺ |X_*| < 1 (fiziksel bölge içi) VE kabarma için |X_*| < 1/√3.
4. **Sonlu sabit nokta:** (x,X)=(0,0) — s(0)=0 olduğundan tek sonlu denge; V≈V0λx²
   harmonik salınım merkezi (kabarma sonrası salınım evresi). Başka sonlu sabit nokta yok
   (x>0'da s(x)<0 katı ⇒ X_*<0 ve X' ancak eğri üzerinde sıfır; eğri sabit nokta değildir
   çünkü üzerinde x' = √6 X_* ≠ 0).

Örnekler (λ=0.1): x=0.3 → X_*=−2.709 (fiziksel dışı, λ_t=+19.0);
x=0.5 → X_*=−1.613 (fiziksel dışı, λ_t=+4.80); x=0.8 → X_*=−0.988 (fiziksel, λ_t=−0.070,
kabarma değil |X|>1/√3); x=1.0 → X_*=−0.776 (fiziksel, çekici, henüz ε_H>1);
x=2.0 → X_*=−0.332 (kabarma bölgesi, çekici); x=5.0 → X_*=−0.037 (kuvvetli çekici).

## Q68 hatasının düzeltilmesi
Q68 S2 kanıtında "fixed_point_SR" örneklerinin bir kısmı |X_SR|>1 formel noktalardı
(x=0.5: λ=0.02'de −1.629, λ=0.1'de −1.613, λ=1'de −1.437) ve yanlarında pozitif
özdeğerler (+4.96, +4.80, +3.20) duruyordu; rapor metni bunları "çekici sabit nokta"
diliyle sunmuştu. Q69 düzeltmesi:
- |X_SR|>1 noktaları fiziksel çekici testi **sayılmaz** (bölge dışı formel uzantı).
- Pozitif λ_t bu noktalarda zaten itici olduğunu analitik olarak gösterir; çelişki yok,
  sınıflandırma hatası vardı.
- Fiziksel SR kabarma kolu her λ için x ≳ x_infl(λ) (|s(x)|<√2) bölgesinde mevcut ve
  λ_t=−3(1−X_*²)<0 ile çekicidir; arka plan yörüngeleri bu kola oturur (boyutsuz
  sonuçlar Q68'den aynen korundu — arka plan hesabı bu sınıflandırmaya dayanmıyordu).

Kanıt: `evidence/Q69_T1_T2_NORMALIZATION_PHASESPACE.json` (phase_space, invariant_lines_X_pm1).
