# Q70 — Friedmann Kimliği, Takyonik Mod ve Reheating Tutarlılık Kapanışı: Yönetici Raporu

**Hüküm: Q69'un fiziksel-ölçekli sonuçları Friedmann düzeltmesiyle daraldı; mod sınıflandırması kökten değişti ("17/25 tachyonic" → 0 kütle-takyonik, tamamı pump). Reheating kanonikte hâlâ NOT COMPUTABLE. Zincirler Q68 kimliklerine geri alındı (K3/K6 FAILED).**

Q69 başlangıç commit'i `390f477`; CI kaydı: 8 success / 4 skipped (skipped başarı sayılmadı).
Sınırlar korundu: PR #37 OPEN/DRAFT, PR #36 OPEN/unmerged, Gate 5 NOT MET, Stage-5 CLOSED,
P01 NOT STARTED, `main.tex` değişmedi, Q69 ve önceki paketler salt-okunur (Q69 içerik SHA 20/20 OK;
manifestteki tek eksik girdi geçici `__pycache__` .pyc girdisidir — hata defteri Q70-ERR-08).

## §9 sorularına cevaplar

**1. Q69 normalizasyon tablosunda hangi sayılar değişti?**
Üç normalizasyon ayrıldı (ayrıntı T2 raporu): ε_*, `main.tex`'te **tanımsızdır**
(3 geçiş, tanım satırı yok; bağlam ε_V önerir, repo scripti exact-MS kullanır).
Tercih edilen benchmark exact-MS (P_R(k_*)=A_s doğrudan) ile λ=0.02:
V0 = 2.702e64 → **2.625e64 GeV⁴** (−2.9%), V0^{1/4}=1.273e16 GeV (makale tablosu 1.27e16'ya en yakın),
H_*/m_ψ = 3.675 → **3.621**, m_Φ/m_ψ = 1.350 → **1.331**, m_eff/H_* = 2.874 → **2.917**.
ε_V/ε_H = 1.013–1.015 (8 satırda); ε_H-normalizasyonunda P_R/A_s = 1.029–1.033.

**2. Hubble kimliği düzeltmesi hangi mod sonuçlarını etkiledi?**
Q69'un `1−3X²` faktörü pivotta %0.05 hataydı (H_wrong/H_correct=1.00046) ama endpoint'te
ıraksıyordu: Nb_end−0.05'te oran **2.976**, tarama maksimumu (Nb_end−0.001) **19.9**.
Doğru H(N) ile HJ↔kozmik-zaman uyumu 1.9×10⁻¹³. Etkilenenler: ã(t) eşlemesi, m_eff²/H²
splines'ları ve ω²<0 sınıflandırması (17→15 mod, ikisi de pump). Boyutsuz arka plan/MS
eğrileri pratikte değişmedi (fark <%0.1 pivotta) — dürüstlük için: pivot-ölçekli Q69
sonuçları bu hatadan neredeyse etkilenmedi; hasar mod sınıflandırmasındadır.

**3. 17/25 sonucu gerçek kütle-takyonikliği mi, negatif kanonik frekans mı?**
**Negatif kanonik frekans (pump), tamamı.** λ=0.02'de Nb segmentinde kütle-takyonik süre
(m_eff²<0) her modda **tam 0**; ω²<0 süreleri (0–0.33 efold) birebir pump-only.
Q69'un durduğu noktada (Nb_end−0.05) bütün modlarda m_eff²/H²>0 (eşik öncesi; örnek:
meff²/H²=+0.31, qp²=−0.77, pump payı 1.40). Φ_c, ε_H=1 bitişinden
Δτ=3.25×10⁻⁷ (H_* birimi) **sonra** geçiliyor (x_end−Φ_c=+8.3×10⁻⁸). Gerçek kütle
takyonikliği λ=0.5'te bitiş öncesi 0.22–0.23 efold mevcuttur (spot kontrol) — Q69'un
λ=0.02'ye genellenen etiketi yanlıştı.

**4. Fiziksel δψ_k büyümesi gösterildi mi?**
Evet. Post-endpoint kozmik-zaman devamıyla (Φ, Üçüncü denklem: Φ önce Φ_c'yi,
τ=4.40'ta Φ=0'ı geçip salınır): düşük-k modlarında δψ büyümesi ×7.6×10⁷ (τ≤80, oran
0.227/τ < √|m_eff²|/H_*=0.276 sınırı ✓); kc≳0.22'de büyüme yok (≤1, salınımlı).
ω²>0 ∧ adyabatik ∧ Wronskian ∧ out-rejim koşullarının **hepsini** sağlayan mod: 4/25
(kc=13–50, β²=2×10⁻⁵…9×10⁻⁴). Kalanlarda n_k tanımsız bırakıldı, sıfır yazılmadı.

**5. Eşik sonrası kuantum üretim hangi koşullarda hesaplanabilir?**
Yalnızca deterministik homojen arka plan + lineer modlar: Φ_c geçişi sonrası
m_eff²<0 kalıcı olduğundan (Φ salınımları Φ_c altında kalır, sönümlenir) lineer
büyüme hızla ψ₀ ölçeğini aşar → **lineer teori kendini tüketir**; ötesi NOT COMPUTABLE
(Stag-5 kapalı, lattice yok). Hesaplanabilir kısım: geçiş zamanları, süreler,
büyüme faktörleri ve adyabatik rejimdeki β² değerleri (yukarıda).

**6. Boyut-5 operatör hangi sıcaklık rejiminde hangi kanalla bozunuyor?**
T < T_EW (~160 GeV): iki-cisim, Γ=Σv²m_osc/(16πΛ²) (makale katsayılarıyla türetildi,
top β-düzeltmesi ihmal edilebilir mertebede). T > T_EW: üç-cisim
ψ→ff̄H kanalları, tek-kanal Γ₁=|C|²m_osc³/(1536π³Λ²) (Dalitz integrali 1/48 sayısal
doğrulandı), kanal ağırlıkları: nötr 2|C_d|²+2|C_u|², yüklü |C_d−C_u*|²+|C_u−C_d*|²
(girişimli, N_c=3), lepton 4|C_e|². Öz-tutarlı rejim iterasyonu: Λ=10¹⁴ GeV
benchmarkları kırık-faz varsayımıyla T_rh=1100–5044 GeV verir (>160 GeV → **geçersiz**);
doğru rejim kırılmamış üç-cisimdir, T_rh≈7–8×10¹² GeV (vakum genişliği; termal kütleler
ihmal — KOŞULLU). Λ=10¹⁶ GeV universal: T_rh=50 GeV, kırık faz öz-tutarlı.

**7. SM Yukawa kısıtları reheating parametrelerini sınırlıyor mu?**
Evet — koşullu olarak (ayar-iptali varsaymadan): ψ₀=C_f katkısı δy_f=ψ₀C_f/Λ,
|C_f| ≤ y_fΛ/ψ₀. Λ=10¹⁴'te |C_e|≤9.2×10⁻⁶, |C_t|≤3.13. Universal C=1 deseni
hafif fermiyonlarda Λ≲10¹⁹ GeV'de dışlanır; BBN Σ alt sınırı (Σ_min(10¹⁴)=4.2×10⁻¹²)
Yukawa üst sınırı Σ_max^Yuk(10¹⁴)=29.4 ile çelişmez — pencere açık ama flavour-deseni
zorunlu olarak hiyerarşik olmalı. Portal: Γ=(gψ₀)²/(8πm_η) katsayısı 4 bileşen
sayımıyla doğrulandı; g_min=1.59×10⁻¹⁸. Q68'in 7.995×10⁻¹⁸ kaydı 64π mertebe
tahmininden gelir; Q69 raporundaki "8.9×10⁻¹⁹" alıntısı **hatadır** (kayıt dışı).

**8. BBN ve termalizasyon aynı parametre kümesiyle sağlanabiliyor mu?**
Cebirsel olarak evet (uzantı benchmarklarında): Γ_BBN(4 MeV, g_*=10.75)=7.13×10⁻²⁴ GeV;
**Λ ≤ Λ_max(Σ)=4.885×10¹⁹√Σ GeV** (Q69'un Λ≥ yönü hatalıydı — düzeltildi);
Σ_min(M_Pl)=2.49×10⁻³. Termalizasyon: Γ≥H koşulu T_rh tanımı gereği sağlanıyor;
plazma saçılma hızı hesaplanmadı → termalizasyonun kendisi NOT COMPUTABLE (GAP-04).
Kanonik parametreler olmadığından kanonik T_rh yine **NOT COMPUTABLE**.

**9. Korunan / superseded / FAILED:**
Korunan: boyutsuz arka plan, MS eğimleri (<%0.1 H-düzeltme etkisi), aktarım cebri,
ΔN katsayıları, CW küçüklüğü yönü. Superseded: Q69 fiziksel-ölçek tablosu (yeni
benchmark yukarıda), "17/25 tachyonic", Q69 Λ≥ yönü, Q69 portal alıntısı, Q69 zincir
etiketleri. FAILED (Q68 kimlikleriyle): **K3, K6** (reheating halkası), K4/K5 PARTIAL
(⟨T_μν⟩_ren yok), K2/K7 PARTIAL (likelihood yok), K1 KOŞULLU DOĞRULANDI.
NR-1…7 rolleri `Q70_CHAIN_MATRIX.json`'da Q68 tanımlarıyla güncelli.

**10. K1–K7 güncel statüler:** K1 CONDITIONALLY VERIFIED · K2 PARTIAL · K3 FAILED ·
K4 PARTIAL · K5 PARTIAL · K6 FAILED · K7 PARTIAL. (Q69'un yeniden numaralandırması geri alındı.)

Kanıt: `evidence/Q70_T0…T7_*.json`, kontroller **34/34 PASS**; testler 16/16;
tam regresyon **3263 passed/1 skipped**. Hata/gap defteri: `Q70_ERROR_GAP_REGISTER.json`
(8 hata kaydı ERR-01…08, 6 açık gap).
