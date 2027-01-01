# Q72 Mod Raporu — Bağımsız Normalizasyon Türetimi ve Yakınsama

Motor bağımsızdır (Q71 kodu import edilmez). Konvansiyonlar:
`u_k = a_phys δψ_k`, `a_phys = e^{Nb−Nb_end}` (endpoint=1),
`δψ_k = u_k/a_phys`. Wronskian konvansiyonları aşama aşama:
konformal `W_η = u u*_{,η} − u* u_{,η} = i`; Nb-zamanında
`W = a_phys H (u u*' − c.c.)`; kozmik zamanda
`W = a_phys³(δψ δψ̇* − c.c.)` — üçü de aynı fizikseldir (dönüşüm faktörleri
raporlarda açıkça yazılır). Birimler: δψ_k Fourier modu,
⟨δψ²⟩ = ∫dln k_phys³|δψ_k|²/(2π²) olduğundan [δψ_k]=GeV^(−1/2).

## 1. Bağımsız türetim

**Pivot ara değişkeni.** Q71'in utilde'ı (pivot-normalizasyonlu, ã=e^{Nb})
ile fiziksel değişkeni karıştırma riski Q72'de yapısal olarak giderildi:
Q72 motoru başından itibaren `a_phys = e^{Nb−55}` ile çalışır; Nb segmenti
doğrudan fiziksel `u_k(Nb)` denklemini çözer:
`u'' + (1−ε)u' + [κ² + μ² − (2−ε)]u = 0`, κ=k/(aH)=kc(mψ/H_*)/(a_phys h),
μ²=m_eff²/H².

**NF cebrinin bağımsız kontrolü.** C²=e^{Nb_end}/H_* ve
δψ = C·utilde/a_phys zincirinden NF=exp(3Nb_end/2) sembolik olarak
yeniden türetildi (Q72_T2a, sympy artığı "0"). Boyut analizi:
[C²]=GeV^(−1) ✓ (u GeV^(−1/2) olduğundan C² Gev^(−1) zorunludur);
[NF]=boyutsuz ✓ Nb boyutsuz olduğundan.

**Nicelikler ayrı ayrı** (kc=0.001; diğer modlar JSON'da):

| Nicelik | Değer | Birim |
|---|---|---|
| Pivot-normalizasyonlu utilde (ölçekli) | ũ_s(Nb) — motor içi | — |
| Endpoint-normalizasyonlu kanonik mod | u(Nb_end)=δψ(Nb_end) (a_phys=1) | GeV^(−1/2) |
| \|δψ_k(endpoint)\| | 3.318×10⁻⁷ (Q71: 3.318×10⁻⁷) | GeV^(−1/2) |
| dδψ/dNb (endpoint) | (u'−u)/a formu, sembolik doğrulandı | GeV^(−1/2) |
| dδψ/dt = H_*·h·dδψ/dNb | post başlangıcı olarak kullanıldı | GeV^(1/2) |
| Mutlak vakum genliği | u_i=1/√(2Ω_η,i H_*) | GeV^(−1/2) |
| amp_ref (Nb sonu örneklem max) | 1.336×10⁻⁶ (Q71: 1.335×10⁻⁶) | GeV^(−1/2) |

**Birim etiketi notu (kısmi Q71 hatası, ERR-Q72-02):** Q71 raporları δψ_k
genliklerini "GeV" diye etiketledi. Kendi varyans formülü
(`k³|δψ_k|²/(2π²)`, GeV² sonuçlu) [δψ_k]=GeV^(−1/2) gerektirir. Sayılar
aynı; yalnız birim etiketi yanlış. Varyans oranlarını etkilemez.

**MS normalizasyonu (tamamen yeni uygulama).** Q71'in ũ_MS yolu yerine
Q72, eğrilik modu R_k üzerinden gider: `R'' + [(1−ε)+2(z'/z)]R' + κ²R = 0`
(Nb zamanı), z=ã√6|X| (Mpl=1), BD başlangıcı κ=200'de. P_R V0 ile lineer
ölçeklenir; iki iterasyonda V0_MS=2.6250×10⁶⁴ (Q71 denetim değeriyle
%0.01 içinde), SR/MS oranı 0.9717. H_*=3.6211×10¹³ GeV.

## 2. Başlangıç vakumu ve yakınsama taramaları

Q71'in WKB-düzeltmeli başlangıcı yerine Q72 düz adyabatik başlangıç
kullanır (Ω_η ve log-türev terimiyle) ve derinliği tarar:

- **q0 taraması** (100/200/400/800; kc=0.001, 0.661, 50.12):
  |δψ_end|'de q0=800 vs 200 göreli değişim max **4.8×10⁻¹⁰**.
  Fiziksel yorum: q0=200'de WKB hatası ~1/q0²≈2.5×10⁻⁵ mertebesinde
  beklenirdi; ölçülen yakınsama bundan çok daha iyi çünkü (2−ε) ve μ²
  düzeltmeleri başlangıç anında adiabatik parametreye zaten dahil.
  Sonuç q0 seçiminden **bağımsız** (q0=200 standart olarak alındı).
- **rtol taraması:** kc=0.001'de |δψ_end| rtol=1e-12 vs 1e-8 farkı
  3.4×10⁻⁹.
- **Nb grid:** arka plan 4001 nokta CubicSpline; mod entegrasyonu DOP853
  rtol=1e-11 (varsayılan), atol=1e-12 (ölçekli değişken).
- Subhorizon koşulu: başlangıçta κ=q0=200 ≫ 1 her modda sağlanır;
  Nbi değerleri Q71 ile aynı (kc=0.001: Nb_i=41.73).

## 3. Denetim karşılaştırması (etiketli)

Q72/Q71 oranları: |δψ_end|(kc=0.001)=1.000, V0=1.000 (5 hane), H_* aynı,
Nbi aynı, büyüme oranları aynı. Bunlar **denetim karşılaştırmasıdır** —
beklenen değer kaynağı değil; Q72 iddiası, yukarıdaki bağımsız türetim ve
tarama yakınsamalarıdır. Uyum, iki bağımsız kod yolunun aynı fiziği
verdiğini gösterir.
