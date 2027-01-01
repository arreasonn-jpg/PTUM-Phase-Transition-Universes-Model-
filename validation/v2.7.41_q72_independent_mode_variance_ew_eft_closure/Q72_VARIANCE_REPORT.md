# Q72 Varyans Raporu — Bare/Bant Teşhisi ile Renormalize Varyansın Ayrımı

## Bağımsız bare varyans hesabı

`⟨δψ²⟩_bare(τ) = ∫ dln kc · k_phys(τ)³|δψ_k(τ)|²/(2π²)`,
`k_phys(τ) = kc·mψ/a_phys(τ)` (endpoint-normalizasyonu: kc=k_phys(end)/mψ).
Fourier konvansiyonu Q71 ile aynıdır (aynı formül); bağımsızlık mod
integrasyonundadır (MODES raporu). Trapezoid, ln kc ızgarası.

Bağımsız sonuçlar (√var [GeV], √var/ψ_min):

| τ | kc≤2 | kc≤8 | kc≤32 | kc≤51 |
|---|---|---|---|---|
| 0 | 2.22×10¹² | 8.63×10¹² | 3.33×10¹³ | 5.71×10¹³ |
| 10 | 9.63×10¹¹ (0.032) | 1.52×10¹² (0.050) | 4.44×10¹² (0.146) | 7.47×10¹² (0.245) |
| 20 | 3.93×10¹² (0.125) | 4.00×10¹² (0.127) | 4.37×10¹² (0.139) | 5.05×10¹² (0.161) |
| 40 | 2.53×10¹⁴ (8.00) | 2.53×10¹⁴ (8.02) | 2.53×10¹⁴ (8.02) | 2.53×10¹⁴ (8.02) |
| 80 | 3.95×10¹⁸ (1.25×10⁵) | 3.95×10¹⁸ (1.25×10⁵) | 3.95×10¹⁸ (1.25×10⁵) | 3.95×10¹⁸ (1.25×10⁵) |

Q71 değerleriyle τ=80 oranı 124892'ye kadar aynı (5 hane). Yakınsama:
41↔81 mod ızgarası farkı <%0.05 (τ80, kc≤51). Kesme taramasında τ≥40'ta
tüm kesmeler aynı değeri verir.

**Bant ayrışımı (τ=80, 81 mod):** varyansın IR (kc<0.1) payı %0.37,
orta bant (0.1≤kc≤2) %99.37, UV (kc>2) %0.01. Yani Q71'in "kesme-bağımsız"
bulgusu bağımsız hesapta da geçerli: baskın katkı, endpoint sonrası
takyonik büyümüş kc~0.1–2 modlarıdır; UV kuyruğu (kc>51 kesme dışı)
bu bant-içi teşhiste rol oynamaz. **Fakat** bu, bare varyansın kendisinin
kesme-bağımsız olduğu anlamına gelmez: kc>51 vakum kuyruğu renormalize
tanımda subtraction ile düşülür ve bant dışı katkı tanımsızdır.

## Renormalizasyon: neden NOT COMPUTABLE

Fiziksel ⟨δψ²⟩_ren için Hadamard/adiyabatik subtraction gerekir:
dört-mertebe adyabatik karşı-terimler (ψ'nin kütleli skaler olması
nedeniyle 0., 2. ve 4. adyabatik mertebeler) mod-frekansı ω_k'nin
WKB açılımından türetilir ve sonlu kısım bir renorm koşuluyla
(tanım noktası: örn. ⟨δψ²⟩_ren(Φ_ref)=0 veya MS şeması) sabitlenir.
Q66/Q68'den beri bu koşul **tanımlanmamıştır** ve Q72'de de keyfî
seçilmedi. Karşı-terim belirsizliği özellikle ψ_min karşılaştırmasında
kritiktir: sonlu kısım ~H²/(16π²)·(m_eff²/H²)² mertebesindedir ve
ψ_min² = mψ²/λ_ψ ile karşılaştırıldığında koşul seçimine duyarlı olabilir.

Bu yüzden: `RENORMALIZED_VARIANCE = NOT COMPUTABLE` (JSON'da açık).

## Doğrusal rejim hükmü — dört kavramın ayrımı

Kriter: ψ_min(Φ)=√(−m_eff²(Φ)/λ_ψ); τ≥40'ta ψ_min=3.162×10¹³ GeV.

1. **Bare diagnostic crossing** (bant içi): √var_bare ψ_min'i τ∈(20,40)
   aralığında aşıyor (τ20: 0.125 → τ40: 8.0). Bu, yalnızca bu bant
   içindeki bare toplamın aşımıdır.
2. **Renormalized fluctuation crossing:** NOT COMPUTABLE (yukarıda).
3. **Nonlinear field evolution:** bu aşımın ne zaman/neye evrileceği
   (λ_ψψ⁴ teriminin geri etkisi, mod-mod etkileşmesi) hesaplanmadı.
4. **Semiclassical backreaction:** ⟨T_μν⟩_ren girdisi yok; hesaplanmadı.

Hüküm: "lineer teori kendini tüketti" ancak (1) anlamında,
**CONDITIONALLY VERIFIED** bir bant teşhisidir. Kesin fiziksel nonlinear
başlangıç zamanı ilan edilemez; Q72 bu ayrımı korur ve hiçbir nonlinear
tamamlama önermez.
