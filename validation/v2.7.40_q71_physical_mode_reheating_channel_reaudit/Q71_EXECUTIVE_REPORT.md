# Q71 — Yönetici Raporu: Fiziksel Mod Değişkeni ve Reheating Kanal Denetimi

**Paket:** `validation/v2.7.40_q71_physical_mode_reheating_channel_reaudit/`
**Baz:** Q70 (`91b36fc`) — Q70 motoru/JSON/testleri salt-okunur, import edilmedi.
**Motor:** `code/ptum_q71_engine.py` — **24/24 PASS** (`evidence/Q71_CHECKS.json`).
**Testler:** `tests/test_ptum_q71_physical_mode_reheating_channels.py` — **24 passed**.
**Sınırlar:** PR #36 OPEN/unmerged; PR #37 OPEN/DRAFT; merge yok. Gate 5 NOT MET,
Stage-5 CLOSED, P01 NOT STARTED. `main.tex` değişmedi (öneri ayrı dosyada).

## Tek cümlelik sonuç

Q70'in iki fiziksel sonucu da **yanlış değişken/kanal varsayımlarıyla** elde
edilmişti; doğru kanonik değişkenle (δψ = u/a_phys, a_phys(endpoint)=1) ve
açık Dirac-trace kanal sayımıyla yeniden türetildiğinde: post-endpoint büyüme
niteliksel olarak korunuyor ama mutlak genlikler ve β sayıları superseded;
Γ₃ kanal toplamı `W = 12Tr(C_d†C_d)+12Tr(C_u†C_u)+4Tr(C_e†C_e)` olarak
doğrulanıyor ve Q70'in girişim terimleri reddediliyor; kanonik reheating ve
termalizasyon **NOT COMPUTABLE** kalmaya devam ediyor.

## 1. Değişken düzeltmesi (Q70 ERR — kritik)

Q70'in `at = exp(Nb)·h` değişkeni ölçek faktörü **değil**, `aH/(a_*H_*)`'dir.
Sembolik özdeşlik (Q71_T1): `u/at = δψ_true/h`. Yani Q70'in "fiziksel δψ"si
gerçek alanın `1/h` ile bölünmüşüdür; endpoint'te `h_e = 0.1803` olduğundan
değerler ×5.545 farklıdır. Q70'in türev dönüşümü `(1−ε)` kullanıyordu;
doğrusu `dδψ_true/dNb = (u'−u)/e^{Nb}` — ε=1 endpoint'inde Q70 türevi `−u`
terimini tamamen düşürüyordu. kc=0.001'de türev oranı gerçek/Q70 = **0.233**
(Q71_T2b).

İkinci hata: Q70'in `kc` ızgarası endpoint-normalizasyonlu (`k_phys(end)=kc·mψ`)
iken δψ pivot-normalizasyonuyla (`a_pivot=1`) bölünüyordu. Doğru mutlak
normalizasyon faktörü `NF = exp(1.5·Nb_end) = 6.75×10³⁵` (Nb_end=55.0),
BD Wronskianından türetildi (bkz. MODES raporu). Düzeltmeyle kc=0.001 için
`|δψ(endpoint)| = 3.32×10⁻⁷ GeV`, `amp_ref = 1.34×10⁻⁶ GeV`.

## 2. Büyüme, Wronskian, varyans, β (§9 sınıflandırması)

- **Büyüme (doğru değişken):** τ=80'de `|δψ|/amp_ref` kc=0.001 için **2.72×10⁷**
  (endpoint değerine göre ×1.09×10⁸); ızgara maksimumu kc=0.293'te 4.96×10⁷.
  Q70'in 7.6×10⁷–1×10⁸ sayıları **superseded** (farklı değişken); niteliksel
  sonuç — endpoint sonrası güçlü büyüme — korunuyor.
- **Wronskian:** Nb segmenti drift max 2.5×10⁻¹¹. Post segment τ≤40 drift
  max 1.27×10⁻⁶ (41 mod). τ=80'de büyümüş modlarda W çift-hassasiyet iptal
  tabanına (analitik κ₈₀ ~10¹⁸) ulaşıyor — drift max 4.4×10³ raporlandı ve
  κ·ε zarfıyla tutarlı olduğu gösterildi; gizlenmedi. BD mutlak normalizasyonu:
  median|W(0)/i − 1| = 8.5×10⁻⁸.
- **Bare varyans / lineer rejim:** Kesme-etiketli bare √⟨δψ²⟩, ψ_min(τ) =
  √(−m_eff²/λ_ψ) ile: τ=10'da oran 0.032 (kc≤2), τ=20'de 0.125, **τ=40'ta 8.0,
  τ=80'de 1.25×10⁵** (tüm kesmeler aynı — büyümüş IR modları baskın). Bu bir
  **bare teşhis**tir; renormalize varyans NOT COMPUTABLE (sonlu renorm koşulu
  Q66/Q68'den beri açık). Sınırlı anlamda: lineer teori, kendi varyans
  teşhisiyle τ≈20–40 arasında ψ_min ölçeğini aşıyor. Aşmak, nonlinear bir
  sonrası *kanıtlamaz*; uydurulmadı.
- **Sonlu-zaman β:** 41 modun yalnız **8'i** (kc=7.54…50.12) τ=80'de ω²_τ>0
  ile sonlu-zaman adyabatik işgal sayısına sahip. kc≤0.66 için ω²_τ<0 her
  yerde → n_k **tanımsız** (sıfır değil). kc=50'de n_k(τ): 1.05×10⁻⁵ →
  4.3×10⁻⁶ (τ80) → 1.70×10⁻⁶ (τ320) — hâlâ sürükleniyor, yakınsamış değil.
  Asimptotik ω²_τ → −(mψ/H_*)² < 0 (her sabit comoving k): **asymptotik
  out-basis yok**. Q70'in 4/25 β² sayıları (kc=12.96…50.12) bu sınıflandırmayla
  **superseded**; Q71 sonlu-zaman değerleri ~3–16× daha küçük.

## 3. Kanal açılımı ve aynı-Wilson Γ₂/Γ₃ (§5–§7)

Açık Dirac trace'leriyle (Q71_T5): kütlesizde `C_d–C_u` çapraz terimi **sıfır**
(max 1.8×10⁻¹⁵, `Tr[p̸₁P_R p̸₂P_R]=0`); kütleli çapraz tam olarak
`+4m₁m₂Re(C_dC_u)` (ölçülen = öngörülen = 0.0912) — SM fermion kütleleriyle
~10⁻²¹ bastırılmış. Q70'in `|C_d−C_u*|²` koherent toplamı **yanlış**; doğru
kanal sayımı:

`W = 12Tr(C_d†C_d) + 12Tr(C_u†C_u) + 4Tr(C_e†C_e)` (hedef form **kabul edildi**).

- Universal C=1: Q70 W=16 → doğru **W=84**, Σ=21 (Γ₂ aynı, T_broken≈5044 GeV
  her iki hesapta da aynı; T_unbroken Q70 8.22×10¹² → Q71 **1.88×10¹³** GeV).
- Tek down C_d=1: Q70 Σ=1 kullandı → doğru **Σ=3** (N_c iki-cisimde de);
  T_broken 1101 → **1910 GeV**; W=12 her ikisinde de (tesadüfen aynı).
- **Yukawa ortak kabulü (iptalsiz):** universal C=1 ve tek-down-d, Λ=10¹⁴'te
  Yukawa sınırlarını sırasıyla 1.09×10⁵ ve 1.17×10⁴ kat ihlal ediyor →
  **fiziksel benchmark sayılmazlar**. Tek-top (oran 0.319) ve hiyerarşik
  saturating (0.900) desenler geçiyor. İptal senaryosunda sonuç değişir —
  bu ayrı, açıkça etiketli bir varsayımdır (§7).

## 4. Sıcaklık/termal (§8)

Λ=10¹⁴ benchmarkları öz-tutarlılıkla kırılmamış fazda (üç-cisim); Λ=10¹⁶'da
çoğu kırılmış faza geçiyor. `g_*(T)` basamakları ayrı çevrelere uygulandı
(4 MeV: 10.75; ≥160 GeV: 106.75). **Termalizasyon NOT COMPUTABLE**:
Γ=H bir tanımdır, denge kanıtı değil; portal saçılma için kanonik g_ψH değeri
yok. BBN cebri: Λ ≤ 4.885×10¹⁹√Σ GeV (Q70 ile aynı, Λ_max(Σ=1) doğrulandı).

## 5. Zincir durumu

K1 CONDITIONALLY VERIFIED; K2 PARTIAL; **K3 FAILED** (yeni alt-kimlikler:
K3a mod değişkeni/normalizasyon CONDITIONALLY VERIFIED, K3b kanal/aynı-Wilson
CONDITIONALLY VERIFIED); K4 PARTIAL; K5 PARTIAL; **K6 FAILED** (K6a g_*/rejim
PARTIAL); K7 PARTIAL. Kanonik T_rh **NOT COMPUTABLE** — eksik parametreler
(Λ, C_f, g_ψH) uydurulmadı.

## Kanıt haritası

| Soru | Kanıt |
|---|---|
| a vs aH, türev dönüşümü | `evidence/Q71_T1_VARIABLE.json`, MODES §1 |
| Mutlak normalizasyon, büyüme | `evidence/Q71_T2_MODES.json` (NF, amp_ref_phys) |
| Wronskian drift + κ | `Q71_T2_MODES.json` (drift alanları), MODES §2 |
| Bare varyans vs ψ_min | `Q71_T2_MODES.json:variance_table`, MODES §4 |
| Sonlu-zaman n_k sınıflandırması | `Q71_T2_MODES.json:finite_time_nk_all_modes`, MODES §3 |
| Trace çapraz terimi, Dalitz | `evidence/Q71_T5_CHANNELS.json`, CHANNELS §1 |
| Aynı-Wilson benchmarklar, Yukawa | `evidence/Q71_T6_BENCHMARKS.json`, CHANNELS §2–3 |
| g_*/termal | `evidence/Q71_T7_THERMAL.json`, CHANNELS §4 |
