# Q58 — Sınırlamalar ve Yanlış Okuma Tuzakları

**Kanıt:** `evidence/Q58_LIMITATIONS` yerine `Q58_DECISION`, `Q58_MATURITY`, `Q58_INVARIANTS`,
`Q58_DIAGNOSTICS`, `Q58_INPUT_INVENTORY` (sınırlamalar bu dosyalara dağıtılmıştır)

> Bu bölüm, Q58'in **kanıtlamadığı** şeyleri açıkça listeler. Bir sonucun doğru okunması, neyi
> kanıtlamadığının bilinmesine bağlıdır.

---

## 1. Kapsam sınırları (kapsam dışı bırakılanlar)

| Kapsam dışı | Durum | Not |
|---|---|---|
| Yeni Stage-5 kampanyası | **başlatılmadı** | `new_campaigns_started.stage_5 = false` |
| 3B kafes / nonlineer evrim | **başlatılmadı** | `3d_lattice = false` |
| Kuantum seed simülasyonu | **başlatılmadı** | `quantum_seed = false` |
| Q56 | **başlatılmadı** | `q56_started = false` |
| Q59 | **başlatılmadı** | `q59_started = false` |
| Q47–Q55, QFA, Q57, Q57.1 dosyaları | **değiştirilmedi** | 351 dosya / 13 manifest doğrulandı, 0 uyuşmazlık |
| `main.tex` | **değiştirilmedi** | sha `0d326d5e…` doğrulandı |

## 2. Fiziksel sınırlar

1. **Lineer rejim kısa.** Hızlı büyüme başladıktan sonra lineer analiz yalnızca `≈0.10` e-kat
   geçerlidir; mod genliği `ψ_0`'a `≈1.94` e-katta ulaşır. Sonrası **lineer analizle hesaplanamaz**.
2. **Floquet bantları ayrıştırılamadı.** Parametrik rezonans yapısal olarak vardır (modülasyon
   derinliği `0.923`, `m_ψ/m_Φ = 1.2175`, 102 salınım), ancak büyüme hızı ölçümü bant yapısını
   çözmek için yeterince uzun değildir.
3. **Vakum tek değil.** Sonlu zamanlı arka planda vakum seçimi `exp(−ω/H)` mertebesinde belirsizdir;
   kanonik kaynak fiziksel seçimi tekilleştirmez.
4. **`n_k` hiçbir modda verilmedi.** Bunun nedeni fiziksel "üretim yok" değil, **kabul koşullarının
   sağlanmamasıdır** (`Ω_f²≤0` veya pencere < 0.5 e-kat).
5. **Renormalizasyon yok.** UV davranışı `Λ^{4.00}` ölçüldü ama **çıkarılmadı**; hiçbir vakum enerjisi
   fiziksel yoğunluk olarak sunulmadı.
6. **Geri tepme yok.** 5 koşulun 0'ı; ψ **test alanı** kabulü kullanıldı ve bu kabulün geçerlilik
   aralığı kanıtlanmadı.
7. **Gözlemsel karşılık yok.** Paket hiçbir gözlem verisiyle karşılaştırma yapmaz.

## 3. Sayısal sınırlar

| Sınır | Değer / etki |
|---|---|
| Başlangıç zamanı seçimi | Büyüme hızında **≤ %5** yayılım (`r_start` 30/100/300) |
| κ taraması | 21 nokta, `1e−3 … 1e3`; fiziksel bant sınırı kanonik kaynakta yok |
| Wronskian ölçümü | Yalnızca amplifikasyon ≤ 100 bölgesinde anlamlı; büyüyen rejimde `null` |
| Kısa pencere (κ ≥ 300) | `0.0089` e-kat; `|β|²` kalıntı, geçiş ölçümü değil |
| Arka plan çözünürlüğü | `20001` nokta, `rtol=1e−11`, `atol=1e−14` |
| İntegratör | DOP853 / RK45 / LSODA karşılaştırması: `2.09e−11` fark (C7) |

## 4. Q59 için açık boşluklar

`Q58_DECISION.answers.10`:

1. ψ sektörü için **renormalizasyon şeması** ve vakum çıkarması;
2. lineer rejim bittikten sonraki **nonlineer/3B evolüsyon** (yeni kampanya **gerekir**);
3. **ψ→SM bağlaşım sabitleri** (`Λ`, `g_ψH`, `C_f`);
4. tam lineer sistemde **metrik pertürbasyonları** üzerinden `Φ–ψ` bağlaşımının nicelleştirilmesi;
5. sonlu zamanlı arka planda **vakum seçiminin** fiziksel olarak sabitlenmesi.

Bu beşi bu pakette **başlatılmadı**; yalnızca kayıt altına alındı.

## 5. Geliştirme sırasında yakalanan ve düzeltilen hatalar

Şeffaflık için kaydedilmiştir; hiçbiri nihai sonuçlara **yansımamıştır** (hepsi kontrolle yakalandı).

| Hata | Belirti | Düzeltme |
|---|---|---|
| Wronskian normalizasyonu | `−3H/2` terimi eksik → `W ≠ i` | tam birinci mertebe WKB başlangıç koşulu |
| `gdN` ile `h` uyuşmazlığı | büyük Wronskian sürüklenmesi | `cum_h()` ile integral tutarlılığı |
| `np.gradient` uç noktası | son adiyabatiklik `0.0` / `NaN` | son 0.25 e-kattaki maskeli maksimum |
| Sıfır uzunlukta pencere | κ ≥ 300'de `tau_i = tau_f` | açık 1 e-kat pencere + `adiabatic_throughout` bayrağı |
| C6 (de Sitter kontrolü) | test ifadesi anlamsız (`g6 ≈ 1` tanım gereği) | bağımsız `_ds_mode` + `X` dönüşümü, `|β|² < 1e−5` ölçütü |
| S7 kabul bayrağı | `adiabatic_throughout` S7'ye taşınmamıştı | kabul kuralı S7'de tek yerde uygulanır |

## 6. Yanlış okuma tuzakları (özet tablo)

| İfade | Doğru mu? | Doğru biçim |
|---|---|---|
| "Ω²>0 ⇒ dinamik olarak kararlı" | ✗ | Ω² işareti Hubble sürtünmesinden bağımsız okunamaz |
| "Büyüme hızı yüksek ⇒ parçacık üretildi" | ✗ | Klasik lineer büyüme ≠ kuantum üretim |
| "`n_k = null` ⇒ üretim yok" | ✗ | `null` = hesaplanamaz; `0` ile karıştırılamaz |
| "Testler geçti ⇒ mekanizma doğru" | ✗ | Testler yalnızca motorun doğruluğunu kanıtlar |
| "Benchmark değerleri kanonik sonuç" | ✗ | `E_th=1e16`, `m_ψ=1e13` benchmark aralığından seçilmiştir |
| "Geri tepme ihmal edilebilir" | ✗ | Hesaplanmadı (0/5 koşul) |
| "Vakum fiziksel olarak zorunlu" | ✗ | Kaynak formu verir, fiziksel seçimi tekilleştirmez |
| "Q48–Q55 renormalizasyonu tamam" | ✗ | Q55: `RENORMALIZATION_CLOSURE_INCOMPLETE` |
| "Q58 QFA sonucunu değiştirdi" | ✗ | `QFA_RESULT_UNCHANGED` |
| "Q57.1'in `η` değeri kuantum üretimi kanıtlar" | ✗ | Elle konulan homojen klasik seed üzerinde yapılmış bir hesaptır |

## 7. Olgunluk (yüzde yok)

`Q58_MATURITY` eksen bazlı etiket kullanır; hiçbir yerde "fiziksel tamamlanma yüzdesi" verilmez
(`physical_completion_claim_pct = null`).

| Eksen | Durum | Boşluk |
|---|---|---|
| Yazılım ve kanıt kökeni | **STRONG** | Motor bağımsız; 13 manifest doğrulandı; 8 analitik kontrol |
| Sayısal doğrulama | **MODERATE** | Kontroller geçer ama lineer pencere `~0.10` e-kat |
| Teorik/matematiksel kapanış | **MODERATE** | Mod denklemi iki yoldan doğrulandı; kuantum renormalizasyonu **yok** |
| Fiziksel doğrulama | **NONE** | Gözlemsel karşılık yok; nonlineer evrim yok |

## 8. Değişmeyen dış durumlar

```
Gate 5 : NOT MET        Gate 6 : NOT MET        Gate 9 : NOT MET
Gate 8 : PARTIAL        Stage-5 : CLOSED        P01 : NOT STARTED
PR #36 : OPEN (dokunulmadı)    PR #37 : DRAFT (birleştirilmedi)
QFA : QFA_RESULT_UNCHANGED     Q57.1 : dosyalar değiştirilmedi
```
