# Varsayımlar, Geçerlilik ve Değişmezler — O4.4.1

## 1. Model varsayımları (hepsi sonuçları koşullar)

| # | Varsayım | Nerede kullanılıyor | İhlal edilirse |
|---|---|---|---|
| M1 | Homojen, izotrop, düz FRW (`k=0`) | Friedmann ve `Ḣ` türetmesi | uzaysal eğrilik `H²`'ye eklenir, `Ω²` değişir |
| M2 | Kanonik kinetik terimler | `ρ+p = Φ̇²+ψ̇²` | non-kanonik `p(X)` ⇒ `Ḣ` farklı |
| M3 | **B dalı**: tek alanlı arka plan, ψ test alanı | tüm 21 satır | A dalında `Ω²` artar (tachyon zayıflar), `H(t)` değişir |
| M4 | ψ geri tepkisi yok (`β_ρ ≪ 1`) | satır hükümleri | `β_ρ ≥ 1` olduğunda satır geçersiz sayılır (5 satır + 1 duyarlı) |
| M5 | Doğrusal ψ denklemi (`λ_ψψ⁴` atılır) | tüm büyüme üsleri | `\|ψ\| ≥ ψ_min`'da geçersiz (§6) |
| M6 | Metrik imzası (+,+,+,+), `H > 0` | log-norm işaretleri | — |
| M7 | Bozunum/pertürbasyon kanalı yok | enerji muhasebesi | gerçek sistemde ek kayıp kanalı olur |
| M8 | **Kod konvansiyonu** `V = V0(1−e^{−λ(Φ/M)²})` | `V_c`, `H_pot`, `floor`, `req` | metin konvansiyonu √2 farkı (O4.3/E2, UNRESOLVED) |
| M9 | Pencere `T = 20/μ_scale`, `μ_scale = √(m_ψ²(1−0.99²))` | 21 satır | farklı pencere ⇒ farklı `G`; oranlar pencereye duyarlı |
| M10 | Tohum `ψ₀ = √(\|μ_sq\|/λ)`, `ψ̇₀ = μ_scale ψ₀` | satır ve enerji koşuları | `G_nl` ve `req` değişir |
| M11 | `ρ = 0.99` normalizasyonu | `ψ₀`, `G_nl`, `β` | `ρ → 1` iken `G_nl → 0` |

## 2. Geçerlilik koşulları — sayısal olarak denetlenen değişmezler

| Değişmez | Beklenen | Bu koşuda |
|---|---|---|
| `ε_H = (3/2)Φ̇²/ρ ≤ 3` (B dalı) | her örnekte | **sağlandı** (maksimum tam 3.000) |
| `Ḣ ≤ 0` ⇒ `H` monoton azalan | her geometride | **sağlandı** (7/7) |
| `G_state_norm_W ≤ G_upper` | her satırda | **21/21** |
| `G_seeded ≥ G_lower` | her satırda | **21/21** |
| İki sayısal rota uyumu (`DOP853` vs `expm`) | her satırda | **21/21** |
| `G_lower ≤ G_seeded ≤ G_upper` | sıralama | **21/21** |
| Tohum ölçek bağımsızlığı (enerji oranı) | `≤ 1e-9` | **5.5e-11** |
| Sabit katsayıda log-norm keskinliği | `≤ 1e-9` | **3.2e-11** |
| Rastgele katsayılarda sınır ihlali | 0 | **0/40** |

## 3. Yasaklar (O4.4.1 §1) — uyum durumu

| Yasak | Durum |
|---|---|
| O4–O4.4 paketlerini değiştirmek | **uyuldu** (`git status` dışında dosya yok) |
| Eski kanıt/JSON/manifest/ham veriyi ezmek | **uyuldu** (O4.4 JSON'ları yalnızca `raw/` altına kopyalandı) |
| Önceki paketlerden kod/JSON **içe aktarmak** | **uyuldu** — AST denetimi `PASS`; `raw/` kopyaları yalnızca "eski değer neydi" sorusu için okunur |
| Yeni fiziksel sonuç / kapı başarısı ilan etmek | **uyuldu** — hiçbir kapı değişmedi |
| Yeni tarama/optimizasyon/simülasyon kampanyası | **uyuldu** — yalnızca 21 ön-kayıtlı satır yeniden çözüldü |
| O4.3'ün `V_c`/`H` farkını retro-düzeltmek | **uyuldu** — fark belgelendi, düzeltilmedi |
| `W`'yi fiziksel enerji saymak | **uyuldu** — `W` yalnızca bir norm |
| Mühendislik ve bilimsel olgunluğu tek yüzdeye indirmek | **uyuldu** — ayrı raporlandı |

## 4. Bu paketin **kanıtlamadığı** şeyler

1. ψ_min sonrası doğrusal olmayan evrim (waterfall tamamlanması, `q`, `w_exc`, virial) — **yok**.
2. A dalının tam iki-alan entegrasyonu — **yok** (yalnızca analitik duyarlılık oranları).
3. `−0.394`'ün fiziksel yorumu — **yok** (yeniden üretilemedi).
4. Fiziksel doğrulama: gözlem, deney veya literatür karşılaştırması — **yok**.
5. Gate 5/6/8/9 hakkında herhangi bir ilerleme — **yok**.

## 5. Tekrar üretim

```bash
python validation/v2.7.7_o441_background_consistency/code/ptum_o441_background.py
```

~60 s, `exit 0`. Girdiler: `ptum_task1_simulation.py` (sha256 `c957bbe5…`), P01 v1.0
(sha256 `e384e6f1…`), O4.4'ün 6 JSON'u (salt-okunur kopya). Rastgelelik yalnızca Grönwall makinesinin
sınamasında ve **sabit tohumla** (`default_rng(20261225)`); hiçbir fiziksel nicelik rastgele değildir.
Manifest her koşuda yeniden yazılır (`SHA256_MANIFEST_O441.json`).
