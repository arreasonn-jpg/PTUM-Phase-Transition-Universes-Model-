# DENETİM E — Bağımsızlık ve kanıt sınıflandırması

**Paket:** O4.3 — Bağımsız Matematiksel Çürütme Denetimi
**Kod:** `code/ptum_o43_independent.py` → `claim_ledger()`, `counterexample_registry()`
**JSON:** `O43_CLAIMS.json`, `O43_COUNTEREXAMPLES.json`, `O43_VERDICTS.json`

Bu belge hangi sonucun **ne tür** bir kanıta dayandığını kayda geçirir. Buradaki amaç ikna değil,
kayıt disiplinidir: her iddia yedi alanla ve altı etiketten **biriyle** yazılır.

---

## E.1 Etiket sözlüğü (kapalı küme)

| etiket | anlamı | bu paketteki kullanımı |
|---|---|---|
| `MATHEMATICALLY_PROVEN` | sembolik olarak, varsayımları açıkça yazılarak türetilmiş; karşı örnek uzayı boş | D1–D4, D6, B1–B4, A1, C1, C2 |
| `ANALYTICALLY_DERIVED` | kapalı formda türetilmiş ama ispat tamamlanmamış (eşitsizlikler, limitler) | D7 |
| `NUMERICALLY_REPRODUCED` | bağımsız kodla sayısal olarak aynı sayılar elde edilmiş; teorem değil | A5, C4, C5 |
| `CONDITIONALLY_SUPPORTED` | yalnızca açıkça yazılmış varsayımlar altında geçerli; varsayım düşerse çöker | A2, C3, C7, D5, D8 |
| `UNRESOLVED` | ne kanıtlandı ne çürütüldü; kayıttaki bir tutarsızlık | E1, E2 |
| `RETRACTED` | bu denetimde **çürütüldü**; düzeltme bu raporda, eski rapora dokunulmaz | A3, A4, A6, B5, C6 |

Bir iddia **yalnızca bir** etiket alır. "Hem doğru hem koşullu" gibi bir ara kategori yoktur: koşullu olan
şey iddianın kendisidir ve koşulları yazılmak zorundadır.

## E.2 Yedi alan (her iddia için zorunlu)

1. **equation used** — hangi denklem/ifade kullanıldı;
2. **assumptions** — hangi varsayımlar altında;
3. **validity region** — hangi parametre bölgesinde;
4. **independent derivation route** — bağımsız türetme yolu (O4.2 kodu/JSON'u buraya yazılamaz);
5. **numerical verification method** — hangi sayısal yöntem, hangi tolerans;
6. **counterexample / failure condition** — iddiayı öldürecek gözlem;
7. **limit of the evidence** — kanıtın **neyi kapsamadığı**.

## E.3 Sonuç tablosu (28 iddia)

| ID | iddia (kısa) | etiket |
|---|---|---|
| A1 | `μ₂ = −1/(4A(1+A²))` | MATHEMATICALLY_PROVEN |
| A2 | η ≪ 1'de modülasyon büyümeyi bastırır | CONDITIONALLY_SUPPORTED |
| A3 | "modülasyon asla pompalayamaz" | **RETRACTED** |
| A4 | "ızgara `q/A ≤ 0.5`'i ihlal ettiği için kontrolsüz" | **RETRACTED** |
| A5 | ızgarada satır satır μ < A | NUMERICALLY_REPRODUCED |
| A6 | "a < 0 her zaman kararsız" | **RETRACTED** |
| B1 | `Q = ½(dm_eff²/dt)ψ²` | MATHEMATICALLY_PROVEN |
| B2 | sektör sürekliliği + toplam korunum | MATHEMATICALLY_PROVEN |
| B3 | çıkarılmış konvansiyonda `−dV_min/dt` terimi | MATHEMATICALLY_PROVEN |
| B4 | ham/çıkarılmış konvansiyonların dinamik eşdeğerliği | MATHEMATICALLY_PROVEN |
| B5 | "kuyu derinleşirken uyarım enerjisi artar" (koşulsuz) | **RETRACTED** |
| C1 | `G` genlik üssü, `Δρ = ρ_δ(0)(e^{2G}−1)` | MATHEMATICALLY_PROVEN |
| C2 | üst sınır yeterlilik kanıtlayamaz | MATHEMATICALLY_PROVEN |
| C3 | `G_lower ≤ G ≤ G_upper` | CONDITIONALLY_SUPPORTED |
| C4 | 29 / 0 / 9 / 7 | NUMERICALLY_REPRODUCED |
| C5 | Floquet için çok periyot; 27/45 < 1 periyot | NUMERICALLY_REPRODUCED |
| C6 | "`m_eff² < 0` her zaman" | **RETRACTED** |
| C7 | "29 satır kanıtlanmış yeterli" (kampanya iddiası) | CONDITIONALLY_SUPPORTED |
| D1 | `q = Q/2` | MATHEMATICALLY_PROVEN |
| D2 | `w_exc = (Qy−1)/(3Qy−4y+1)` | MATHEMATICALLY_PROVEN |
| D3 | `R = 1 − 1/Q` | MATHEMATICALLY_PROVEN |
| D4 | T2 ≢ T3 | MATHEMATICALLY_PROVEN |
| D5 | "T3 ⇒ T2, y < 18.2" | CONDITIONALLY_SUPPORTED (sabit 41.5) |
| D6 | üç ölçüt bağımsız değil | MATHEMATICALLY_PROVEN |
| D7 | `y ≥ 1`, `Qy ≥ 1`, tekillik lokusu | ANALYTICALLY_DERIVED |
| D8 | "T2 = tek `Q > Q*` eşitsizliği" | CONDITIONALLY_SUPPORTED (kutup şeridi) |
| E1 | "Φ_c, ε_H = 1 uç noktasıdır" | UNRESOLVED |
| E2 | "ön-kayıt metni ile kod aynı V_eff'i kullanır" | UNRESOLVED |

Dağılım: `MATHEMATICALLY_PROVEN` 12, `CONDITIONALLY_SUPPORTED` 5, `NUMERICALLY_REPRODUCED` 3,
`RETRACTED` 5, `UNRESOLVED` 2, `ANALYTICALLY_DERIVED` 1 (`O43_CLAIMS.json → label_counts`).

## E.4 Bağımsızlık beyanı (tek tek)

| denetim | bağımsız mı? | gerekçe |
|---|---|---|
| A | **Evet** | Mathieu denklemi etkiden yeniden indirgendi; üç sembolik yol (Floquet, Hill, adyabatik) ve üç sayısal yol (ölçekli adım çarpımı, Riccati, temel matris ODE) bu dosyada yazıldı |
| B | **Evet** | Euler–Lagrange satırları `sympy` ile etkiden türetildi; O4.2'nin `energy_transfer` fonksiyonu çağrılmadı |
| C | **Kısmen** | `G`, `γ`, `H`, `ψ₀`, `req` yeniden kuruldu; ancak **O4.2'nin sınıflama tanımları** (ρ_A, duty, H seçimi) bilinçli olarak birebir kuruldu ki yeniden üretim test edilebilsin. Bu bir "yeniden üretim", "bağımsız türetme" değildir — C4/C5 bu yüzden `NUMERICALLY_REPRODUCED` etiketlidir |
| D | **Evet** | Cebir ve eşik çözümü yalnızca tanımlardan yapıldı; O4.2'nin sayıları yalnızca **karşılaştırma** için (Bölüm E.5) okundu |
| E | — | Bu bölümün kendisi |

**Ortak kural:** O4.2 paketi yalnızca **çürütülecek iddia listesi** olarak okunmuştur. İçinden hiçbir sayı
türetmeye taşınmamış; hiçbir fonksiyonu import edilmemiştir. Tek istisna bilinçli ve işaretlenmiştir:
`O43_RECONCILIATION.json`, yalnızca sayım karşılaştırması yapar ve hiçbir denetimin girdisi değildir.

## E.5 Karşılaştırma (türetmeye dahil değil)

| nicelik | O4.2 | O4.3 | durum |
|---|---|---|---|
| sınıflama 29/0/9/7 | 29/0/9/7 | 29/0/9/7 | aynı |
| `G_upper` aralığı | [41.5167, 141.7762] | [41.5167, 141.7762] | aynı |
| `G_lower` aralığı | [0.4384, 13.9372] | [0.4384, 13.9372] | aynı |
| `req` aralığı | [0.9908, 18.2601] | [0.9908, 18.2601] | aynı |
| ≥ 1 periyot / ≥ 10 periyot | 18 / 12 | 18 / 12 | aynı |
| `y` yuvalanma sabiti | 18.2 | **41.5** | **düzeltildi** |
| `Q*(y = 6.6357)` | 8.8324 | 8.8324 | aynı |
| geri tepme ihlali satır sayısı | 17 | **11** | **uyuşmazlık, çözülmedi** |
| `|V_min|/ρ_Φ` maksimum | 1.30e8 | 1.298e8 | aynı mertebe |
| parametrik üst sınır oranı | %6.01 | kapalı form ızgarada **%2.8 fazla tahmin** | farklı tanım, ikisi de kayıtlı |

Uyuşmazlık **gizlenmemiştir**: O4.2'nin 17 sayısı bu denetimin `ρ_Φ = 3H²M_Pl²` tanımıyla 11'e düşer.
Hangisinin doğru olduğu bu pakette **karara bağlanmamıştır** (`UNRESOLVED` bir kayıt kalemi olarak
bırakılmıştır), çünkü O4.2 paketi salt-okunurdur ve tanımı yerinde değiştirilemez.

## E.6 Karar

**Denetim E: SAĞLANDI.** 28 iddia, yedi alanla, altı etiketli kapalı küme içinde sınıflandırıldı; 5 iddia
geri çekildi, 2 iddia `UNRESOLVED` olarak kaydedildi, 5 iddia yalnızca açık varsayımlar altında geçerli.
Denetimlerin bağımsızlık düzeyi tek tek beyan edilmiş ve Denetim C'nin bağımsızlığının **kısmi** olduğu
açıkça yazılmıştır.
