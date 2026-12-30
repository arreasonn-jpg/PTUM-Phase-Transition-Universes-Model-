# Q58 — Kanonik Girdi Envanteri

**Kanıt:** `evidence/Q58_INPUT_INVENTORY.json` (16 satır, 6 kategori)
**Karar:** `INSUFFICIENT_CANONICAL_INPUTS`

> İlke: Eksik fiziksel girdiler **varsayımla doldurulmaz**. Kanonik kaynakta bulunmayan
> parametreler `NOT_SPECIFIED_IN_CANONICAL_SOURCE` veya `NOT_SPECIFIED` olarak etiketlenir ve
> hesaplama **durdurulur** (sonuç `null`).

---

## 1. Kategori dağılımı

| Kategori | Sayı | Anlamı |
|---|---|---|
| `CANONICAL_DEFINED` | 1 | Kanonik kaynakta açıkça tanımlı (vakum formu) |
| `CANONICAL_NUMERICALLY_SPECIFIED` | 6 | Kanonik kaynakta sayısal değeri verilmiş |
| `DERIVABLE_FROM_CANONICAL_SOURCE` | 3 | Kanonik kaynaktan türetilebilir |
| `CONDITIONALLY_ASSUMED` | 3 | Kanonik kaynakta kriter var, **sayı yok** → bu paketin seçimi |
| `NOT_SPECIFIED` | 2 | Kanonik kaynakta **yok** |
| `NOT_COMPUTABLE` | 2 | Girdi var ama hesap bu pakette kapanmıyor |
| **Toplam** | **16** | — |

## 2. Satır satır envanter

| Nicelik | Değer | Kategori | Kaynak / gerekçe |
|---|---|---|---|
| `α` | `1.7339929956594507e−05` | DERIVABLE | `main.tex:1478-1483`: `α=(E_th/Φ_c)²` |
| `E_th` | `1e16 GeV` | CANONICAL_NUMERICALLY_SPECIFIED | `main.tex:1481` (benchmark aralığı `1e15–1e16`) |
| `m_ψ` | `1e13 GeV` | CANONICAL_NUMERICALLY_SPECIFIED | `main.tex:840` (benchmark `|m_eff|~1e13`) |
| `λ_ψ` | `0.1` | CANONICAL_NUMERICALLY_SPECIFIED | `main.tex:841` |
| `λ_Φ` | `0.02` | CANONICAL_NUMERICALLY_SPECIFIED | `main.tex:162` |
| `V_0` | `1e64 GeV⁴` | CANONICAL_NUMERICALLY_SPECIFIED | `main.tex:950` |
| `Φ_c` | `2.401465382399408e18 GeV` | DERIVABLE | `main.tex:1478`: `0.986228 M_Pl` (`ε_H=1` noktası) |
| `Φ` arka planı | bağımsız çözüldü | CANONICAL_NUMERICALLY_SPECIFIED | `main.tex:1622`: `Φ_i/M_Pl=10.715` (60 e-kat) |
| Hubble geçmişi | arka plandan türetildi | DERIVABLE | `3M_Pl²H²=ρ_Φ`; `H_c = 4.03e12 GeV` |
| **başlangıç zamanı `t_i`** | kriter: `ω = r_start H`, `r_start = 100` | **CONDITIONALLY_ASSUMED** | `main.tex:744-747`: kriter verir, **sayı vermez** |
| **`k` aralığı** | `κ = (k/a_c)/μ ∈ [1e−3, 1e3]` | **CONDITIONALLY_ASSUMED** | `main.tex:777-787`: boyutsuz değişken; aralık seçimi bu paketin |
| **`μ` (probe)** | `1.4106735979665894e12 GeV` | **CONDITIONALLY_ASSUMED** | QFA/Q57/Q57.1 ile aynı probe (`Φ=0.99Φ_c`) |
| vakum seçimi | birinci mertebe WKB | CANONICAL_DEFINED | `main.tex:744-760` |
| **ψ→SM aktarım hızı `Γ_ψ`** | **`null`** | **NOT_SPECIFIED** | kanonik metinde `Λ`, `g_ψH`, `C_f` yok |
| **ψ sektörü renormalizasyon şeması** | **`null`** | **NOT_SPECIFIED** | `main.tex:330-346` yalnız Φ tarafını kapsar |
| geri tepme | **`null`** | **NOT_COMPUTABLE** | S9: 5 koşulun 0'ı |
| parçacık sayısı `n_k` (tachyonic bant) | **`null`** | **NOT_COMPUTABLE** | S8: `Ω_f²<0` → kanonik kabul kriteri sağlanmıyor |

## 3. Eksik parametrelerin adlandırılması

Kanonik kaynakta **bulunmayan** ve bu nedenle **doldurulmayan** girdiler:

```
Λ (ψ–SM kesme ölçeği)                 : NOT_SPECIFIED_IN_CANONICAL_SOURCE
g_ψH (ψ–Higgs bağlaşımı)              : NOT_SPECIFIED_IN_CANONICAL_SOURCE
C_f  (fermiyon çiftlenim katsayısı)   : NOT_SPECIFIED_IN_CANONICAL_SOURCE
psi sektörü renormalizasyon seması    : NOT_SPECIFIED_IN_CANONICAL_SOURCE
psi sektörü renormalizasyon olcegi    : NOT_SPECIFIED_IN_CANONICAL_SOURCE
Gamma_psi (psi -> SM aktarim hizi)    : NOT_SPECIFIED  (hesaplanamaz)
```

Bu paket bu parametreler için **hiçbir yeni katsayı önermez**; her biri `null` olarak raporlanır ve
eksik olduğu **yazılır**.

## 4. Hangi girdiler lineer klasik analiz için yeterli?

| Hedef | Yeterli mi? | Gerekçe |
|---|---|---|
| Lineer klasik kararlılık (`δψ` denklemi, büyüme oranı) | **EVET** | Kanonik potansiyel + kanonik arka plan + `m_ψ, α, E_th` yeterli |
| Kuantum üretim (`n_k`) | **HAYIR** | Sonlu zamanlı vakum seçimi ve ψ renormalizasyonu eksik |
| Renormalize enerji yoğunluğu | **HAYIR** | Çıkarma şeması yok (Q55: kapanış tamamlanmadı) |
| Geri tepme | **HAYIR** | 5 koşulun 0'ı |
| ψ→SM aktarım hızı | **HAYIR** | `Λ`, `g_ψH`, `C_f` yok |

Bu tablo, `INSUFFICIENT_CANONICAL_INPUTS` kararının **doğrudan** gerekçesidir: lineer klasik
kararlılık için girdiler **yeterlidir**, kuantum üretim ve sonrası için **değildir**.

## 5. Koşullu varsayımların etkisi

Üç `CONDITIONALLY_ASSUMED` girdi (`t_i`, `k` aralığı, `μ`) sonuçlara şu şekilde etki eder:

- `t_i` (`r_start` = 30 / 100 / 300): büyüme hızı yayılımı **≤ %5** → klasik kararlılık sonucu
  **bu seçime duyarlı değil**;
- `k` aralığı: fiziksel bant sınırı kanonik kaynakta verilmediği için **taranmıştır** (21 κ); sonuç
  "bant içi/bant dışı" ayrımı olarak raporlanır, tek bir `k` seçimine bağlanmaz;
- `μ`: yalnızca **boyutsuzlaştırma** ölçeğidir; tüm oranlar `μ`'den bağımsızdır (boyut kontrolü
  `Q58_INVARIANTS`).

## 6. Politika

```
Girdi kanonik kaynakta yoksa  →  doldurulmaz, NOT_SPECIFIED yazılır, sonuç null kalır
Girdi koşullu varsayımsa      →  CONDITIONALLY_ASSUMED etiketi + duyarlılık analizi zorunlu
Girdi hesaplanamıyorsa        →  NOT_COMPUTABLE + nedeni + eksik önkoşullar yazılır
null ile 0 asla karıştırılmaz →  testler bu karışmayı bloklar
```
