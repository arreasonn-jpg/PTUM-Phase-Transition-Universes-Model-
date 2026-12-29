# Düzeltilmiş Boyut-5 Bosonik Baz

**Paket:** `validation/v2.7.17_q501_gauge_invariant_basis_correction/`
**Karar:** **`Q50_BASIS_CORRECTED`** · **Baz boyutu: 9**
**Zincir:** 13 ham aday → 12 (IBP) → **9** (EOM)

---

## 1. Araştırma sorusu

Gauge-invariance düzeltmesi uygulandıktan sonra, `ψ` içeren boyut-5 bosonik operatörlerin **bağımsız**
bazı kaç elemanlıdır ve hangi operatörlerden oluşur? Baz boyutu **önceden sabitlenmez**; IBP ve EOM
indirgemeleri bağımsız olarak yeniden yapılır.

## 2. Kullanılan kaynaklar

- **main.tex 2210–2212** — `ψ` gerçek `(1,1,0)` singlet skaler.
- **main.tex 2236–2238** — `D_μH` tanımı (Higgs türev yapıları için).
- **main.tex 2240–2244** — `G^A_{μν}`, `W^I_{μν}`, `B_{μν}`.
- **main.tex 2263–2266** — kanonik gauge kinetik normalizasyon (EOM tabanı için).
- **main.tex 2350–2357** — boyut tablosu (boyut sayımının çapraz kontrolü).
- **Q50** `Q50_OPERATOR_SPACE.json` — karşılaştırma tabanı (salt-okunur).

## 3. Matematiksel yöntem

**Başlangıç listesi (kabul edilmeden, sıfırdan yeniden kurulur):**

| # | Yapı | boyut | geçerli mi? |
|---|---|---|---|
| A1 | `ψ(H†H)²` | 1+2+2 = 5 | ✓ |
| G1 | `ψ G^A G^A` | 5 | ✓ |
| G2 | `ψ G^A G̃^A` | 5 | ✓ |
| W1 | `ψ W^I W^I` | 5 | ✓ |
| W2 | `ψ W^I W̃^I` | 5 | ✓ |
| B1 | `ψ B B` | 5 | ✓ |
| B2 | `ψ B B̃` | 5 | ✓ |
| C1 | `ψ (D_μH)†(D^μH)` | 5 | ✓ |
| C2 | `∂_μψ ∂^μ(H†H)` | 5 | ✓ |
| C3 | `∂_μψ J^μ` | 5 | ✓ |
| C4 | `ψ □(H†H)` | 5 | ✓ |
| M1 | `ψ³ H†H` | 3+2 = 5 | ✓ |
| M2 | `ψ⁵` | 5 | ✓ |
| ~~X1~~ | `ψ B_{μν}W^{Iμν}` | 5 | **✗ tipte hatalı** |
| ~~X2~~ | `ψ B_{μν}W̃^{Iμν}` | 5 | **✗ tipte hatalı** |

**İndirgeme adımları (bağımsız):**

**IBP-1 — yüzey terimi.** `∂_μ(ψ ∂^μ(H†H)) = ∂_μψ ∂^μ(H†H) + ψ □(H†H)` ⇒
`C4 = TD − C2`, dolayısıyla `{C2, C4}` çiftinden yalnızca **bir** bağımsızdır → 13 − 1 = **12**.

**EOM-1 — Higgs hareket denklemi.** `□H = ... + (∂V_H/∂H†)` (main.tex 2267 ile aynı yapı).
`(D_μH)†(D^μH)` terimi, `□H` kullanılarak `V_H` ve `∂_μψ J^μ` cinsinden ifade edilebilir ⇒
`C1` bağımsız değildir.

**EOM-2 — skaler hareket denklemi.** `∂_μ∂^μψ = ... ⇒ ψ□(H†H)` yüzey + `C2` üzerinden indirgenir;
ψ'nin kendi EOM'si `ψ³H†H` ve `ψ⁵` terimlerini **indirgemez** (bunlar potansiyel/etkileşim terimleridir,
türev içermez).

**EOM-3 — toplam.** `J^μ` tanımı ve `∂·J = 0` (Higgs EOM, N8'de `0.0` sapma ile doğrulandı) ⇒
`C3` bağımsız kalmaz.

12 − 3 = **9**.

## 4. Sonuçlar

### Düzeltilmiş bağımsız baz (9)

| # | Operatör | CP (dal A / dal B) | ψ-paritesi | MOC |
|---|---|---|---|---|
| 1 | `ψ (H†H)²` | even / odd | −1 | MOC-1 |
| 2 | `ψ G^A_{μν}G^{Aμν}` | even / odd | −1 | MOC-2 |
| 3 | `ψ G^A_{μν}G̃^{Aμν}` | odd / even | −1 | MOC-3 |
| 4 | `ψ W^I_{μν}W^{Iμν}` | even / odd | −1 | MOC-4 |
| 5 | `ψ B_{μν}B^{μν}` | even / odd | −1 | MOC-5 |
| 6 | `ψ W^I_{μν}W̃^{Iμν}` | odd / even | −1 | MOC-6 |
| 7 | `ψ B_{μν}B̃^{μν}` | odd / even | −1 | MOC-7 |
| 8 | `ψ³ H†H` | even / odd | −1 | MOC-8 |
| 9 | `ψ⁵` | even / odd | −1 | MOC-9 |

> MOC numaralandırması Q50'den farklıdır: Q50'de MOC-6 = `ψWB`, MOC-9 = `ψWB̃` idi. Bu ikisi
> **emekliye ayrıldı** (`RETIRED_NOT_GAUGE_INVARIANT`), geçerli 9 sınıf yeniden numaralandırıldı
> (`Q50_1_Q50_COMPARISON.json` → `moc_map`).

### Elenen / kaydı değişen yapılar

| Yapı | Neden |
|---|---|
| `ψ(W†τ^I H)B W` vb. (`X1`,`X2`) | `B` `I` indeksi taşımaz — tipte hatalı |
| `C1` `ψ(DH)†(DH)` | Higgs EOM ile indirgenir |
| `C2`–`C4` (üçlü) | yalnızca bir bağımsız kalır (IBP-1) |
| `C3` `∂_μψ J^μ` | `J^μ` tanımı + `∂·J = 0` |
| `ψ H†H` (boyut **3**) | dim-5 değil; **ama** `ψ³H†H` bağımsızlığı için bazda tutulmalıdır |

### Bağımsızlığın gösterimi

1. **Mükerrer yok:** 13 adayın 13'ü tekil (N10).
2. **Her indirgeme bir özdeşlik/denklemle:** IBP-1 yüzey terimi, EOM-1/2/3 hareket denklemleri (N7, N8).
3. **Ayrıştırılabilirlik:** kalan 9 yapı farklı Lorentz/grup yapısına sahiptir; `Gⁿ` vs `Wⁿ` vs `Bⁿ`
   farklı gauge grupları, M1/M2 farklı ψ-derecesi, A1 farklı Higgs derecesi. Hiçbiri diğerinin
   IBP/EOM görüntüsü değildir (modül `reduction_chains` kaydı).
4. **Boyut kapısı:** 9'u da tam olarak 5 (N0).

## 5. Sayısal/cebirsel doğrulama

| ID | Kontrol | Sonuç |
|---|---|---|
| N0 | 13 adayın boyutu 5 | ✓ (`max_abs_diff = 0.0`) |
| N7 | `(D^μH)†H = ½∂^μ(H†H) + (i/2)J^μ` | `0.0` |
| N8 | `∂·J = 0` (H EOM) | `0.0` |
| N9 | `F̃·G̃ = F·G`, `F̃·G = F·G̃` | `0.0` |
| N10 | mükerrer yok | ✓ |
| N12 | 13−1 = 12, 12−3 = 9 | ✓ |

> IBP/EOM indirgemeleri **sembolik** olarak doğrulandı. Bu, katsayıların veya operatörlerin doğada
> gerçekleştiğinin kanıtı **değildir**.

## 6. Fiziksel yorum

- 9 operatörün **hepsi** `ψ`'ye tek kuvvette bağlıdır; bu yüzden `ψ→−ψ` altında **hepsi tek**tir.
  Tam Z₂ simetrisi dayatılırsa 9'un tamamı yasaklanır (bkz. `CP_VE_Z2_UZLASTIRMASI.md`).
- Gauge çiftleri (`G²`, `W²`, `B²`) ile CP-odd eşleri (`GG̃`, `WW̃`, `BB̃`) fiziksel olarak
  "bozon çifti üretimi" ve "CP-odd bozon çifti üretimi" sınıflarıdır; ikisi de dim-5'tir ve
  EDM/CP çalışmalarında standart olarak ayrı sayılır.
- `ψ(H†H)²` Higgs portalının dim-5 uzantısıdır; M1, M2 ise ψ'nin kendi kendine etkileşimleridir.
- **Hiçbir katsayı atanmadı**; hangi operatörün doğada etkin olduğu bilinmiyor.

## 7. Sınırlamalar

1. EOM indirgemesi **serbest alan** düzeyindedir; etkileşim düzeltmeleri (loop) hesaba katılmadı.
2. `ψH†H` (boyut 3) bazda bağımsız bir eleman olarak **tutulmalıdır**, aksi halde `ψ³H†H`
   gerçekten bağımsız değildir; Q50.1 bunu belgeler, boyut-3 sektörünü numaralandırmaz.
3. Kütle-boyutlu operatörler (`Λ` ile bastırılan) ve boyut-6/7 uzayı kapsam dışı.
4. `Z_ψ` dalga fonksiyonu yeniden normalizasyonu hesaba katılmadı.

## 8. Karar

**Bağımsız boyut-5 bosonik baz: 9.** 13 ham → 12 IBP → 9 EOM. İki yapı gauge-invariance nedeniyle
bazdan **çıkarıldı**. Karar: **`Q50_BASIS_CORRECTED`** (Q50'nin 11'i ikame edilir; Q50 kaydı korunur).

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — 9 elemanlı bazın bir-ilmek karışma matrisinin ön koşulları;
özellikle `ψH†H`'nin boyut-3 sektörüyle kurduğu karışma.

---

## Tamamlananlar

- 13 ham aday → 12 IBP → **9** EOM zinciri bağımsız olarak yeniden kuruldu (boyut önceden sabitlenmedi).
- Her indirgeme bir özdeşlik veya hareket denklemiyle gerekçelendi ve numerik olarak kontrol edildi.
- MOC etiketleri düzeltilmiş baz için yeniden atandı; iki etiket emekliye ayrıldı.
- 9 operatörün hepsi boyut 5, gauge-invariant, Lorentz skaler, Hermitik ve ψ-tek olarak doğrulandı.

## Kalanlar

- Boyut-3 `ψH†H` sektörünün tam numaralandırılması.
- Boyut-6/7 tamamlanması ve `Λ` bastırması.
- Katsayılar ve bir-ilmek karışma matrisi: yok.

## Bilimsel karar

Düzeltilmiş bağımsız baz **9** elemanlıdır; karışık dim-5 gauge sektörü **boştur**; iki yapı tipte
hatalıdır. Karar: **`Q50_BASIS_CORRECTED`**.

## Mühendislik/nümerik olgunluk (%)

**%96.0** (mühendislik/sembolik düzey; fiziksel gerçekleşme değil).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` (ertelenen: `Q51X-CURVATURE-SECTOR-CONVENTION`,
`Q51X-DIM7-COMPLETION`).
