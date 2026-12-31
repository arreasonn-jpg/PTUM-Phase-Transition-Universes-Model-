# TR-4 - Geri Tepme Kapanışı ve Enerji Korunumu

Kanıt: `evidence/Q60_ENERGY_EXCHANGE.json`, `Q60_CLOSURE_MATRIX.json`,
`Q60_LATE_TIME.json`.

## 1. Korunum özdeşliği (türetme)

`main.tex` böyle bir özdeşlik yazmaz; Q60 için Lagrange'dan türetildi.
`ψ'' + 3hψ' + ω²ψ = 0`, `ω² = k²/a² + m_eff²(τ)` ve
`ρ = ½ψ̇² + ½ω²ψ²`, `p = ½ψ̇² - (1/6)(k²/a²)ψ² - ½m²ψ²` ile, mod başına:

```
ρ̇ = -3h|ψ̇|² + ½(ω²)'|ψ|²
3h(ρ+p) = 3h|ψ̇|² + h(k²/a²)|ψ|²
½(ω²)' = -h k²/a² + ½ ṁ²
=>  ρ̇ + 3h(ρ+p) = ½ ṁ_eff² ⟨ψ²⟩
```

Bu bir **özdeşliktir** (yaklaşıklık değil): mod denkleminin doğrudan sonucu.
ψ test alanı olduğu için kaynak terimi `½ṁ_eff²⟨ψ²⟩` arka plandan gelir.

## 2. Sayısal doğrulama (S8)

`τ₀ = 2.0`, `Δτ = 0.01`, `Λ/μ = 64`, 301 mod, sabit comoving `κ` seti,
`dρ/dτ` Richardson ekstrapolasyonu ile (Δτ ve Δτ/2).

| Nicelik | Değer |
|---|---|
| `ρ` | 1.7972e5 μ⁴ |
| `p` (1/6 konv.) | 2.1456e4 μ⁴ |
| `p` (1/2 konv.) | -1.7765e3 μ⁴ |
| `⟨ψ²⟩` | 29.648 μ² |
| `dρ/dτ` | -8.9395e6 μ⁵ |
| `½ṁ_eff²⟨ψ²⟩` | -1.9549e4 μ⁵ |
| kalıntı (1/6) | 1.629e3 → **rel 1.8e-4** |
| kalıntı (1/2) | -1.0286e6 → rel **0.115** |

**Kontrol C11** (1/6 konvansiyonu, rel < 1e-3) ve **C13** (1/2 konvansiyonu
özdeşliği 630 kat daha kötü bozuyor). Bu, basınç konvansiyonunun keyfi
olmadığını, korunum özdeşliğinin onu **seçtiğini** gösterir.

## 3. Enerji aktarımı

Ölçülen işaret **`FIELD_TO_BACKGROUND`**: `m_eff²` bu pencerede azaldığı için
(`ṁ² < 0`) ψ alanı arka plandan enerji **almıyor**, arka plana veriyor.
Büyüklük `dU/dτ = -1.95e4 μ⁵`. Bu sayı ψ'nin çıplak (çıkarılmamış) mod
setine aittir; çıkarma şemasına bağlı bir "net" enerji aktarımı olarak
ilan **edilmez** (TR-3 §4). Q59'un `|ΔE_ψ|/ρ_bg` sayıları bu pakette
yeniden üretilmedi ve karşılaştırma olarak kullanılmadı.

## 4. Geri tepme kapanış matrisi (9 adım)

| # | Adım | Durum | Dayanak |
|---|---|---|---|
| 1 | kuantum başlangıç durumu | PARTIAL | S1: 12 girdiden 3'ü NOT_SPECIFIED; v2.4 `HOLD` |
| 2 | renormalizasyon şeması | PARTIAL | main.tex'te yok; v2.5/v2.6 `DEFINED_NOT_CERTIFIED` |
| 3 | sonlu `<T_μν>` | NOT_MET | S7: durum farkları `Λ²-Λ³` |
| 4 | enerji aktarım işareti/hızı | **MET** | S8: rel 1.8e-4 |
| 5 | geri tepme genliği sınırı | NOT_MET | sınır şemadan bağımsız değil |
| 6 | geri tepme denklemi | NOT_STARTED | kanonik metinde yok |
| 7 | geç dönem / reheating | NOT_MET | S10: 4 girdi NOT_SPECIFIED |
| 8 | gözlenebilir iz | NOT_STARTED | durum+şema belirsizliği |
| 9 | kapanış kararı | NOT_CLOSED | 1 MET / 2 PARTIAL / 3 NOT_MET / 2 NOT_STARTED |

Kapanış oranı `1/9 = 0.11`. Karar:
**`BACKREACTION_CLOSURE_NOT_ESTABLISHED`**.

## 5. Geri tepme genliği hakkında dürüst ifade

`|ρ_ren|/ρ_bg` = **2.0e-16** (Λ = 256μ, mertebe-2 şeması), burada
`ρ_bg = 3H_i²M_Pl² = 8.997e63 GeV⁴` ve `ρ_ren = -1.769e48 GeV⁴`.

Bu sayı **küçüktür ama bir sınır değildir**: payda `Λ` ile büyür (TR-3 §3),
pay da şemaya bağlıdır. Dolayısıyla "geri tepme ihmal edilebilir" ifadesi bu
pakette **kanıtlanmış bir sonuç olarak yer almaz**; yalnızca belirli bir
(şema, kesme, durum) üçlüsünde ölçülmüş bir oran olarak raporlanır.
v2.5 `BACKREACTION_VALIDITY_AUDIT` de aynı çekinceyi koyuyor: "bu, pencere
hakkında bir ifadedir, ekstrapolasyon lisansı değildir".

## 6. Geç dönem (S10)

Bant modlarında (`Ω² ≤ 0` bölgesi) adiyabatiklik geri kazanılmıyor:
`τ_c` sonrası 4 örnekte 3 farklı `κ` için ölçüm yapıldı, `Ω² ≤ 0` olan
örneklerde `|Ω̇/Ω²| < 0.1` koşulu sağlanmıyor →
`ADIABATICITY_NOT_RESTORED` (kanıt: `Q60_LATE_TIME.json`).

Reheating için gereken 5 girdinin 4'ü kanonik kaynakta **NOT_SPECIFIED**
(reheating modeli, ilk genlik, eşleşme kuralı, bozunma genişliği), 5.'si
(adiyabatiklik geri kazanımı) ölçümle **NOT_RESTORED**.
Durum: `LATE_TIME_MATCHING_NOT_SPECIFIED`.
