# TR-1 - Yönetici Özeti

**Paket:** `v2.7.29_q60_quantum_state_stress_energy_closure`
**Soru:** Kanonik metin (main.tex) ψ alanının kuantum başlangıç durumunu, bu
durumun stres-enerjisini ve arka plana geri tepmesini **tanımlıyor mu**; tanımlı
olan kısım **hesaplanabilir mi**; hesap **kapanıyor mu**?
**Birincil durum:** `QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED`
**Cevap:** Durum kısmen tanımlı; stres-enerji için çıkarma şeması ve yüksek
mertebe adiyabatik girdiler kanonik metinde yok (önceki paketlerde *tanımlı ama
sertifikasız*); geri tepme kapanmıyor. Ama korunum özdeşliği ve enerji aktarım
işareti hesaplanabilir durumda ve doğrulandı.

## 1. Ne ölçüldü (hepsi bağımsız motor, Q47-Q59 motorları import edilmedi)

**Arka plan (S3).** Kendi Friedmann + Klein-Gordon çözümü:
`h_i = 15.9428`, `τ_c = 4.680`, `h_c = 2.8536`, `N_c = 59.996`,
`m_eff²/μ²: 5881.414 → -49.983`, tek işaret değişimi. Q59 referansına göre
`h_i` rel 1.9e-4, `τ_c` rel 4.3e-3, `N_c` rel 5.5e-3, `m_eff²(başlangıç)` rel
1.6e-7. Fark `τ_c`'de: Q60 düz yavaş-yuvarlanma başlangıç hızı kullanır,
Q59'un IC'si yeniden kullanılmaz. Fiziksel sonuçlar (`m_eff²` geçmişi,
geçiş sayısı) etkilenmez.

**Mod denklemi (S2).** İki bağımsız yol (ψ denklemi, `X=a^{3/2}ψ` kanonik
denklemi) aynı çözümü veriyor: rel 4.0e-8. Wronskian `W_X=i` sapması 8.1e-11.
`m_eff²` iki ifadesi (`m_ψ²(αΦ²/E_th²-1)` ve `2cΦ²-m_ψ²`) rel 1.6e-16.

**Kuantum durumu (S1, S4, S5).** Kanonik metin **birinci mertebe adiyabatik
IC**'yi ve Wronskian'ı açıkça verir. Vermedikleri: Hadamard/UV koşulu, adiyabatik
mertebenin Hadamard için yeterliliği, `t_i`'nin fiziksel seçimi, `t_i`
bağımsızlığı, yüksek mertebe (2./4.) adiyabatik vakum, `|β_k|²` spektrumu.
12 girdinin 6'sı `CANONICALLY_SPECIFIED`, 3'ü `PARTIALLY_SPECIFIED`, 3'ü
`NOT_SPECIFIED`. Beş dal (B0 kanonik, B1 sıfırıncı mertebe, B2 ikinci mertebe,
B3 Gaussian uyarılmış, B4 Hadamard dışı) **aynı kanonik kuralla uyumludur**;
kural dalı seçmez. Ani frekans (quench) testi `|β|²` formülünü 4.8e-15 rel ile
doğruladı; Bogoliubov normu `|α|²-|β|²=1` ve `|W|=1` 1e-6 içinde.

**Stres-enerji (S6, S7).** Çıplak `ρ(Λ)` sekiz kesme değerinde ölçüldü ve
`c₄Λ⁴+c₂Λ²+c_ln lnΛ+c₀` modeline oturuyor (en büyük bağıl artık 3.3e-4).
`c₄ = 6.396e-3`, analitik `1/(16π²) = 6.333e-3` (%1.0 fark, kontrol C12).
İkinci mertebe adiyabatik çıkarma çıplak değeri `1e-6 … 1.7e-4` oranında
bastırıyor (Λ≤64). **Fakat** durum farkları kesmeye bağlı: B1 (mertebe 1) ve
B3 farkları `Λ³` (üs 3.08), B4 (`|β|²` sabit) farkı üs 3.51 ve `Λ⁴`
katsayısını %90 değiştiriyor. Yalnızca ikinci mertebe adiyabatik olan B2 farkı
yakınsıyor. Bunun standard anlamı: 4B'de sonlu `<T_μν>` için durumun **4.
mertebeye kadar** adiyabatik olması ve 4. mertebe çıkarmanın yapılması gerekir;
kanonik metin ikisini de sağlamaz.

**Enerji aktarımı (S8).** Lagrange'dan türetilen özdeşlik
`dρ/dτ + 3h(ρ+p) = ½(dm_eff²/dτ)⟨ψ²⟩` sayısal olarak sağlandı: rel 1.8e-4
(Richardson türevi ile). Basınç konvansiyonu ayrımı keskin: `p = ½ψ̇² -
(1/6)(k²/a²)ψ² - ½m²ψ²` özdeşliği sağlar, `(1/2)` katsayısı sağlamaz (rel 0.115).
Ölçülen aktarım `dU/dτ = -1.95e4 μ⁵`, işaret `FIELD_TO_BACKGROUND`.

**Kapanış (S9).** 9 adım: 1 MET (korunum özdeşliği), 2 PARTIAL (durum tanımı;
renormalizasyon şeması — v2.5/v2.6'da *tanımlı*, sertifikasız), 3 NOT_MET
(sonluluk, geri tepme sınırı, geç dönem eşleşmesi), 2 NOT_STARTED (geri tepme
denklemi, gözlenebilir), 1 NOT_CLOSED. `|ρ_ren|/ρ_bg = 2.0e-16` (Λ=256μ) ama bu
sayı **şemaya ve kesmeye bağlıdır**, sınır olarak ilan edilemez.

## 2. Ne iddia edilmiyor

- ψ vakumunun tam ve sonlu `<T_μν>`'sinin hesaplandığı,
- geri tepmenin kapatıldığı,
- gözlenebilir bir imza öngörüldüğü,
- Hadamard koşulunun kanonik kaynakta sağlandığı,
- Q59 sayılarının bağımsız yeniden üretildiği (yalnızca karşılaştırma),
- önceki paketlerin (v2.2-v2.6) hükümlerinin değiştirildiği.

## 3. Önceki hükümlerle ilişki

| Paket | Dosya | Hüküm |
|---|---|---|
| v2.4 | `INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json` | maturity `HOLD` |
| v2.5 | `RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json` | `DEFINED_NOT_CERTIFIED` |
| v2.5 | `BACKREACTION_VALIDITY_AUDIT_v2.5.json` | test-alanı yaklaşımı bu pencerede birkaç % düzeyinde geçerli; ekstrapolasyon lisansı değil |
| v2.6 | `SCHEME_DEPENDENCE_TABLE_v2.6.json` | `DEFINED_NOT_CERTIFIED` (11 ölçütten 5'i) |
| v2.6 | `MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json` | `G_counterterms_and_scheme_dependence = DERIVED` |

Q60'ın bağımsız ölçümleri bu hükümlerle **aynı yöndedir** ve onları
sayısallaştırır (Λ⁴ katsayısı ölçüldü; durum bağımlılığı üs olarak ölçüldü;
korunum özdeşliği doğrulandı).

## 4. Kapılar

| Kapı | Durum |
|---|---|
| G1 durum tekliği | MET DEĞİL (5 dal uyumlu) |
| G2 renormalizasyon şeması | MET DEĞİL (tanımlı, sertifikasız) |
| G3 sonlu `<T_μν>` | MET DEĞİL (durum farkları kesmeye bağlı) |
| G4 korunum özdeşliği | **MET** (1.8e-4 rel) |
| G5 geri tepme sınırı | MET DEĞİL (sınır şemadan bağımsız değil) |
| G6 geç dönem eşleşmesi | MET DEĞİL (reheating modeli yok) |
