# TR-2 - Kuantum Başlangıç Durumu Denetimi

Kanıt: `evidence/Q60_STATE_AUDIT.json`, `Q60_STATE_BRANCHES.json`,
`Q60_BOGOLIUBOV.json`, `Q60_QUENCH_TEST.json`, `Q60_MODE_EQUATION.json`.

## 1. Kanonik metin ne veriyor

`main.tex:735-772` üç şeyi açıkça verir:

1. kanonik frekans `Ω_k² = k²/a² + m_eff² - (3/2)Ḣ - (9/4)H²`,
2. birinci mertebe adiyabatik başlangıç koşulu
   `X(t_i) = 1/√(2Ω_i)`, `Ẋ(t_i) = (-iΩ_i - Ω̇_i/(4Ω_i))X(t_i)`,
3. Wronskian kuralı `W = XẊ* - ẊX* = i` ve `Ω_f²>0` ile
   `|Ω̇_f/Ω_f²| < 0.1` raporlama kuralı.

Q60 bu üç ifadeyi bağımsız olarak yeniden üretti: iki türetme yolu arasındaki
bağıl fark 4.0e-8, Wronskian sapması 8.1e-11, `m_eff²` iki ifadesi arasında
1.6e-16. **Kontrol C1, C2, C3.**

## 2. Kanonik metin neyi vermiyor (12 girdi envanteri)

| Girdi | Durum |
|---|---|
| `Ω_k²` tanımı | CANONICALLY_SPECIFIED |
| 1. mertebe IC | CANONICALLY_SPECIFIED |
| Wronskian normalizasyonu | CANONICALLY_SPECIFIED |
| `m_eff²` tanımı | CANONICALLY_SPECIFIED |
| `α`, `Φ_c`, `E_th` | CANONICALLY_SPECIFIED |
| raporlama kuralı (`Ω_f²>0`, adiyabatiklik < 0.1) | CANONICALLY_SPECIFIED |
| `t_i` fiziksel seçimi | PARTIALLY_SPECIFIED |
| `t_i` bağımsızlığı | PARTIALLY_SPECIFIED |
| `|β_k|²` spektrumu | PARTIALLY_SPECIFIED |
| Hadamard / UV koşulu | **NOT_SPECIFIED** |
| 2. ve 4. mertebe adiyabatik vakum | **NOT_SPECIFIED** |
| de Sitter / Bunch-Davies türü özel durum seçimi | **NOT_SPECIFIED** |

Sonuç: **`QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED`** (12 girdinin 6'sı tam,
3'ü kısmi, 3'ü yok).

## 3. Beş dal aynı kuralla uyumlu

| Dal | Tanım | Durum |
|---|---|---|
| B0_CANONICAL_1ST_ORDER | kanonik IC | CANONICALLY_SPECIFIED |
| B1_ZEROTH_ORDER_WKB | `Ω̇` terimi atılmış | CONDITIONAL_BENCHMARK |
| B2_SECOND_ORDER_ADIABATIC | `W₂ = Ω - Ω̈/(4Ω²) + 3Ω̇²/(8Ω³)` | CONDITIONAL_BENCHMARK |
| B3_GENERAL_GAUSSIAN | `|β|² = 0.1(1+p)^{-4}` (UV'de p⁻⁴) | CONDITIONAL_BENCHMARK |
| B4_NON_HADAMARD | `|β|² = 0.5` (UV'de sabit) | REJECTED_FOR_PHYSICAL_RENORMALIZATION |

Kanonik kural (1. mertebe IC + Wronskian) B0, B1, B2 üçünü **birden** kabul eder;
kural dalı seçmez. B3/B4 "kanonik değildir" ama S7'de gösterildiği gibi B4'ün
reddi bir *ölçüm* sonucudur, keyfi bir tercih değil.

Kanıt (S7): durum farklarının kesme üsleri B1 3.08, B3 3.08, B4 3.51; buna
karşılık `Λ⁴` katsayısının çıplak değere oranı B1 -%0.4, B2 5e-5, B3 -%0.4,
**B4 %90**. Yani `|β|²`'si UV'de sabit kalan bir durum, hiçbir durumdan bağımsız
çıkarmanın gideremeyeceği yeni bir `Λ⁴` terimi üretir.

## 4. Ortak başlangıç hiperyüzeyi

Kural tüm modlar için aynı `t_i`'yi gerektirir. `κ ∈ {0.01, 0.1, 1, 10, 100}`
mod setinde kural ilk kez `τ_i = 0` (`N_i = -59.9963`) anında sağlanıyor;
en kötü adiyabatiklik ölçüsü 1.4e-23. Bu bir **seçim** değil, kuralın kendi
çıktısıdır; ancak kural `t_i`'nin fiziksel olarak neden o an olduğunu
söylemez (S1: PARTIALLY_SPECIFIED).

## 5. Bogoliubov katsayıları (1 e-kat evrim, `τ_i = 0 → ΔN = 1`)

| Dal | p/μ = 0.1 | 1 | 10 | 100 | 300 | 1000 |
|---|---|---|---|---|---|---|
| B0 | 7.41e-8 | 7.49e-8 | 2.25e-7 | 9.74e-5 | 4.48e-4 | 1.05e-4 |
| B4 | 0.500 | 0.500 | 0.499 | 0.508 | 0.483 | 0.518 |

B0'da `|β|²` UV'de azalıyor (en üst dekadda üs -1.20; **kontrol C9**), B4'te
sabit kalıyor (tasarım gereği). B0'ın `|β|²`'si p ile monoton değildir: kütle
egemen (küçük p) modlar en adiyabatik olanlardır — bu bir bulgu, hata değil.

Norm kontrolleri: `|α|²-|β|² = 1` ve `|W| = 1`, 1e-6 içinde (**C8**).

## 6. Analitik çapa: ani frekans (quench) testi

Arka plandan bağımsız test: `ω_i=1 → ω_f=2.5` ani geçişte
`|β|² = (ω_i-ω_f)²/(4ω_iω_f) = 0.225`. Sayısal: 0.225, rel 4.8e-15.
Sabit frekanslı boş durumda `|β|² = 0` (2e-32 altı). **Kontrol C7.**
Bu test Bogoliubov çıkarım kodunun kendisini doğrular; arka plandaki
sayılara bağımsız bir çapa sağlar.

## 7. Karar

`QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED`.

Durum **tanımlı** (B0 dalı kanonik), ama **tek değil**: kanonik kuralın kabul
ettiği en az üç dal var ve bunların stres-enerji katkıları kesmeye farklı
şekilde bağlı (TR-3). Hadamard koşulu ve yüksek mertebe adiyabatiklik
kanonik metinde yok; v2.4 denetimi de `HOLD` veriyor. Bu nedenle Q60 hiçbir
yerde "fiziksel `n_k` spektrumu" veya "vakum" ifadesini tek başına kullanmaz;
her sayı dal etiketiyle raporlanır.
