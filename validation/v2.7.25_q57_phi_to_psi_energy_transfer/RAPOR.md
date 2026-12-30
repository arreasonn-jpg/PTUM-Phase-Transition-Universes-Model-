# PTUM — Q57: Φ→ψ ENERJİ AKTARIM KANALI DENETİMİ (v1.0)

**Paket:** `validation/v2.7.25_q57_phi_to_psi_energy_transfer/`
**Araştırma sorusu:** PTUM'un kanonik Φ–ψ etkileşimleri, Φ alanındaki enerjiyi ψ alanına
aktarabilecek fiziksel ve matematiksel olarak tutarlı bir kanal sağlıyor mu?

**Kısa yanıt:** **Kanal vardır, korunumludur ve yetersizdir — dahası kanonik yokuş boyunca
ters işaretlidir.** Φ'nin enerjisini ψ'ye akıtan dissipatif bir mekanizma kanonik modelde
**yoktur**; ψ'nin genliği (varsa) tachyonik büyüme ile artar, aktarımla değil.

---

## 0. Temel ilke

> Φ alanındaki enerjinin yüksek olması, bu enerjinin ψ alanına aktarılabildiğini **göstermez**.

Bu paket sırayı korumuştur: **önce aktarım kanalını denklemlerden türet**, **sonra büyüklüğünü
hesapla**, **en son kuartik etkinleşmeye etkisini değerlendir**. Enerji rezervinin yeterli olması
(`gereken/rezerv = 3.4e-14`) ile kanalın mevcut olması ayrı tutulmuştur.

## 1. Yöntem

1. **Provenans (S0):** 11 önceki manifest (283 dosya, 0 uyuşmazlık), `main.tex` hash'i, 10 ham
   kanıt dosyası, QFA commit/manifest.
2. **Çapalar (S1):** 35 kanonik çapa, token doğrulamalı.
3. **Envanter (S2/S2b):** 20 terim, 5 sınıf, tüm parametreler etiketli.
4. **Türetim (S3):** Euler–Lagrange + zincir kuralı; kimlikler makine duyarlığında doğrulandı.
5. **Kanal sınıflandırması (S4):** 6 mekanizma.
6. **QFA bağlantısı (S5):** değerler bağımsız yeniden üretildi.
7. **Sayısal doğrulama (S7):** 21 bağlı koşu, 3 çözücü × 3 tolerans × 3 ızgara.
8. **Verimlilik (S6):** yerel korunuma dayalı tanım, analitik sınır, hesaplanan değer.
9. **Eksik/uzantı ayrımı (S8), karar (S9), defter (S11), olgunluk (S12), değişmezler (S13).**

## 2. Tamamlananlar

### 2.1 Analitik

| sonuç | ifade |
|---|---|
| tek doğrudan etkileşim | `U_Φψ = (αm_ψ²/(2E_th²))Φ²ψ²` (boyut-4, `α` boyutsuz) |
| aktarım akımı | `Q_ψ^0 = -Q_Φ^0 = +(αm_ψ²/E_th²)Φψ²Φ̇` |
| işaret kuralı | `sign(Q_ψ^0) = sign(ΦΦ̇)`; kanonik yokuşta **ψ → Φ** |
| korunum | `Q_Φ^0 + Q_ψ^0 = 0` (dissipatif değil) |
| değişmez alt-manifold | `ψ=0 ⇒ Q ≡ 0` ve Φ çapraz terimi sıfır |
| uyarma kaydırması | `Q_ψ,exc^0 = C_AΦΦ̇(ψ² - ψ_0,loc²)`, minimumu izlerken **sıfır** |
| kapasite sınırı | `|∫Q_ψ^0dt| ≤ C_Aψ²|Δ(Φ²)|/2 = 9.95e50 GeV⁴` |
| gereken uyarma | `U(√2ψ_0) = μ⁴/(4λ_ψ) = 9.90e48 GeV⁴` |

### 2.2 Bağımsız yeniden üretilen (kayıtlı → yeniden hesap)

| nicelik | kayıt | Q57 | fark |
|---|---|---|---|
| `3H_c/(2μ)` | 4.285825 | **4.285825** | `8.3e-16` |
| `3H_{c,V}/(2μ)` | 3.50 | 3.4994 | −0.02% |
| `H_c` | 4.0306e12 | **4.0306e12** | <1e-15 |
| doğal IC `R₄` | 1/2 | **1/2** (strict değil) | 0 |
| `1e64` quartik satır | 0/42 | **0/42** | 0 |
| `m_eff²<0 ⟺ |Φ|<Φ_c` | — | doğrulandı | — |

### 2.3 Tarama, yakınsama ve kimlikler

* **21 koşu**, hepsi başarılı; çözücü ayarları kayıtlı.
* **Zincir kuralı artığı `≤2.74e-16`** (ODE ile enerji kimliği aynı denklem).
* FD enerji artığı ızgara ile **monoton** küçülüyor (`6.79e-1 → 1.78e-1 → 7.09e-2`, `p ≈ 0.97`).
* 3 çözücü **aynı sınıflandırma** (`1.6e-14` yayılım); 3 tolerans `0.0`; 3 ızgara `1.3e-6`.
* Φ geri tepkimesi `|Δφ|/φ_c = 1.29e-10` → kanal fuel dinamiğini değiştirmiyor.

### 2.4 Temel sayısal bulgu (yeni)

Kanonik ölçekli seedlerde (≤5ψ_0) alan **anlık minimumu izler** (`ψ/ψ_0,loc → 1.00`), genlik
`8–9.5 ψ_0`'a çıkar (**yani genlik engel değildir**) ama `R₄ ≈ 0.33`, `w ≈ 0` kalır — kuadratik
salınım. Kuartik salınım (`R₄>0.5`, `w→1/3`) yalnızca `|ψ_init| ≳ 200ψ_0` (**kanonik olmayan**
seed) ile görülür ve o zaman bile gereken uyarmanın `~1e-3`'ü kanaldan gelir.

## 3. Kalanlar

1. **Eksik kanonik parametreler:** `Λ`, `g_ψH`, `C_f`, `E_th` nokta değeri, `λ_ψ` nokta değeri.
2. **İncelenmemiş bölgeler:** kuantum mod üretimi (`δψ_k`), inhomojen/3B evrim, SM/Higgs arka planı,
   `Φ`'nin gerçek çok-alanlı evrimi, `χ` ve `Φ_res` sektörleri.
3. **Çözülemeyen mekanizma sorunları:** ψ'ye ilk genliği verecek kanonik mekanizmanın büyüklüğü
   hesaplanmadı (`INSUFFICIENT_CANONICAL_INPUTS`); ψ→SM akış hızı hesaplanamıyor.
4. **Yeni tespit edilen yapısal sorun:** iki-alan kesiti geç zamanlarda `H² ≤ 0` patolojisine girer
   (ψ sektörünün Hilbert enerjisi `V_min = -2.5e51 GeV⁴` düzeyinde negatif kalır); bu, kesitin
   SM/reheating olmadan geç zamanlarda geçersiz olduğunu gösterir.

## 4. Karar

| soru | yanıt |
|---|---|
| Φ→ψ kanalı kanonik olarak var mı? | **Var** (`U_Φψ`), ama **korunumlu** ve kanonik yokuşta **ters işaretli** |
| Dissipatif Φ→ψ aktarımı var mı? | **Yok**; ψ'de tek kuvvet içeren hiçbir terim yok, Φ→ψψ bozunması yok |
| ψ genliğini ne artırır? | **Tachyonik büyüme** (`|m_eff|`), aktarım değil; sınır `ψ_0,loc(Φ)` |
| Kanonik yüksek ölçekte kuartik etkinleşme? | **Görülmedi** (kanonik ölçekli seedlerde `R₄ ≈ 0.33`) |
| Enerji yeterli mi? | **Evet** (14 mertebe fazla) — ama yeterlilik kanalın varlığını göstermez |
| Sonuç kanonik mi? | Kanonik kesitte **evet**; kuartik adaylar ise **`NON_CANONICAL_LARGE_SEED`** |
| Birincil karar | **`CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT`** |

İkincil: `INSUFFICIENT_CANONICAL_INPUTS`, `TRANSFER_CHANNEL_PRESENT_BUT_UNQUANTIFIED`.
Kullanılmayan: `CANONICAL_TRANSFER_CHANNEL_IDENTIFIED`, `NO_DIRECT_CANONICAL_TRANSFER_CHANNEL`,
`INDIRECT_TRANSFER_ONLY`, `NUMERICALLY_UNRESOLVED` (gerekçeler `RESEARCH_DECISION.md` §3).

## 5. Dört bağımsız olgunluk boyutu (durum etiketleri, sahte yüzde yok)

| boyut | durum | dayanak | eksikler |
|---|---|---|---|
| **Yazılım ve kanıt kökeni** | **STRONG** | 11 manifest (283 dosya), 35 çapa, ASCII tek dosya, SHA256 manifest + test | — |
| **Sayısal doğrulama** | **MODERATE** | 21 koşu, 3 çözücü × 3 tolerans × 3 ızgara, zincir kuralı `2.7e-16` | FD artığı ızgara duyarlı; kuantum mod yok; geç zaman patolojisi |
| **Teorik/matematiksel kapanış** | **MODERATE_WEAK** | akımlar kapalı formda, bağımsız türetildi ve işaret konvansiyonu çözüldü | ψ→SM hızı ve seed genliği hesaplanamıyor |
| **Fiziksel doğrulama** | **NONE** | kanonik yüksek ölçekte kuartik etkinleşme görülmedi | yeni fiziksel parametre yok, Stage-5 yok |

## 6. QFA bağlantısı

`3H_c/(2μ) = 4.285825` birebir yeniden üretildi; kanalın `H` üzerindeki etkisi `≤1.5e-8` olduğundan
QFA'nın `THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION` kararı **kanaldan bağımsızdır** ve
**korunur**. Q57, QFA'nın açık bıraktığı "aktarım kanalı modellenmedi" boşluğunu kapatmıştır.

## 7. Öneri

**Sonraki tek araştırma görevi:** `Q58-QUANTUM_SEED_AMPLITUDE_FROM_LINEAR_WATERFALL_MODES`
(kanonik `δψ_k` mod denkleminden seed genliğini, yeni katsayı atamadan hesaplamak).
**Q56:** ERTELENMELİ — Q57 sonucu Q56'nın varsayacağı kuartik arka planı desteklemiyor.

## 8. Testler (yerel ve CI AYRI)

* **Yerel:** Q57 test dosyası **159 geçti / 0 başarısız**; motor iç denetimleri **64/64 geçti**;
  tam suite **2348 geçti / 1 atlandı / 0 başarısız** (433.6 s).
* **CI:** koşu **52833479399** (`0b394a8`) **iş başlamadan `cancelled`** oldu; 8 iş hiç
  çalışmadı, 3 iş workflow koşulu gereği `skipped`. Sonraki koşu **52835085395** (`fd0ba36`)
  `queued`. Aynı workflow'un bundan önceki üç koşusu (`52799926532`, `52814491756`,
  `52823261020`) da **`cancelled`** ⇒ **runner/altyapı sorunu**. Bu bir bilimsel başarısızlık
  **değildir**, ama **başarı da değildir**: CI **DOĞRULANMAMIŞTIR** ve kuyrukta bekleyen
  workflow başarılı sayılmaz.

## 9. İlke

Aktarım kanalının **varlığı**, kuartik etkinleşmenin **gerçekleştiği** anlamına gelmez. Bu iki iddia
bu pakette ayrı tutulmuş; kuartik etkinleşme **iddia edilmemiştir**.
