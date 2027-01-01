# Verimlilik ve Sayısal Sonuçların Yeniden Hesabı (Q57.1)

## 1. Politika

Q57'nin hiçbir değeri **silinmedi**. Her değer, tanımı ve konvansiyonu ile birlikte
sınıflandırıldı; yeni değerler yanına yazıldı. Yeniden hesaplanamayan nicelik `null` bırakıldı.

## 2. Karşılaştırma tablosu

| nicelik | Q57 kaydı | yeniden hesap (B) | yeniden hesap (A) | sınıflandırma |
|---|---|---|---|---|
| `η_signed` | `−2.4758e−11` | `−2.4748e−11` | **`−2.1618e−11`** | `CONVENTION_DEPENDENT (B)` + CONFIRMED |
| `eta_abs` | `6.7983e−11` | `6.7972e−11` | **`2.8778e−11`** | `CONVENTION_DEPENDENT (B)` + CONFIRMED |
| `∫Q dt` | `−7.1546e51` | `−7.1514e51` | **`−6.2469e51`** | `CONVENTION_DEPENDENT (B)` + CONFIRMED |
| `int_absQ dt` | `1.9645e52` | `1.9642e52` | **`8.3160e51`** | `CONVENTION_DEPENDENT (B)` + CONFIRMED |
| analitik kapasite | `9.9500e50` | `9.9500e50` | **`null`** | `CONVENTION_DEPENDENT (B)` + CONFIRMED |
| gereken uyarma | `9.9002e48` | `9.9003e48` | `9.9003e48` | `CONVENTION_INDEPENDENT` + CONFIRMED |
| `absQ/(H rho_Phi)` (esik ani) | `9.8749e−12` | `9.8749e−12` | `0.0` (ψ̇=0) | `CONVENTION_DEPENDENT` + CONFIRMED |
| `absQ/(H rho_Phi)` (kosu maks.) | `1.5015e−8` | `1.5015e−8` | `1.9546e−9` | `CONVENTION_DEPENDENT` + CONFIRMED |

**B değerleri Q57 ile `≤1e−3` (çoğu `≤1e−4`) içinde yeniden üretildi.** Farklar çıktı
ızgara çözünürlüğünden kaynaklanır (Q57 `n_out` = 16001, Q57.1 = 40001).

## 3. Her değerin hangi tanımdan geldiği

| değer | tanım | konvansiyon |
|---|---|---|
| `η_signed` | `∫Q_ψ dt / ρ_Φ(0)` | B (Q57'de etiketlenmemişti) |
| `eta_abs` | `∫abs(Q_ψ) dt / ρ_Φ(0)` | B |
| `∫Q dt` | Hilbert sektörü kaynağının integrali | B |
| analitik kapasite | `C_A psi^2 * abs(Delta Phi^2)/2` | B |
| gereken uyarma | `U(√2ψ_0) = μ⁴/(4λ_ψ)` | **yok** (tanım gereği konvansiyondan bağımsız) |
| `H` etkisi | `abs(Q_ψ)/(H rho_Phi)` | B |

## 4. Neden A için değerler farklı?

```
∫Q_ψ^B dt − ∫Q_ψ^A dt = ΔU = −9.0444e50 GeV⁴
η_B − η_A = ΔU/ρ_Φ(0) = −3.13e−12
```

`η_B = −2.4748e−11`, `η_A = −2.1618e−11`; fark `−3.13e−12` ✓ (sayısal özdeşlik `8e−8`
göreli doğrulukla sağlandı).

## 5. Kapasite ve gerekli uyarma

```
kapasite (B) = C_A ψ_0² |ΔΦ²|/2 = 9.9500e50 GeV⁴
gereken      = μ⁴/(4λ_ψ)        = 9.9003e48 GeV⁴
oran                              = 1.0050e2
```

Q57'nin "kapasite ≈ 100× yeterli" ifadesi **konvansiyon B'de** ve **psi'nin kendi ölçeğine
göre** doğrudur. Q57.1 şunu ekler: bu kapasite **işareti belirsiz** bir kapasitedir (kanal
kanonik yokuşta ψ'den enerji alır) ve `ψ = 0`'da **sıfırdır**. `A` için kapalı form analitik
sınır türetilmedi → **`null`**.

## 6. "Küçük H etkisi" ile "küçük aktarım" ayrı iddialardır

```
abs(Q)/(H rho_Phi)        <= 1.5e-8     (kucuk)
int abs(Q_psi^B) dt / rho_psi^B(0) = 1984  (psi sektorunun baslangic enerjisinin ~2000 kati)
```

Yani `H` üzerindeki etkinin küçük olması, ψ sektörüne giden/ondan alınan enerjinin küçük
olduğunu **kanıtlamaz**. İki iddia Q57.1'de ayrı raporlanmıştır.

## 7. Yeniden hesaplanamayanlar (`null`)

| nicelik | neden |
|---|---|
| konvansiyon A analitik kapasite sınırı | kapalı form türetilmedi |
| `Γ_ψ` (ψ→SM) | `Λ, g_ψH, C_f` kanonik değerleri yok |
| kuantum seed genliği `δψ_k` | homojen kodda evrilmiyor |

Bu üç nicelik için **hiçbir sayı üretilmedi** (uydurma katsayı yasağı).
