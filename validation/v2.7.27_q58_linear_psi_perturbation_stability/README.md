# PTUM — Q58: Lineer ψ Pertürbasyonlarının Klasik Kararlılığı ve Kuantum Mod Durumu

**Paket:** `validation/v2.7.27_q58_linear_psi_perturbation_stability/`
**Şema:** `ptum.q58/v1.0`
**Durum:** motor uçtan uca çalışır (21 mod, 8 analitik kontrol + 31 kabul kontrolü = **39/39 geçti**)
**Kısa yanıt:** ψ=0 alt-manifoldu, eşik **üstünde** (Φ>Φ_c) lineer olarak kararlı, eşik **altında**
(Φ<Φ_c) **lineer olarak kararsızdır**. Kanonik arka planda Φ zorunlu olarak eşiği geçer; bu nedenle
ψ=0 "kararlıdır" iddiası kanonik parametrelerde **doğrulanmadı**. Kuantum parçacık üretimi
**hesaplanamaz** (`QUANTUM_PRODUCTION_NOT_COMPUTABLE`): 21 modun **hiçbirinde** kanonik kabul
koşulları birlikte sağlanmıyor. Geri tepme **hesaplanamaz** (5 koşulun 0'ı).

---

## 1. Bu paket ne yapar / ne yapmaz

**Yapar**

- Kanonik modelden (`main.tex`, sha `0d326d5e…`) hareket denklemini **iki bağımsız yoldan** türetir
  (Euler–Lagrange kozmik zamanda; mod eyleminin ikinci varyasyonu konformal zamanda) ve sonuçların
  `3.17e−07` göreli farkla aynı operatör olduğunu gösterir.
- ψ=0 etrafındaki lineer mod denklemini **kanonik arka planın üzerinde** sayısal olarak çözer
  (`δψ̈+3Hδψ̇+(k²/a²+m_eff²)δψ=0`), X=a^{3/2}δψ kanonik değişkenine geçer, Wronskian
  normalizasyonunu doğrular.
- 21 κ değeri için büyüme hızı, Ω² işareti, adiyabatiklik ve (tanısal) formal |β|² üretir.
- Kuantum üretim için kanonik kabul kriterlerini uygular ve **n_k'yı yalnızca kriterler sağlandığında**
  verir; sağlanmadığı yerde `null` döner (0 → `null` dönüşümü yasaktır).
- Geri tepme için 5 koşulu tek tek sınar ve **0/5** sonucunu raporlar.
- Karar, kanıt defteri (22 iddia), girdi envanteri, olgunluk ve sınırlamaları yazar.

**Yapmaz**

- Yeni Stage-5 kampanyası, 3B kafes simülasyonu veya nonlineer evrim başlatmaz.
- Renormalize vakum enerjisi, ψ→SM aktarım hızı, metrik-ψ bağlaşımı **hesaplamaz**; bu girdilerin
  kanonik kaynakta **olmadığını** yazar.
- Q47–Q55, QFA, Q57, Q57.1 paketlerinden **hiçbir dosyayı değiştirmez**; hiçbir eski kanıtı yeniden
  yazmaz (13 manifest, 351 dosya, 0 uyuşmazlık doğrulandı).
- Gate 5/6/9 = NOT MET, Gate 8 = PARTIAL, Stage-5 CLOSED, P01 NOT STARTED durumlarını **değiştirmez**.

## 2. Çalıştırma

```bash
/tmp/q56venv/bin/python validation/v2.7.27_q58_linear_psi_perturbation_stability/code/ptum_q58_linear_modes.py
# beklenen son satirlar:
#   kontroller: 39/39 gecti
#   manifest: 19 dosya
#   bitti
```

Süre ≈ 250–280 s (arka plan çözümü + 21 mod + 8 kontrol + iki duyarlılık taraması).

```bash
/tmp/q56venv/bin/python -m pytest \
  validation/v2.7.27_q58_linear_psi_perturbation_stability/tests/ -q
```

Motor ASCII-only'dir; `PYTHONPATH` gerekmez, paket kendi içinden çalışır. Kanıt dosyaları
`evidence/` altına yazılır ve **manifest motorun son adımında** üretilir (manifest kendini içermez).

## 3. Dosya yapısı

| Yol | İçerik |
|---|---|
| `code/ptum_q58_linear_modes.py` | Motor: S0–S12 bölümleri, `build_manifest()`, `main()` |
| `evidence/Q58_*.json` | 19 kanıt dosyası (aşağıdaki tablo) |
| `SHA256SUMS` | 19 kanıt dosyası + belgeler + test dosyasının SHA256 listesi |
| `README.md` | Bu dosya |
| `Q58_FINAL_REPORT_TR.md` | Nihai rapor: sorular, yanıtlar, kararlar |
| `Q58_DERIVATION_TR.md` | Mod denkleminin iki türetmesi, kanonik değişken, Wronskian |
| `Q58_STABILITY_ANALYSIS_TR.md` | m_eff²(t) işaret yapısı, Hubble bastırması, modülasyon |
| `Q58_QUANTUM_MODE_STATUS_TR.md` | Vakum tanımı, n_k kabul kuralı, mod mod durum |
| `Q58_BACKREACTION_STATUS_TR.md` | Geri tepme: 5 koşul, 0/5 |
| `Q58_CANONICAL_INPUT_INVENTORY_TR.md` | Girdi envanteri ve eksik parametreler |
| `Q58_LIMITATIONS_TR.md` | Sınırlamalar, yanlış okuma tuzakları, Q59 boşlukları |
| `tests/test_ptum_q58_linear_psi_perturbation_stability.py` (repo kökü) | Paket testleri |

### Kanıt dosyaları

| Dosya | Ne kanıtlar |
|---|---|
| `Q58_PROVENANCE` | Repo, dal, HEAD, `main.tex` sha, 13 manifest / 351 dosya doğrulaması |
| `Q58_CANONICAL_MODEL` | Potansiyel, türevler, `c`, `m_eff²` ayrışması, boyutlar |
| `Q58_DERIVATION` | İki türetme yolu, eşdeğerlik, varyasyonel kontrol, Wronskian |
| `Q58_BACKGROUND` | Bağımsız kanonik arka plan ve kanonik kaynakla karşılaştırma |
| `Q58_STABILITY` | `m_eff²(t)` işaret geçmişi, ω² bölgeleri, parametrik modülasyon |
| `Q58_CONTROLS` | C1–C8 analitik kontroller |
| `Q58_MODES` | 21 κ için pencere, hız, Ω², adiyabatiklik, Wronskian, kabul |
| `Q58_QUANTUM_STATUS` | Vakum, Wronskian, n_k tablosu, UV davranışı |
| `Q58_BACKREACTION` | 5 koşul, lineer rejim kırılması, Q48–Q55 boşlukları |
| `Q58_Q571_CONSISTENCY` | Arka planın Q57.1 arka planıyla tutarlılığı (salt okunur) |
| `Q58_INPUT_INVENTORY` | Girdilerin 6 kategorisi, eksik parametreler |
| `Q58_CLAIM_LEDGER` | 22 iddia, 17 kanıtlanmış / 5 eksik-koşullu |
| `Q58_DECISION` | 4 durum etiketi, 10 soru-yanıt, Gate etkisi, Q59 boşlukları |
| `Q58_INVARIANTS` | Değişmezler (işaret, tek geçiş, birimler, `null` politikası) |
| `Q58_MATURITY` | Eksen bazlı olgunluk (yüzde yok, etiket var) |
| `Q58_DIAGNOSTICS` | Sayısal tanılar (adım, nfev, yuvarlama tabanı) |
| `Q58_MAIN` | 40 kabul kontrolünün özeti ve başlık sayıları |
| `Q58_MANIFEST` | Kanıt dosyalarının sha256 listesi (makine okunur) |

## 4. Başlıca sayısal sonuçlar

**Kanonik model (S1/S2).** `L = −½(∂ψ)² − ½m_ψ²(αΦ²/E_th²−1)ψ² − (λ_ψ/4)ψ⁴`,
`c = αm_ψ²/(2E_th²) = 8.669964978297253e−12`, `m_eff²(Φ) = 2cΦ² − m_ψ²`
(`main.tex:362-364` ile aynı), `∂²V/∂Φ∂ψ = 4cΦψ → 0` (ψ=0'da tam sıfır).

**Arka plan.** `τ_c = 4.700410342975702`, `N_c = 60.32734288749917`,
`H_c = 4.030600455939913e12 GeV`, `V/V0 = 0.019264929594751234`,
`K/V0 = 0.009632464793708113`, `ε_H = 0.9999999997461706`,
`3H_c/2μ = 4.285825362170748` (kanonik değerle uyumlu). Toplam pencere `ΔN ≈ 3.54` e-kat.

**m_eff²(t).** Bir kez işaret değiştirir: `+5881.41 μ²` (Φ_i) → `−50.2512 μ²` (son),
sıfır geçişi tam olarak `Φ_c`'de. `|m_eff|/H`: eşikte `0.707` → 3 e-kat sonra `264.2`.

**Büyüme.** κ ≤ 100 bandında yerel büyüme hızı `163.67 e-kat⁻¹` (κ=100); κ=1 için son e-kat hızı
`40.48 e-kat⁻¹`. Ω²_f/μ² tüm κ ≤ 100 için negatif (min `−50.25`, asimptot `−m_ψ²/μ²`), κ ≥ 300 için
pozitif. Büyüme eşik geçişinden ≈1 e-kat sonra baskınlaşır.

**Kuantum.** `n_k` **0/21 modda tanımlı** (19: Ω²_f≤0; 2: ölçülen pencere <0.5 e-kat).
UV davranışı `Λ^{4.00}`. Formal |β|² tanısal aralığı `4.31e−04 … 7.94e−02` — **parçacık sayısı değildir**.

**Kontroller 8/8.** C1 `1.83e−15`, C2 `4.07e−11`, C3 `1.71e−15`, C4 `0`, C5 `0`, C6 `3.63e−06`,
C7 `2.09e−11`, C8 `5.05e−11`.

## 5. Kararlar

```
LINEAR_INSTABILITY_FOUND
QUANTUM_PRODUCTION_NOT_COMPUTABLE
BACKREACTION_NOT_COMPUTABLE
INSUFFICIENT_CANONICAL_INPUTS
```

Değişmeyen durumlar: Gate 5 NOT MET, Gate 6 NOT MET, Gate 9 NOT MET, Gate 8 PARTIAL,
Stage-5 CLOSED, P01 NOT STARTED, yeni kampanya **false**. QFA sonucu **değişmedi**.

## 6. Sık yapılan yanlış okumalar

1. **“Ω²>0 ⇒ kararlı”** — yanlış. Ω² işareti Hubble sürtünmesiyle birlikte değerlendirilir;
   Ω²_f>0 olan modlarda bile pencere kısa olabilir (`Q58_LIMITATIONS_TR.md` §2).
2. **“Testler geçti ⇒ mekanizma doğrulandı”** — yanlış. Testler yalnızca **motorun** doğruluğunu
   kanıtlar; fiziksel mekanizmanın kanıtı değildir.
3. **“`null` = 0”** — yasak. `n_k = null`, "üretim yok" demek değildir; "hesaplanamaz" demektir.
4. **“Vakum fiziksel olarak zorunlu”** — kanonik kaynak vakumun **formunu ve normalizasyonunu**
   verir, fiziksel seçimini tekilleştirmez (`CANONICAL_DEFINED_UP_TO_NUMERICAL_THRESHOLDS`).
5. **“Geri tepme ihmal edilebilir”** — hesaplanmadı; "ihmal edilebilir" ile "hesaplanamaz" aynı şey
   değildir.

## 7. Yeniden üretim sözleşmesi

- `evidence/` içeriği **yalnızca** motor tarafından yazılır; elle düzenlenmez.
- Herhangi bir kanıt dosyası değişirse `SHA256SUMS` yeniden üretilmelidir (motor son
  adımda yapar, `N40` kontrolü doğrular).
- Eski paketler salt okunurdur; Q58 hiçbir Q47–Q55/QFA/Q57/Q57.1 dosyasını yazmaz
  (`Q58_PROVENANCE.engine_independence`).
