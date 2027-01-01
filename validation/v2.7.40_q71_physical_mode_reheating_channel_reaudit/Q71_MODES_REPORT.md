# Q71 Mod Raporu — Fiziksel Değişken, Wronskian, Varyans, Sonlu-Zaman β

Motor: `code/ptum_q71_engine.py` (bağımsız; Q70 import edilmez).
Regim: λ=0.02, exact-MS benchmark V0 = 2.6250×10⁶⁴ (P_R/As = 1.0292).
Kanıt: `evidence/Q71_T1_VARIABLE.json`, `evidence/Q71_T2_MODES.json`.

## 1. Değişken düzeltmesi — `at` ölçek faktörü değildir

Q70 kodu `at = exp(Nb)·h` değişkenini kullanıyordu ve bunu `a` gibi böldü.
Oysa `at = ã·h` ile `ã = e^{Nb}` olmak üzere `at = aH/(a_*H_*)`'dir.
Sembolik özdeşlik (sympy, kanıt Q71_T1):

```
u/at = (u/ã)/h = δψ_true / h ,   δψ_true = u/ã  (a_pivot = 1 birimiyle)
dδψ_true/dNb = (u' − u)/ã
d(δψ_Q70)/dNb = (u' − u(1−ε))/(ã·h)          [Q70'in kullandığı]
```

Yani Q70 alanı gerçek alanın `h`'e bölünmüşüdür ve Q70'in `(1−ε)` türev
dönüşümü doğru `1` yerine `dln(ã)/dNb` ile karıştırılmıştır; ε=1
endpoint'inde `−u` terimi tamamen düşer. Endpoint değerleri: h_e=0.18034,
ε_e=1.00000; değer oranı true/Q70 = 5.545. kc=0.001'de ölçülen türev oranı
0.2329 (Q71_T2b) — Q70 türevi endpoint'te nicel olarak yanlış.

**Mutlak normalizasyon (ikinci düzeltme).** kc ızgarası endpoint-normalizasyonlu
tanımlıdır: `k_phys(endpoint) = kc·mψ`, `a_phys(endpoint)=1`. Kod değişkeni
utilde ise pivot-normalizasyonludur (`ã=e^{Nb}`, ã(pivot)=1). Fiziksel alan
`δψ = u_phys/a_phys`, `u_phys = C·utilde`, C BD Wronskianından:
C² = ã(end)/H_* (moddan bağımsız; ara değerler sadeleşir) ve
`a_phys = ã/ã(end)` olduğundan

```
δψ_true = NF · utilde/(√H_*·ã),   NF = ã(end)^{3/2} = exp(1.5·Nb_end) = 6.75×10³⁵  (Nb_end=55.0)
```

Wronskian `W = a³(δψδψ̇*−c.c.)` bu joint dönüşüm altında değişmez —
nitekim ham kod da W(0)/i = 1 veriyordu (Q71_T2a: median sapma 8.5×10⁻⁸);
hata yalnızca δψ'nin **değerinde** ve büyüme oranlarının tanımındaydı.
Naif bağımsız kontrol: kc=0.001 endpoint |δψ| ≈ 3×10⁻⁷ GeV, ağır alan
süper-ufuk tahmini ~1.7×10⁻⁷ GeV ile aynı mertebe (Q70 kodu 4.9×10⁻⁴³
veriyordu — 35 mertebe yanlış).

## 2. Post-endpoint Wronskian: doğrudan ölçüm, sınırlar açık

Kozmik zamanda `W(τ) = a_phys³(δψ δψ̇* − c.c.)` checkpoint'lerde
(τ = 0, Φ_c geçişi, Φ=0, 10, 20, 40, 80) doğrudan hesaplandı.

| Segment | Ölçülen drift (41 mod) |
|---|---|
| Nb (endpoint'e kadar) | max 2.5×10⁻¹¹ |
| Post τ≤40 | max 1.27×10⁻⁶, median 4.1×10⁻⁸ |
| Post τ=80 | max 4.44×10³, median 41.7 — **iptal tabanı** |

τ80'deki büyük drift bir entegrasyon hatası değil, **çift-hassasiyet iptal
sınırıdır**: büyümüş mod neredeyse gerçek tekil çözüme yakınsar;
`Im(δψδψ̇*)` analitik κ(τ)=|δψδψ̇*|/|Im|_true ile ölçülür — kc=0.001'de
κ₈₀ = 9.5×10¹⁸ (analitik tanım: Im_true = |W(0)|/(2a³H_*·amp_ref²)).
κ·ε_mach ≈ 2 olduğundan W'un τ80'deki göreli hata zarfı ~10³–10⁴ doğal
ölçeklenir; ölçülen drift bu zarf içindedir (Q71_T2c2). rtol taraması:
τ≤40 drift rtol ile orantılı azalıyor (1e-10→1e-12: ~20×), τ80 drift
sıfıra gitmiyor — sınırın sayısal olduğu kanıtı. Doğrulama, κ·ε≪1 olan
τ≤40 + Nb segmentine dayanır; τ80 Wronskianı **başarı kriteri olarak
kullanılmadı**, tablo kanıtta aynen duruyor.

## 3. Sonlu-zaman β: sınıflandırma ve asimptotik out-basis yokluğu

Post-endpoint `ω²_τ = (k_phys/H_*)² + m_eff²/H_*²`. Φ→0 sonrası
`m_eff² → −mψ²` ve `k_phys = kc·mψ/a_phys(τ)` a_phys ile azalır; yani
her sabit comoving k için `ω²_τ → −(mψ/H_*)² = −0.07626 < 0`. Ölçülen:
kc=0.001'de ω²(τ=320) = −0.076262 (analitik −0.07626 ile %0.01 içinde).

Sonuç: **asimptotik out-vakum tanımlı değildir** (tachyonik asimptoti).
Bu yüzden τ=80 (veya herhangi bir sonlu τ) β'si asimptotik sayı olamaz.
Q71 yalnızca **sonlu-zaman adyabatik işgal sayısını** raporlar —
tanımlı olduğu yerde (ω²>0, |ω̇/ω²|≪1 koşulu ayrıca listelenir):

| kc | n_k(τ20) | n_k(τ40) | n_k(τ80) | adyabatiklik(τ80) |
|---|---|---|---|---|
| 7.54 | 4.37×10⁻⁴ | 1.92×10⁻⁴ | 1.57×10⁻² | 1.26 (tanımsız güvenilir) |
| 9.89 | 2.64×10⁻⁴ | 1.49×10⁻⁴ | 6.60×10⁻⁵ | 0.069 |
| 12.96 | 1.56×10⁻⁴ | 9.01×10⁻⁵ | 5.38×10⁻⁵ | 0.029 |
| 16.98 | 9.09×10⁻⁵ | 5.29×10⁻⁵ | 3.61×10⁻⁵ | 0.017 |
| 22.26 | 5.30×10⁻⁵ | 3.09×10⁻⁵ | 2.16×10⁻⁵ | 0.011 |
| 29.17 | 3.09×10⁻⁵ | 1.80×10⁻⁵ | 1.27×10⁻⁵ | 0.0079 |
| 38.24 | 1.80×10⁻⁵ | 1.05×10⁻⁵ | 7.40×10⁻⁶ | 0.0058 |
| 50.12 | 1.05×10⁻⁵ | 6.10×10⁻⁶ | 4.31×10⁻⁶ | 0.0043 |

kc ≤ 0.66: ω²_τ < 0 tüm post evrim boyunca → n_k **tanımsız** (JSON'da açık
None; sıfır yazılmadı). kc=7.54'te ω² τ≈80–160 arasında sıfırdan geçiyor:
adyabatiklik 1.26 — o noktadaki "sayı" işgal sayısı olarak güvenilmez.

Uzun-zaman (τ≤320) altkümesi: kc=50 n_k monoton azalıyor
(1.05×10⁻⁵→1.70×10⁻⁶), yakınsama yok; kc≤0.66 modları ω²<0'da kalıp
biçimsel olarak büyümeye devam ediyor (büyüme320 ~10³⁵×amp_ref — lineer
teorinin artık fiziksel anlam taşımadığı rejim, §4).

**Q70'in 4/25 β² değerleri** (kc=12.96: 8.8×10⁻⁴; 50.12: 2.1×10⁻⁵) yanlış
değişkende ve asimptotikmiş gibi sunulmuştu → **superseded**. Q71 sonlu-zaman
değerleri aynı modlarda 5.4×10⁻⁵ ve 4.3×10⁻⁶.

## 4. Alan genliği ve lineer rejim

Kesme-etiketli bare varyans `⟨δψ²⟩_bare = ∫ dln kc · k_phys³|δψ_k|²/(2π²)`
(41 mod trapezoidu), kriter √⟨δψ²⟩ ~ ψ_min(Φ)=√(−m_eff²(Φ)/λ_ψ),
ψ_min(τ≥80) = 3.162×10¹³ GeV:

| τ | kc≤2 | kc≤8 | kc≤32 | kc≤51 |
|---|---|---|---|---|
| 0 (endpoint) | 2.22×10¹² | 8.63×10¹² | 3.32×10¹³ | 5.71×10¹³ |
| 10 | oran 0.032 | 0.050 | 0.146 | 0.245 |
| 20 | 0.125 | 0.127 | 0.139 | 0.161 |
| 40 | 8.0 | 8.0 | 8.0 | 8.0 |
| 80 | 1.25×10⁵ | 1.25×10⁵ | 1.25×10⁵ | 1.25×10⁵ |

(tabloda τ≥10 için √var/ψ_min; tam tablo JSON'da). τ≥40'ta kesme-bağımsızlığı,
varyansın UV vakum kuyruğundan değil büyümüş kc≲2 modlarından geldiğini
gösterir. **Ancak** bare varyans renormalize ⟨δψ²⟩ değildir: adyabatik/
Hadamard subtraction için sonlu renorm koşulu seçilmedi (Q66/Q68'den beri
açık; keyfî koşul uydurulmadı) → **renormalize varyans NOT COMPUTABLE**.
İzin verilen hüküm sınırlıdır: bant-içi bare teşhis τ≈20–40 arasında
ψ_min'i aşıyor; bu, lineer teorinin kendi tutarlılık ölçeğine göre
sınırını aştığının kanıtıdır. Nonlinear sonrası (bu aşmadan nasıl
çıkılacağı) **uydurulmadı** ve iddia edilmedi.

## 5. Sınıflandırma özeti (§9)

- Pre-endpoint kütle-takyonikliği: Nb segmentinde **0** (41 mod; Q70 ile aynı,
  doğru Friedmann ile — bu sonuç değişken hatasından etkilenmez çünkü oran
  tanımı utilde üzerindenydi).
- Pump ω²<0: endpoint anında mevcut (Q70: 15/25 pump-only) — kütle
  takyonikliği değildir; ayrı raporlandı.
- Post-endpoint gerçek kütle-takyonikliği: m_eff²<0 Φ<Φ_c sonrası kalıcı;
  düşük-k modlarında ω²_τ<0 → büyüme buradan.
- Fiziksel genlik: §1 (NF düzeltmeli mutlak değerler).
- Sonlu-zaman β: §3 tablosu (8/41 mod, τ80).
- Asimptotik out-basis: **yok** (ω²→−(mψ/H_*)²).
