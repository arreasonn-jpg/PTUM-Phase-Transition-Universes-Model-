# O4 — Boyut Analizi Tablosu

Amaç: her büyüklüğün boyutu, birimi, kaynağı ve **hangi oranı kontrol ettiği** tek tabloda. Herhangi bir
sonucun "boyutsal olarak mümkün" olup olmadığı bu tablodan okunabilir.

## §1 Boyutlu büyüklükler

| Sembol | Boyut | Birim | Tanım / kaynak | Doğrulama |
|---|---|---|---|---|
| `Φ, ψ` | kütle | GeV | kanonik skaler | `PTUMParameters.Phi_c`, `psi_0` |
| `Φ̇, ψ̇` | kütle² | GeV² | kozmik zamana türev | `state_at_field_value` çıktısı |
| `V₀, V_eff, ρ, p` | kütle⁴ | GeV⁴ | enerji yoğunluğu | `veff_phi`, `rho_psi`, `pressure_psi` |
| `m_ψ, m_Φ, m_eff, μ` | kütle | GeV | kütleler; `μ² ≡ |m_eff²(0.99Φ_c)|` | `mu_sq`/`mu` özellikleri |
| `λ_φ, λ_ψ` | 0 | — | `λ_φ` `1/M_Pl²` ile girer | `veff_phi` |
| `E_th` | kütle | GeV | eşik ölçeği | sabit |
| `α` | 0 | — | `α = (E_th/Φ_c)²` | `alpha` özelliği |
| `M_Pl` | kütle | GeV | indirgenmiş Planck | `M_PL = 2.435e18` |
| `H` | kütle | GeV | `H² = ρ/3M_Pl²` | `hubble_rate` |
| `t, T, 1/ω` | kütle⁻¹ | GeV⁻¹ (rapor: `μ⁻¹`) | `τ ≡ μt` | `dimensionless_state_scales` |
| `λ` (büyütme üssü) | kütle | GeV | (D6) kökü | `O4_INDEPENDENT_DERIVATION.json` |
| `W_pump` | kütle⁴ | GeV⁴ | ∫ kuplaj işi | **sıfır-tohumda özdeşlikle 0** |
| `Q`, `R_vir`, `w_exc` | 0 | — | oranlar | `compute_quartic_*` |
| `G` | 0 | e-kat | `∫λ dt` | (D7) |
| `𝒜` | 0 | — | `|ω̇|/ω²` | §3 |
| `ρ_A` | 0 | — | `A_Φ/Φ_c` | (D15) |
| `ψ/ψ_min` | 0 | — | `Q`'yu kontrol eden tek grup | (D9) |

## §2 Boyutsuz gruplar — hangisi neyi kontrol eder

| Grup | Tanım | Izgarada aralık | Neyi kontrol eder | Dayanak |
|---|---|---|---|---|
| `m_ψ/H_c` | tachyon hızı / sönüm | `0.0304 … 9.61×10⁶` | **pompanın varlığı** (λ/H = ½(−3+√(9+4(m/H)²))) | (D6) |
| `G` | `λ_max·T` | `1.44 … 141.8` | tohumun büyüyüp büyüyemeyeceği | (D7) |
| `ψ_seed/ψ_min(t₀)` | başlangıç yer değiştirmesi | `0 … 5` (tohum ızgarası) | **`Q`'yu belirleyen tek grup** | (D9), §6 |
| `ρ_A = A_Φ/Φ_c` | Φ salınım genliği | `0.9952` (sabit) | Mathieu `a`'nın işareti | (D15) |
| `m_Φ/m_ψ` | pompa frekansı / mod frekansı | `8.6×10⁻⁶ … 0.822` | rezonans var mı | (D14) |
| `H_c/m_Φ` | sönüm / Φ frekansı | `0.4007` (sabit) | Φ salınımı sönümlü mü | `damping_ratio` ailesi |
| `m_ψ/m_Φ` | — | `1.22 … 1.16×10⁵` | `a,q` büyüklüğü | (D14) |
| `|V_min|/ρ_Φ` | kuyu / arka plan | `1.3×10⁻¹⁹ … 1.3×10⁸` | transfer enerjik olarak anlamlı mı | (D21) |
| `H/(2πψ_min)` | kuantum taban / kuyu | `1.17×10⁻⁸ … 37.1` | klasik kesiklik geçerli mi | `O4_PUMP_BOUND_GRID.json` |
| `𝒜 = |ω̇|/ω²` | adyabatiklik | `m_Φ/m_ψ` mertebesinde | kuantum üretimi bastırılmış mı | §3 |
| `Q` | `⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)` | ölçülen `1.0000 … 10.65` | **üç kriterin hepsi** | (D9)–(D12) |

## §3 `𝒜` (adyabatiklik) — türetim ve değer

```
ω_ψ² = m_ψ²(Φ²/Φ_c² − 1),   dω_ψ²/dt = 2m_ψ²ΦΦ̇/Φ_c²
𝒜 ≡ |dω²/dt| / (2|ω|³)                                                              (D22)
```

Tipik değerlendirme (|Φ| ≪ Φ_c ⇒ |ω| ≈ m_ψ, Φ ~ A_Φ/2, Φ̇ ~ m_ΦA_Φ/2):

```
𝒜 ≈ (m_Φ/m_ψ)(A_Φ/2Φ_c)² ~ (m_Φ/m_ψ) · 0.25                                        (D23)
```

Izgarada `m_Φ/m_ψ ≤ 0.822` ⇒ `𝒜 ≲ 0.21 ≪ 1`: **adyabatik**. Yani Φ'nin modülasyonu ψ'nin kuantumunu
üretmez; ψ yalnızca *verilen* bir tohumu büyütür. Geçiş noktasında (`Φ → Φ_c`, `|ω| → 0`) `𝒜 → ∞`, ama o
bölge ölçü sıfırdır (tek nokta) ve geçiş **tek seferliktir** — tek geçişte üretim, `𝒜`'nın büyük olduğu
zaman aralığının `1/m_ψ` mertebesinde olması nedeniyle `O(1)`'dir, ama bu **tohumun kendisini** sağlamaz
(klasik kodda kuantum modu yok).

## §4 Boyutsal tutarlılık kontrolleri (otomatik)

| Kontrol | Yöntem | Sonuç |
|---|---|---|
| `(D6)` kökü boyutsuz mu | `3Hλ` ve `m²` aynı boyutta mı (GeV²) | ✅ |
| `(D9)` `λ_ψ` gerçekten sadeleşiyor mu | sembolik olarak `λ_ψ` kısaltıldı + sayısal: iki farklı `λ_ψ` için `Q` aynı | ✅ |
| `(D12)` `w` boyutsuz mu | pay/payda aynı boyut (GeV⁴) | ✅ |
| `(D7)` üs boyutsuz mu | `λ[m]·T[1/m]` | ✅ |
| `(D15)` `ρ_A` boyutsuz mu | `√(GeV⁴)/(GeV·GeV)` | ✅ |
| `(D19)` ölçekleme | `ψ_min^{−3}` ⇒ boyutsuz `Q` | ✅ |
| Tüm ızgara değerleri sonlu mu | 45 nokta × 20 nicelik | ✅ (`NaN` yok) |

## §5 Birim uyarısı (belgeler arası)

Kod `τ = μt` kullanır ve **tüm** zamanları `μ⁻¹` cinsinden raporlar (`solver_time_variable: tau=mu*t`).
O4 belgelerinde de öyle yazıldı. Bir `μ⁻¹`yi saniyeye çevirmek için `μ[GeV] → GeV⁻¹ → 6.582×10⁻²⁵ s`
gerekir; **bu belgede hiçbir fiziksel süre saniye cinsinden iddia edilmemiştir**, çünkü böyle bir iddia
`μ`'nün fiziksel yorumuna bağlıdır ve o yorum P01'in kapsamı dışındadır.
