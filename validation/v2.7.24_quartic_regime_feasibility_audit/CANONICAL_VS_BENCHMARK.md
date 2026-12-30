# Kanonik, Benchmark ve Varsayımsal Verilerin Ayrımı

> Kural: **her sayısal nokta** bir etiket taşır. Etiketsiz sayı yoktur; kanonik olmayan bir
> sonuç PTUM sonucu olarak sunulmaz.

## 1. Etiket sözlüğü

| etiket | anlam | örnek |
|---|---|---|
| `CANONICAL_SOURCE_ONLY` | yalnızca main.tex'ten okunan tanım | `ψ̈+3Hψ̇−μ²ψ+λ_ψψ³=0` |
| `CANONICAL_BENCHMARK_HIGH_SCALE` | makalede sayısal olarak bildirilen yüksek ölçek noktası | `V₀=1e64`, `3H_c/(2μ)=4.29` |
| `LOW_SCALE_CONTROL` | kontrol amaçlı, kozmolojik olarak geçersiz ölçek | `V₀=1e56` |
| `HYPOTHETICAL_SCAN_POINT` | tarama için seçilmiş, kaynakta olmayan nokta | `V₀=1e58,1e59,1e60,1e62,1e63` |
| `PROPOSED_DIAGNOSTIC` | QFA'nın eklediği ölçüt (fizik iddiası değil) | quartik süre, duyarlılık |

## 2. Kanonik olan ne?

| nicelik | değer | kaynak |
|---|---|---|
| hareket denklemi | `ψ̈+3Hψ̇−μ²ψ+λ_ψψ³=0` | main.tex:639 |
| potansiyel | `V_act`, `U`, `ψ₀`, `m_osc²` | main.tex:616–659 |
| quartik kriter | `λ_ψψ⁴ ≫ μ²ψ² ⟺ |ψ| ≫ ψ₀`, `ω ≫ H` | main.tex:672–678 |
| benchmark oranları | `3.50`, `4.29`, `~25` | main.tex:378 |
| `m_ψ` | `10^13 GeV` | main.tex:1242 |
| `λ_ψ` | `~0.1` | main.tex:841 |
| `ψ₀` | `~10^13 GeV` (mertebe) | main.tex:841 |
| `Φ_c` | `E_th/√α`, uç nokta `0.986228 M_Pl` | main.tex:371 + inflation arka planı |

## 3. Kanonik **olmayan** ama zorunlu olan girdiler

| girdi | durum | neden gerekli | nasıl kullanıldı |
|---|---|---|---|
| `E_th` sayısal değeri | main.tex'te **yok** (sembolik) | `α`, `μ` için | repo kanonu `1e16 GeV` |
| `α` | türetilmiş (`(E_th/Φ_c)²`) | `m_eff²(Φ)` | türetildi |
| `Φ_c` | inflation arka planından | eşik | `0.986228 M_Pl` |
| `V₀ = 1e64` | benchmark (makalede geçer) | `H_c` | benchmark etiketli |
| `V₀ = 1e56, 1e58, 1e59, 1e60, 1e62, 1e63` | **varsayımsal** | pencere taraması | `HYPOTHETICAL_SCAN_POINT` |
| başlangıç koşulları `(x₀, v₀)` | **varsayımsal** (kanonik tarama ızgarası) | yörünge seçimi | her satırda kayıtlı |

**`INSUFFICIENT_CANONICAL_INPUTS` neden ikincil olarak kullanıldı:** `λ_ψ`, `m_ψ`, `E_th`
yalnızca mertebe/sembolik olduğundan "tüm kanonik parametre uzayında pencere yok" iddiası
**kurulamaz**; yalnızca *bu noktada ve bu aralıkta* yoktur.

## 4. Karışmaması gerekenler (açık tablo)

| sonuç | kanonik mi? | PTUM sonucu mu? | nerede raporlandı |
|---|---|---|---|
| yüksek ölçekte 0 quartik satır | ✅ (benchmark noktası) | ⚠️ koşullu benchmark | `HIGH_SCALE_THRESHOLD_ANALYSIS.md` |
| düşük ölçekte 13 quartik satır | ❌ | ❌ | `LOW_SCALE_CONTROL_REPRODUCTION.md` |
| `V₀ ≲ 1e59` penceresi | ❌ (varsayımsal noktalar) | ❌ | `PARAMETER_WINDOW_SCAN.md` |
| `R₄ = Q/(Q+2)`, `x_max = √(1+√e)` | ✅ (cebir) | ✅ (tanım) | `CANONICAL_QUARTIC_DEFINITION.md` |
| `3H_c/(2μ) = 4.286` | ✅ (yeniden hesap) | ✅ | `HIGH_SCALE_THRESHOLD_ANALYSIS.md` |

## 5. Sessiz varsayım yasağı — uygulama

* `E_th = 1e16 GeV` **repo kanonu** olarak işaretlendi (main.tex'te yok).
* `λ_ψ = 0.1`, `m_ψ = 1e13` main.tex'ten alındı.
* Hesaplanmayan hiçbir nicelik `0` yazılmadı; `null` + gerekçe kullanıldı
  (`tail_Q = null` → "salinim yok", `0` değil).
* Yeni hiçbir fiziksel parametre ihdas edilmedi; yeni olan yalnızca **tanısal** niceliklerdir
  ve `PROPOSED_DIAGNOSTIC` etiketlidir.
