# Aktarım Verimliliği ve Analitik Sınırlar (Q57)

## 1. Tanım ve gerekçe

```
η_{Φ→ψ} = ΔE_ψ / E_{Φ,available}
ΔE_ψ  = ∫ Q_ψ^0 dt          (Hilbert sektörü, GeV⁴)
E_{Φ,available} = ρ_Φ(t=0)  (eşik anındaki fuel enerjisi)
```

**Gerekçe:** Küresel (global) enerji korunumu **varsayılmadı**. Genişleyen evrende sektör
enerjileri korunmaz; bu yüzden yerel/kovaryant korunum `∇_μ T_i^{μν} = Q_i^ν` ve bunun FRW
arka planındaki izdüşümü `ρ̇_i + 3H(ρ_i+p_i) = Q_i^0` kullanıldı. `Q_ψ^0 > 0` ψ sektörüne
enerji **girişi** demektir (main.tex:2601-2605, işaret konvansiyonu orada tanımlıdır).

## 2. Analitik sınır

Tek yönlü yokuş boyunca (`|ψ|` sabit kabul edilerek):

```
|ΔE_ψ| ≤ C_A ψ_max² |Δ(Φ²)| / 2 = 9.95e50 GeV⁴        (Φ: Φ_c → 0, ψ = ψ_0)
```

Bu sayı, quartik eşiğe ulaşmak için gereken uyarma enerjisiyle (`9.90e48 GeV⁴`) karşılaştırıldığında
`~100×` büyüktür. Yani **psi sektörünün kendi ölçeğine göre** kanal kapasitesi yeterlidir.
Ancak:

* işaret kanonik yokuşta **negatiftir** (kapasite ψ'ye enerji **akıtmaz**, ψ'den **alır**);
* ψ=0'da kapasite **sıfırdır** (kanal hiç devreye girmez).

## 3. Hesaplanan değerler (referans koşu, doğal olmayan seed s=1)

| nicelik | değer |
|---|---|
| `∫ Q_ψ^0 dt` | `-7.155e51 GeV⁴` |
| `∫ |Q_ψ^0| dt` | `1.965e52 GeV⁴` |
| `∫ Q_ψ,exc^0 dt` | `+1.775e52 GeV⁴` (kaydırılmış kayıt tutma) |
| `E_Φ,available` | `2.890e62 GeV⁴` |
| `η` (işaretli) | `-2.476e-11` |
| `|η|` | `6.798e-11` |
| `Q` negatif örneklem oranı | `0.526` |
| `max |Q|/(Hρ_Φ)` | `1.50e-8` |
| `max |Q|/(3Hρ_ψ)` | `4.15e2` |

**Yorum:** işaretli verim negatiftir; kanal, kanonik yokuş boyunca ψ'den enerji **alır**. Mutlak
değer `~1e-11` olduğundan yer değiştiren enerji, fuel bütçesinin ihmal edilebilir bir kısmıdır.
`|Q|/(3Hρ_ψ)`'nin büyük olması bir çelişki değildir: ψ sektörünün enerjisi kütle quench'i
sırasında sıfırdan geçtiği için oran patlar; bu, kayıt tutma teriminin tanımından kaynaklanır.

## 4. Benchmark / varsayımsal değerler (kanonik sonuç DEĞİL)

| koşu | sınıf | `R₄` (kuyruk) | `w` (kuyruk) | `∫|Q|dt` | `E_uyarma` | kapasite/gereksinim |
|---|---|---|---|---|---|---|
| Minkowski (`H=0`, `φ=0`) | **HYPOTHETICAL_CONTROL** | 0.20–0.33 | -0.38…+0.03 | 0 | — | — |
| `s₀ = 200 ψ_0` | **NON_CANONICAL_LARGE_SEED** | 0.623 | +0.375 | 1.24e55 | 1.58e58 | `9.6e-4` |
| `s₀ = 1000 ψ_0` | **NON_CANONICAL_LARGE_SEED** | 0.912 | +0.332 | 3.07e56 | 9.90e60 | `3.1e-5` |

Minkowski kontrolü `H=0`'da toplam `ρ < 0` olduğu için `H² ≤ 0` patolojisine girer ve
**kanıt olarak kullanılmaz**; yalnızca kayıt tutma uyarısı olarak listelenmiştir.

## 5. Kanonik olarak hesaplanamayan büyüklükler

1. `Γ_ψ` (ψ → SM bozunma hızı): `Λ`, `g_ψH`, `C_f` sayısal değerleri **yok**.
2. Kuantum mod üretimi `δψ_k`: homojen kodda evrilmiyor; **seed genliği kanonik değil**.
3. `χ–Φ_res` aktarımı: ayrı sektör çifti, Q57 kapsamı dışı.
4. Reheating sonrası entropi üretimi: kanonik sayısal girdi yok.

Bu büyüklükler için **hiçbir sayı üretilmedi** (uydurma katsayı yasağı).
