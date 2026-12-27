# O4.4 — Kanıt Sınıflandırması

**Etiket kümesi:** `MATHEMATICALLY_PROVEN` · `ANALYTICALLY_DERIVED` · `NUMERICALLY_REPRODUCED` ·
`CONDITIONALLY_SUPPORTED` · `UNRESOLVED` · `RETRACTED`

| Etiket | O4.4'teki anlamı |
|---|---|
| `MATHEMATICALLY_PROVEN` | Sembolik olarak ya da kesin bir eşitsizlikle kanıtlandı; sayısal doğrulama yalnızca teyit |
| `ANALYTICALLY_DERIVED` | Bir model/varsayım kümesi altında türetildi; ispat değil, gerekçeli çıkarım |
| `NUMERICALLY_REPRODUCED` | İki bağımsız sayısal yol veya kapalı form ile yeniden üretildi; ispat iddiası yok |
| `CONDITIONALLY_SUPPORTED` | Belirtilen koşullar altında destekleniyor; koşullar kaldırılırsa geçersiz |
| `UNRESOLVED` | Bağımsız matematiksel gerekçe olmadan sınıflandırılamaz |
| `RETRACTED` | Geri çekildi (O4.4'te hiçbir iddia bu etiketi almadı) |

**Dağılım (`O44_CLAIMS.json`):** `MATHEMATICALLY_PROVEN` 9 · `ANALYTICALLY_DERIVED` 2 ·
`NUMERICALLY_REPRODUCED` 3 · `CONDITIONALLY_SUPPORTED` 1 · `UNRESOLVED` 1 · `RETRACTED` 0.

---

## 1. Kanıtlanmış matematiksel ifadeler (9)

| ID | İfade | Dayanak |
|---|---|---|
| `O44-1` | `ψ = a^(−3/2)χ` ⇒ `χ̈ + Ω²χ = 0`, `Ω² = m_eff² − (3/2)Ḣ − (9/4)H²`; dönüşüm tersinir | sembolik, ileri + geri yön; iki arka planda `1e−12` doğrulama |
| `O44-2` | `−(9/4)H² ≤ 0` her zaman; `−(3/2)Ḣ = +(3/4)(Φ̇²+ψ̇²)/M_Pl² ≥ 0` her zaman | Einstein ikamesi ile sembolik |
| `O44-3` | `dE_ψ/dt = −3Hψ̇² + ½ṁ²ψ²` (kuvartikle `−λ_ψψ³ψ̇`) | kaynak denklemle türev; sembolik |
| `O44-4` | `E_ψ`, `m_eff²<0` iken belirsizdir; pencerenin %92'sinde negatif | karşı örnek `ψ̇=0` + ölçüm |
| `O44-5` | `G ≤ inf_{κ₀} ∫½(−3H+√(9H²+(κ₀−m²/κ₀)²))dt`, keyfî `H(t)`, `m²(t)` | logaritmik norm (matris ölçüsü) + Grönwall; 7 kontrolde ihlal yok |
| `O44-6` | `inf_{κ₀} μ = γ(H,|m²|)` (`m²<0`), `= 0` (`m²>0`) | durağan nokta `κ₀=√|m²|`; sembolik |
| `O44-7` | `Ẇ_r = −3H W_r` ⇒ ikinci büyüyen mod yok | sembolik |
| `O44-8` | `Ω² ≤ −κ² < 0` iken `G ≥ κΔτ − 1.5∫H dt − ln2` | Sturm karşılaştırması, `cosh` çözümü |
| `O44-10` | `Q = ½ṁ²ψ²` tek sektörler-arası kanal; `Q>0` = ψ'ye giriş | aksiyondan bağımsız yeniden türetme |

## 2. Analitik olarak türetilen ifadeler (2)

| ID | İfade | Koşul |
|---|---|---|
| `O44-9` | PTUM arka planı **asla tam periyodik değildir** (`Ḣ = −Φ̇²/(2M²) ≤ 0`), dolayısıyla Floquet üssü kampanya büyümesi olarak kullanılamaz | `Φ̇` sıfırdan farklı olduğu sürece; her geometride `ΔlnH`/periyot `≥ 1.16` |
| `O44-14` | Doğrusal teorinin geçerlilik tavanı `|ψ| < √(|m²|/λ_ψ) = |ψ_min|` **aynı zamanda** waterfall eşiğidir; doğrusal analiz waterfall'u çözemez | `λ_ψψ³` teriminin korunması durumunda |

## 3. Sayısal olarak yeniden üretilen ifadeler (3)

| ID | İfade | Sayı |
|---|---|---|
| `O44-12` | Sönüm, birincil satırların üssünü **artırır** (kapıya göre), çünkü `H` pencere içinde 2–4 mertebe düşer | `(1e61,1e11)`: `41.52 → 136.33`; `(1e63,1e11)`: `4.54 → 136.18`; `(1e64,1e11)`: `1.44 → 136.15` |
| `O44-13` | İniş fazında `ṁ² < 0` ⇒ genlik büyürken net aktarım ψ'den **dışarı**; tam pencerede `ṁ²>0` kesri 0.45, seküler net aktarım yok | muhasebe penceresinde `∫Q/∫3Hψ̇² = −0.394` |
| `O44-15` | Sentetik kontroller kapalı formu ve sınırı doğrular | `1.2e−15 … 2.5e−15`; Mathieu birinci mertebe `%0.16`; sınır ihlali yok |

## 4. Koşullu desteklenen ifade (1)

| ID | İfade | Koşul |
|---|---|---|
| `O44-11` | Beş sönüm-baskın geometrinin satırları çözüldü: 8 geçerli satır `RESOLVED_GROWTH`, 7 satır `INVALID_BACKGROUND`; tamamlayıcı iki geometride 1 `RESOLVED_NO_GROWTH`, 5 `INVALID_BACKGROUND` | **tek-alan FRW arka planı** (ψ geri tepkisi yok, homojen, bozunum kanalı yok) ve `|ψ| < ψ_min` koşulu altında. Arka plan modeli değişirse kararlar yeniden hesaplanmalıdır |

## 5. Çözülmemiş ifade (1)

| ID | İfade | Neden çözülmedi |
|---|---|---|
| `O44-16` | O4.3'ün `E1` (Φ_c = `ε_H = 1` uç noktası) ve `E2` (ön-kayıt metni ile kod aynı `V_eff`'i kullanır) iddiaları | `E1` için uç noktanın tanımı gereği `ε_H = 1` olması ispatı yapılmadı (O4.3 ölçümü `ε_H(Φ_c) = 2.017`); `E2` bir belge sözleşmesi sorunudur, matematiksel içerik değil. O4.4 bu iki iddiayı **yeniden sınıflandırmadı** |

## 6. Geri çekilen ifade (0)

Yok. O4.4 hiçbir iddiayı geri çekmedi; O4.2/O4.3'ün eski etiketlerine dokunmadı, yalnızca **kendi** yeni
sonuçlarını etiketledi.

## 7. Sınır durumlar ve karşı örnekler

| Durum | Sonuç |
|---|---|
| `m² > 0` (kararlı dal) | `inf_{κ₀}μ = 0`: sınır yalnızca "büyümez" der; spektral sönme daha hızlı (non-normal) |
| `Ḣ = 0` (de Sitter) | `Ω² = m² − (9/4)H²`: `m_ψ < 1.5H` ise büyüme yok |
| `κ₀` zamana bağlı | teorem değil, kestirim; bu yüzden `G_adiabatic_opt` ayrı alanda |
| Alt sınır aralıkları birleştirilirse | kesinlik kaybolur; `G_lower_composite_conditional` olarak ayrı ve `CONDITIONALLY_SUPPORTED` |
| Üs büyük ama `ψ₀ < floor` | satır `INVALID_BACKGROUND`; üs büyüklüğü geçerlilik demek değildir (G4 karşı örneği) |
| `G > G_nl = 1.96` | doğrusal analiz waterfall sonrasını **takip edemez**; ifade yalnızca "minimuma ulaşılır" düzeyindedir |

## 8. Etiketlerin kullanıcı talebiyle uyumu

* "Gerçek sonlu zamanlı büyüme" iddiası yalnızca `G_lower` (kesin alt sınır) ile verildi → `O44-11`.
* "Fiziksel enerji aktarımı" iddiası `Q`'nun işaretine ve `∫Q` ile `3∫Hψ̇²` karşılaştırmasına bağlandı → `O44-13`.
* Sentetik sonuçlar hiçbir PTUM iddiasının kanıtı olarak kullanılmadı → `O44-15` yalnızca yöntem doğrulaması.
* Hiçbir iddia `RETRACTED` almadı; eski kanıt geriye dönük değiştirilmedi.
