# Varsayımlar ve geçerlilik alanları

**Paket:** O4.3 — Bağımsız Matematiksel Çürütme Denetimi
**Amaç:** Her sonucun hangi varsayıma dayandığını, varsayımın hangi bölgede geçerli olduğunu ve
**nerede çöktüğünü** tek tabloda göstermek.

---

## V.1 Sabit girdiler (salt-okunur, P01 v1.0)

| nicelik | değer | kaynak |
|---|---|---|
| `M_Pl` | 2.435 × 10¹⁸ GeV | P01 v1.0 (hash `e384e6f1…`) |
| `λ_φ` | 0.02 | P01 v1.0 |
| `E_th` | 1 × 10¹⁶ GeV | P01 v1.0 |
| `Φ_c` | 2.401465 × 10¹⁸ GeV (= 0.98623 M_Pl) | P01 v1.0 |
| `α = (E_th/Φ_c)²` | 1.733993 × 10⁻⁵ | türetildi |
| `V0` | 1e55, 1e58, 1e61, 1e63, 1e64 GeV⁴ | P01 v1.0 |
| `m_ψ` | 1e11, 1e13, 1e15 GeV | P01 v1.0 |
| `λ_ψ` | 0.01, 0.1, 1.0 | P01 v1.0 |
| `phi_offset` | 0.01, 0.1 | P01 v1.0 |
| `t_span` | 20 μ⁻¹ | P01 v1.0 |
| eşik bloğu SHA-256 | `fd233d2b…` (doğrulandı) | P01 v1.0 |

Bu paket bu değerlerin **hiçbirini değiştirmez** (`O43_IMMUTABILITY.json`).

## V.2 Varsayım tablosu

| # | varsayım | nerede kullanılıyor | geçerlilik alanı | nasıl çöküyor |
|---|---|---|---|---|
| V1 | Homojen, `k = 0` kesiti; inhomojen modlar yok | A, B, C, D | tüm paket | ölçek altı modlar, gravitatyonel kümelenme yok sayılıyor |
| V2 | `Φ(t) = A_Φ cos(m_Φ t)` (harmonik, tek frekanslı) | A | `V_eff` kuadratik yaklaşımı | `A_Φ ≳ Φ_c` için potansiyel kuadratik değil; ızgarada `ρ = 0.99` sınırda |
| V3 | `3H δψ̇` ihmal edilebilir | A | `1.5H/γ ≤ 0.10` ⇒ 10/15 satır | 5 satırda 0.24 … 69 (bkz. A §A.8) |
| V4 | `H = √(V_c/3M_Pl²)` (uç-nokta değeri) | C | `ψ` geri tepmesi küçükken | 11/45 satırda `|V_min| ≥ ρ_Φ` |
| V5 | `A_Φ = 0.99516 Φ_c`, `duty = 1` | C (temel sınıflama) | **yalnızca O4.2 tanımı** | ön-kayıt başlangıcı `Φ₀ = 1.01 Φ_c` ⇒ `min|m_eff²| = 0`, `G_lower = 0` |
| V6 | `γ` monoton artan | C | `H > 0`, `x > 0` | çökmez (kanıtlandı: `dγ/dx = 1/√(9H²+4x)`) |
| V7 | Floquet üssü sonlu pencereyi betimler | A, C | ≥ 1 periyot ⇒ 18/45 | 27/45 pencerede 1 periyottan az |
| V8 | Çevrim ortalaması + virial teoremi | D | sınırlı, sönümsüz yörünge | sönüm varsa `w`/`R` tanımları çevrim ortalaması olmaktan çıkar |
| V9 | `y ≥ 1`, `Qy ≥ 1` (Cauchy–Schwarz) | D | tüm fiziksel yörüngeler | ÇS eşitliği yalnızca durağan alan (`Q = y = 1`, `w = 0/0`) |
| V10 | Ham ve çıkarılmış konvansiyonlar eşdeğer | B, D | dinamik için doğru | `w` için **yanlış**: `w_raw ≠ w_exc` |
| V11 | `Φ_c` bir parametredir | A, C, E | zorunlu | `ε_H(Φ_c) = 2.017`, yani "ε_H = 1 uç noktası" değil |
| V12 | Ön-kayıt metni ile kod aynı `V_eff`'i kullanır | hepsi | **doğru değil** | metin `exp(−λΦ²/2M²)`, kod `exp(−λΦ²/M²)`; `V_c` oranı 1.9903, `H` oranı 1.4115 |

## V.3 Geçerlilik haritası (denetim → bölge → sonuç)

| denetim | sonucun geçerli olduğu bölge | bölge dışında ne olur |
|---|---|---|
| A (işaret) | `η = q²/(4A²(1+A²)) ≪ 1` **ve** `1.5H/γ ≤ 0.1` | düzeltme büyür (%34 → %765), işaret sayısal olarak taranmalı; 5 satırda sönümleme baskın |
| A (pompalama) | yok — **evrensel değil** | `(A, q) = (1, 5)`'te `μ/A = 1.52` |
| B (enerji) | tüm `(Φ, ψ, Φ̇)` | yalnızca homojen kesitte; parçacık/entropi yok |
| C (yeterlilik) | `A_Φ < Φ_c` **ve** `duty = 1` **ve** `|V_min| ≪ ρ_Φ` **ve** ≥ 1 periyot | 4 koşuldan biri düşünce yeterlilik sayısı 29 → 0 |
| D (eşikler) | uyarım konvansiyonu, `Q ≳ 4/3` | `1 ≤ Q < 4/3` şeridinde `w_exc` sınırsız; ham konvansiyonda `y` tamamen düşer |

## V.4 IHMAL EDİLEN ETKİLER (bilinçli olarak kapsam dışı)

1. **Gravitatyonel geri tepme**: `ψ` büyümesinin `H(t)`'yi değiştirmesi; `Q` geri tepmesi `A_Φ`'yı değiştirir.
2. **Rezonans dışı frekans içeriği**: `Φ` salınımı harmonik varsayıldı; gerçek `V_eff` anharmoniktir.
3. **Termal/parçacık üretimi**: bu paket hiçbir "ısınma" veya "reheating" hesabı yapmaz.
4. **Işınım ve diğer sektörler**: evrende yalnızca `Φ` ve `ψ` vardır.
5. **Kuantum düzeltmeleri, döngü katkıları, eğrilik (loop) düzeltmeleri**.
6. **`Φ_c`'nin kökeni**: `ε_H(Φ_c) ≠ 1` olduğu için `Φ_c` zorunlu bir parametre olarak alınmıştır.

## V.5 Sınırların özeti (tek paragraf)

Bu paketin sonuçları **klasik, homojen, iki alanlı bir modelin cebirsel ve yarı-analitik** özellikleridir.
Hiçbiri gözlemsel bir doğrulama değildir; hiçbiri "PTUM evren üretir" ifadesini desteklemez. En güçlü
sonuç (Denetim B) bir enerji aktarım özdeşliğidir; en zayıf sonuç (Denetim C'nin yeterlilik sayımı) modelin
kendi başlangıç koşuluyla çelişir. Varsayım düşürüldüğünde sonucun çökmesi bir hata değil, **denetimin
ürünüdür**.
