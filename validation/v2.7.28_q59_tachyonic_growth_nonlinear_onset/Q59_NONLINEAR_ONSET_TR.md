# Q59 — Lineer Geçerlilik Sınırı ve Nonlineer Eşik Fizibilitesi

**Kanıt:** `evidence/Q59_NONLINEAR_CRITERION.json`, `Q59_ONSET.json`
**Karar:** `LINEAR_VALIDITY_LIMIT_DEFINED`, koşullu eşik: `NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED`

---

## 1. Önce potansiyel yapısı doğrulanır

`R_nl` tanımlanmadan **önce** `ψ` sektörünün potansiyeli kanonik kaynağa karşı sınanır
(`main.tex:355-360` Lagrangian + `362-364` `m_eff²`):

| Test | Sonuç | Durum |
|---|---|---|
| `V_kanonik = ½m_ψ²(αΦ²/E_th² − 1)ψ² + (λ_ψ/4)ψ⁴` vs kodlanan `V = ½m_eff²ψ² + (λ_ψ/4)ψ⁴` (3 genlik) | `8.5e-15 / 8.8e-15 / 1.2e-16` | ✔ |
| `m_eff²` kanonik vs kodlanan | `8.5e-15` | ✔ |
| `d²V/dψ²` sayısal vs analitik | `2.0e-07` | ✔ |
| `d⁴V/dψ⁴` sayısal vs `6λ_ψ = 0.6` | `3.2e-05` | ✔ |

Bu adım zorunludur: `U_Φψ = cΦ²ψ²` **varsayılmadı**, doğrulandı. Aksi hâlde `R_nl` tanımsız olurdu.

## 2. Lineer geçerlilik ölçütü

```
R_nl = |λ_ψ| ψ_rms² / |m_eff²| ,    R_nl = 1  ⇒  ψ_nl = sqrt(|m_eff²| / λ_ψ)
```

**Ölçütün geçerli olduğu bölge:** `|m_eff²|/m_ψ² > 1e-2`. Eşik geçişinde `m_eff² → 0` olduğundan
`ψ_nl → 0` olur ve **herhangi bir genlik** için `R_nl > 1` çıkar; bu bölge **yorumsuzdur** ve
değerlendirme dışında bırakılmıştır (kayıt: `criterion.caveat`).

**Moda bağlı değişken (ayrıca raporlanır):** `R_mode = λ_ψψ²/|ω_k²|` — gradyan terimi baskın olan
(moda göre ufuk altı) modlar için fiziksel olarak daha uygundur.

### 2.1 `ψ_nl` profili

| `ΔN` | `|m_eff²|/|m_eff²|_c` | `|m_eff|/H` | `ψ_nl` (GeV) |
|---|---|---|---|
| 0.1 | 0.277 | 1.457 | `1.665e13` |
| 0.3 | 0.749 | 3.226 | `2.737e13` |
| 0.5 | 0.997 | 6.030 | `3.157e13` |
| 1.0 | 0.986 | 13.899 | `3.141e13` |
| 1.5 | 0.993 | 26.867 | `3.152e13` |
| 2.0 | 0.999 | 59.686 | `3.161e13` |
| 3.0 | 1.000 | 263.93 | `3.162e13` |

`ψ_nl` geçişten ~0.3 e-kat sonra **plato** yapar: `≈3.15e13 GeV`. Bu, `|m_eff|`'nin eşik sonrası
`√(2c)Φ ≈ sabit` olmasındandır (bkz. §3).

### 2.2 Eşik genlikleri

| `R_nl` | `ψ_rms` (GeV) | Anlam |
|---|---|---|
| 0.01 | `3.603e11` | lineer rejim rahat |
| 0.1 | `1.139e12` | lineer rejim sınırda (`range_of_validity`) |
| 1.0 | `3.603e12` | **lineer yaklaşım geçersiz** |

`|m_eff|`'nin maksimumu `1.1393e12 GeV` (`ΔN = 0.00453`), yani `R_nl = 0.1` genliği tam olarak
`|m_eff|` mertebesindedir — bu bir tesadüf değil, ölçütün kendisidir.

## 3. Üç ayrı eşik: kuartik, etkileşim, arka plan değişimi

### 3.1 Kuartik terim eşiği
`λ_ψψ² ≳ |m_eff²|` ⇒ `ψ ≳ ψ_nl`. Yukarıdaki tablo bu eşiğin **genlik** ölçeğini verir.

### 3.2 Etkileşim terimi (`2cΦ²` vs `m_ψ²`)
`|m_eff²| = |2cΦ² − m_ψ²|`; oran `2cΦ²/|m_eff²|`:

Özdeşlik: `m_eff² = 2cΦ² − m_ψ²` ⇒ `2cΦ² = m_eff² + m_ψ²`.

| `ΔN` | `m_eff²/μ²` | `2cΦ²/μ²` | `2cΦ²/|m_eff²|` | Yorum |
|---|---|---|---|---|
| 0.1 | `−13.934` | `36.317` | `2.606` | `Φ < Φ_c` ama `2cΦ²` hâlâ `m_ψ²` mertebesinde |
| 1.0 | `−49.563` | `0.688` | `0.0139` | `Φ` sönümlendi, `m_eff² ≈ −m_ψ²` |
| 2.0 | `−50.226` | `0.0252` | `5.0e-04` | etkileşim terimi ihmal edilebilir |
| 3.542 | `−50.251` | `7.2e-04` | `1.4e-05` | saf `−m_ψ²` rejimi |

**Kritik okuma:** Eşik **geçildikten sonra** `2cΦ²` hızla **sıfıra** düşer (çünkü `Φ` genliği
sönümlenir) ve `m_eff² → −m_ψ²` olur. Yani geç evredeki negatiflik **saf bare `ψ` kütlesinden**
gelir; `Φ–ψ` bağlaşımı yalnızca **işaret değişimini tetikler** (geçiş anında `2cΦ² = m_ψ²`).
`Φ` salınımı `m_eff²`'yi modüle eder ama modülasyon derinliği `1.0034`'tür ve geç evrede katkı
`10⁻⁵` mertebesine iner — bu, büyümenin modülasyon güdümlü değil, **kalıcı negatif işaret güdümlü**
olduğunun ikinci kanıtıdır.

### 3.3 Arka plan değişimi
`ε_H = −Ḣ/H² = 1.0077` (eşik geçişinde). Yani **yavaş-yuvarlanma yoktur**; arka plan kinetik
baskındır. Bu, WKB/adiyabatik yaklaşımların geçiş civarında **%18 hata** yapmasının nedenidir:
`ΔN = 0.5`'te `γ_analitik = 4.678`, `γ_sayısal = 3.850` (göreli fark `17.7%`).

### 3.4 Modlar arası etkileşim aralığı
Mod-mod bağlaşma aynı `λ_ψψ²` mertebesindedir. `R_nl < 0.1` ⇒ `ψ_rms < 1.139e12 GeV` olduğu sürece
tek-mod lineer çözüm geçerlidir. `R_nl ~ 1` olduğunda **modlar arası etkileşim de** ihmal edilemez
hâle gelir; bu nedenle "tek modun nonlineer evrimi" bile Q59 kapsamında **hesaplanmamıştır**.

## 4. İndirgenmiş toy ODE (koşullu tanısal, kanonik değil)

**Model:** `ψ'' + 3hψ' + (m_eff²/μ²)ψ + (λ_ψ/μ²)ψ³ = 0` — homojen, `k = 0`, tek mod, metrik
pertürbasyonu yok. Başlangıç: `R_nl = 1` noktası (`ΔN = 1.0`, `ψ₀ = 3.141e13 GeV`, `ψ' = 0`).
Sıfır noktası `ΔN = 1`'e sabitlendi; birimler `τ = μt` ve `ψ` GeV olarak tutarlıdır.

| Koşu | `max|ψ|` (GeV) | `max/ψ₀` | `ΔN` ölçülen | Not |
|---|---|---|---|---|
| **nonlineer** (`λ_ψ = 0.1`) | `3.2329e13` | **`1.029`** | `2.742` | doygunluk; `τ = 80`'e kadar koştu |
| **lineer** (`λ_ψ = 0`) | `3.1406e16` | `1.0e3` (üst sınır) | `0.440` | `1e3×ψ₀` sınırına `ΔN = 0.44`'te çarptı |
| oran | `1.03e-3` | — | — | lineer çözüm **sınırsız**, nonlineer **doygun** |

**Yorum:** `R_nl = 1` ile başlayan bir modda lineer çözüm `ΔN ≈ 0.44` içinde `1000×` büyürken
nonlineer çözüm `ψ_nl` mertebesinde kalır. Yani **lineer analiz tam olarak `R_nl ~ 1`'de
geçersizleşir** ve kuartik terim büyümeyi doyurur. Bu bir **toy modeldir**:
3B, mod-mod bağlaşma, metrik geri tepmesi ve ısınma **yoktur**; kanonik sonuç olarak
**sunulmaz** (`CONDITIONAL_DIAGNOSTIC_NOT_CANONICAL`).

## 5. Sonuç ve durum

| Soru | Yanıt | Durum etiketi |
|---|---|---|
| Lineer yaklaşım hangi genlikte geçersiz? | `ψ_rms ≈ 3.6e12 GeV` (`R_nl = 1`); `1.14e12 GeV` (`R_nl = 0.1`) | `LINEAR_VALIDITY_LIMIT_DEFINED` |
| Kuartik terim büyümeyi doyurur mu? | Evet (toy ODE'de `1.03×ψ₀`'da kalır) | koşullu tanısal |
| Nonlineer rejime geçiş **gösterildi** mi? | **Eşik aşılıyor**, ama tam evrim **hesaplanmadı** | `NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED` |
| Gereken başlangıç genliği kanonik mi? | **Hayır** | `INITIAL_AMPLITUDE_NOT_SPECIFIED` |

**Yapılmayanlar:** tam nonlineer evolüsyon, 3B kafes, mod-mod bağlaşma, geri tepme, ısınma,
metrik pertürbasyonu ile `Φ–ψ` geri beslemesi. Bunlar Stage-5 kapsamındadır ve **CLOSED**'dır;
Q59 bunları başlatmaz.
