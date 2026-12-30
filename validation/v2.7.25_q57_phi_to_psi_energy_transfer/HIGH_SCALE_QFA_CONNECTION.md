# Yüksek Ölçekli Rejim ve QFA Bağlantısı (Q57)

## 1. QFA v1.0 değerlerinin yeniden doğrulanması

| nicelik | QFA kaydı | Q57 bağımsız yeniden hesap | fark |
|---|---|---|---|
| `μ` (probe: Φ = 0.99Φ_c) | `1.4107e12 GeV` | `1.4107e12 GeV` | 0 |
| `ψ_0 = μ/√λ_ψ` | `4.4609e12 GeV` | `4.4609e12 GeV` | 0 |
| `α = (E_th/Φ_c)²` | `1.7340e-5` | `1.7340e-5` | 0 |
| `H_c` | `4.0306e12 GeV` | `4.0306e12 GeV` | < 1e-15 |
| `3H_c/(2μ)` | `4.285825` | `4.285825` | **8.3e-16** |
| `h_c = H_c/μ` | — | `2.857217` | — |
| doğal IC `x_max` | `√2` | `√2` | 0 |
| doğal IC `R₄` | `1/2` | `0.5` (strict kriter sağlanmıyor) | 0 |
| `V₀ = 1e64` quartik satır | `0 / 42` | `0 / 42` | 0 |

## 2. Hubble sönümü aktarımdan bağımsızdır

Kanalın Hubble oranı üzerindeki etkisi:

```
|Q_ψ^0| / (H ρ_Φ) ≤ 1.50e-8        (referans koşu, maksimum)
|Q_ψ^0| / (3H ρ_ψ) ≤ 4.15e+2       (ψ sektörünün kendi enerjisine göre büyük — kayıt tutma terimi)
```

İlk satır kritiktir: kanalın fuel enerjisi bütçesine etkisi `~1e-8` düzeyindedir, yani `H` ve
dolayısıyla `3H_c/(2μ) = 4.2858` **kanaldan bağımsızdır**. QFA'nın
`THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION` kararı Q57 tarafından **zayıflatılmaz**.

İkinci satır bir uyarıdır: ψ sektörünün kendi enerjisi kütle quench'i sırasında sıfıra yakın
geçtiği için `Q` o ölçeğe göre büyüktür. Bu, aktarımın "büyük" olduğu anlamına gelmez; sektör
enerjisinin referansının kaydığı anlamına gelir (bkz. `ENERGY_TRANSFER_DERIVATION.md` §5).

## 3. Gerekli ψ genliği, kinetik enerji ve aktarılan enerji

| gereksinim | değer | formül / kaynak |
|---|---|---|
| quartik baskınlık eşiği | `|ψ| > √2 ψ_0 = 6.31e12 GeV` | `λ_ψψ⁴ ≫ μ²ψ²` (main.tex:672) |
| eşikteki uyarma enerjisi | `U(√2ψ_0) = μ⁴/(4λ_ψ) = 9.90e48 GeV⁴` | `U = λ_ψ(ψ²-ψ_0²)²/4` |
| gereken süre (kanal tepe hızında) | `8.61e-16 GeV⁻¹ = 0.0035 H⁻¹` | `U/|Q|_peak` |
| Φ rezervi (eşikte) | `ρ_Φ = 2.890e62 GeV⁴` | `V_c + K_end`, `ρ_end/V_0 = 0.02889739` |
| gereken / rezerv | `3.4e-14` | — |

**Enerji rezervi fazlasıyla yeterlidir** (14 mertebe). Ancak bu, kanalın var olduğu veya doğru
yönde çalıştığı anlamına **gelmez** — ana ilke gereği bu iki ifade ayrı tutulmuştur.

## 4. Aktarım doğal başlangıç koşulunu nasıl değiştirir?

**Değiştirmez.** Doğal eşik-sonrası IC `(ψ, ψ̇) = (0, 0)`'dır ve ψ=0 tam bir klasik çözümdür
(main.tex:720). Bu durumda `Q_ψ^0 ≡ 0` ve Φ'nin çapraz terimi de sıfırdır. QFA'nın
`e = 1, x_max = √2, R₄ = 1/2` sonucu **kanal açısından da** korunur.

Kanalı devreye sokmanın tek yolu ψ'de sıfırdan farklı bir **seed**'dir; bu seed'in kanonik
kaynağı (kuantum mod üretimi) bu pakette hesaplanmamıştır (`INSUFFICIENT_CANONICAL_INPUTS`).

## 5. Q57'nin QFA'ya eklediği yeni bilgi

QFA "enerji aktarım kanalı modellenmedi" diyerek konuyu açık bırakmıştı. Q57 bu boşluğu
**kapattı** ve sonuç QFA'nın negatif kararını **güçlendirdi**:

1. Kanal **vardır** ve kanonik olarak kapalı formda yazılmıştır (`U_Φψ`, `Q_Φ^0`, `Q_ψ^0`).
2. Kanal **korunumludur** (dissipatif değil); "Φ enerjisi ψ'ye akar" ifadesi kanonik olarak
   desteklenmez.
3. Kanalın kanonik yokuştaki işareti **ψ'den Φ'ye**'dir.
4. Kanal ψ=0'da **tam etkisizdir**.
5. Kanal, kuartik etkinleşme için gereken uyarma enerjisinin yalnızca `~1e-3`'ünü sağlayabilir
   (kritik seed mertebesinde) ve işareti gerektiği yönde değildir.

## 6. Yeni bir uyarı: iki-alan kesitinin geç zaman patolojisi

Bağlı (coupled) integrasyonda, fuel enerjisi tükendikçe ψ sektörünün Hilbert enerjisi
`V_min = -m_ψ⁴/(4λ_ψ) = -2.5e51 GeV⁴` düzeyinde negatif kalır ve toplam `ρ` negatife geçebilir
(`H² ≤ 0`). Bu, iki-alan kesitinin SM/reheating ve vakum enerjisi yeniden normalizasyonu
olmadan **geç zamanlarda geçerli olmadığını** gösterir. Bu nedenle Q57'de `H/ω < 1` koşulu
geç kuyrukta **tek başına etkinleşme kanıtı sayılmamıştır**.
