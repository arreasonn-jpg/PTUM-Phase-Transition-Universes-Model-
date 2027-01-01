# Q59 — Başlangıç Genliği Durumu (yalnızca koşullu)

**Kanıt:** `evidence/Q59_INITIAL_AMPLITUDE.json`
**Karar:** `INITIAL_AMPLITUDE_NOT_SPECIFIED` + koşullu `NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED`

---

## 1. Kanonik kaynakta ne var, ne yok

| Aranan | Sonuç |
|---|---|
| `ψ` pertürbasyonunun fiziksel başlangıç genliği | **YOK** (`text_hits_amplitude_psi = []`, 0 eşleşme) |
| Kuantum vakum genliği | **Hesaplanamaz** (Q58'de `n_k` 0/21; Q59'da bağımsız kriterle 0/21) |
| Q57'de kullanılan `ψ_init = ψ_0 = 4.461e12 GeV` | **Elle konulan homojen klasik seed** — kanonik başlangıç genliği **değildir** ve Q59'ta başlangıç genliği olarak **kullanılmadı** |

Bu nedenle Q59 hiçbir genliği "fiziksel" olarak **seçmez**, sıfır kabul etmez ve hiçbir sonucu
kesin olarak sunmaz. Aşağıdaki tüm sayılar **koşulludur**.

## 2. Koşullu formül ve geçerlilik koşulu

```
ψ_rms(t₀)_crit = ψ_nl / G_rms ,     G_rms = sqrt( <G_k(t)²> )_{bant modları}
```

**Geçerlilik koşulu:** ortak bir `ψ_rms` tanımı **varsa** geçerlidir. Q59'un kullandığı tanım:

> `ψ_rms(t)² = ψ_rms(t₀)² · ⟨G_k(t)²⟩`, ortalama **bant modları** üzerinde `ln κ` içinde **eşit
> ağırlıkla** alınır.

| Nicelik | Değer |
|---|---|
| Bant modu sayısı | `19` |
| `G_rms` (birikimli üs) | `1039.79` |
| `log10 G_rms` | `451.57` |
| Ağırlıklandırma | **bir seçimdir** (`weighting_is_a_choice = true`) |

**Uyarı:** `⟨G_k²⟩` ağırlıklandırması kanonik kaynakta tanımlı değildir. Farklı bir ağırlıklandırma
(`k³` ölçü, spektral indeks varsayımı, vb.) farklı `G_rms` verir. Q59 bu seçimi **şeffaf** biçimde
raporlar ve sonuçların bu seçime bağlı olduğunu kaydeder.

## 3. Koşullu senaryolar (8 test genliği)

| `ψ_i` (GeV) | gereken `log10 G` | eşik `ΔN` | `τ` | `R_nl` (eşikte) | `ψ(t_eşik)` | `ψ_nl(t_eşik)` | `t` (s) | durum |
|---|---|---|---|---|---|---|---|---|
| `1e6` | 8.185 | 1.8389 | 8.7340 | 1.0236 | `3.199e13` | `3.162e13` | `4.075e-36` | `CONDITIONALLY_REACHES_NONLINEAR_THRESHOLD` |
| `1e8` | 6.185 | 1.7260 | 8.0577 | 1.0042 | `3.162e13` | `3.156e13` | `3.760e-36` | aynı |
| `1e10` | 4.185 | 1.5891 | 7.3772 | 1.0046 | `3.156e13` | `3.149e13` | `3.442e-36` | aynı |
| `1e11` | 3.185 | 1.5089 | 7.0348 | 1.0052 | `3.164e13` | `3.155e13` | `3.282e-36` | aynı |
| `6.415e11` | 2.377 | 1.4346 | 6.7562 | 1.0179 | `3.177e13` | `3.149e13` | `3.152e-36` | aynı |
| `1e12` | 2.185 | 1.4164 | 6.6903 | 1.0236 | `3.194e13` | `3.157e13` | `3.122e-36` | aynı |
| `4.461e12` | 1.535 | 1.3465 | 6.4628 | 1.0204 | `3.178e13` | `3.146e13` | `3.015e-36` | aynı |
| `1e13` | 1.185 | 1.3039 | 6.3373 | 1.0090 | `3.143e13` | `3.129e13` | `2.957e-36` | aynı |

**Durum sayımı:** `reaches = 8`, `does_not_reach = 0`, `not_specified = 1`.

### Okunması gereken yapı

1. **Eşik genliğe neredeyse duyarsızdır.** `ψ_i` 7 mertebe değişirken eşik `ΔN` yalnızca
   `1.30 → 1.84` arasında, yani 0.54 e-kat kayar. Sebep: büyüme üstel olduğundan genlik farkı
   `ΔN = ln(10)/γ` kadar bir gecikmeye dönüşür; `γ ~ 400` iken 7 mertebe ≈ 0.04 e-kat... pratikte
   kayma daha büyüktür çünkü erken evrede `γ` küçüktür.
2. **Test edilen her genlik eşiği aşar.** En küçük test genliği `1e6 GeV` bile `ΔN = 1.84`'te
   `R_nl ≈ 1.02`'ye ulaşır; gereken `log10 G = 8.19`'dur ve mevcut üs `G_rms ≈ 10^451`'dir.
3. **Bu "fiziksel olarak eşik aşılır" demek değildir.** Hangi genliğin gerçekleştiği kanonik
   kaynakta yoktur; ayrıca bu üs `τ = 80`'e (sayısal kesit) kadar birikmiştir ve lineer rejim
   eşikten çok önce geçersizleşir.
4. **Eşik zamanı `≈ 3e-36 s`** mertebesindedir (eşik geçişinden `1.3–1.8` e-kat sonra) — yani
   lineer analiz, geçişten sonra **bir e-kattan kısa** sürede kendi geçerliliğini yitirir.

## 4. Neden bu bir "kanıt" değildir

| İtiraz | Q59'un yanıtı |
|---|---|
| Başlangıç genliği seçilmiş mi? | Hayır — 8 farklı genlik **koşul** olarak test edildi, hiçbiri seçilmedi |
| `ψ_i = 0` varsayıldı mı? | **Hayır**; sıfır genlik durumu ayrıca test edildi (C11: lineerlik gereği `ψ(t₀)=0` korunur, büyüme yok) |
| Kuantum vakum genliği kullanıldı mı? | Hayır — hesaplanamıyor (`QUANTUM_PRODUCTION_NOT_COMPUTABLE`) |
| `G_rms` tanımı kanonik mi? | **Hayır** — kayıt altına alınmış bir seçim |
| Sonuç "nonlineer rejim hesaplandı" mı? | **Hayır** — yalnızca eşiğin aşıldığı gösterildi |

## 5. Durum sözlüğü ile eşleme

| Durum | Uygulanabilir mi? | Gerekçe |
|---|---|---|
| `CONDITIONALLY_REACHES_NONLINEAR_THRESHOLD` | **EVET** (8/8 koşul) | eşik `ΔN ≈ 1.3–1.8`, `log10 G` gereksinimi karşılanıyor |
| `DOES_NOT_REACH_THRESHOLD_IN_TESTED_INTERVAL` | Hayır (0/8) | test edilen hiçbir genlikte bu olmadı |
| `INITIAL_AMPLITUDE_NOT_SPECIFIED` | **EVET** (ana durum) | kanonik başlangıç genliği yok |
| `NOT_COMPUTABLE` | Hayır | koşullu olarak hesaplanabiliyor |

**Nihai okuma:** Fiziksel soru ("gerçek evrende `ψ` ne kadar büyüktü?") **cevaplanamaz**;
cevaplanabilen soru ("eğer `ψ_rms(t₀) ≳ 10⁶ GeV` ise eşik aşılır mı?") **evet**'tir ve bu, kanonik
girdilerle **koşullu** olarak gösterilmiştir.
