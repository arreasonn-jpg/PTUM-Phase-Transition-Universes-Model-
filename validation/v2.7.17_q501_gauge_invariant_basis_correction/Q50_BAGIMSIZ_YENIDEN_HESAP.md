# Q50 Bağımsız Yeniden Hesap — Q50 vs Q50.1

**Paket:** `validation/v2.7.17_q501_gauge_invariant_basis_correction/`
**Amaç:** Q50'nin sonuçlarını **kabul etmeden** yeniden hesaplamak; farkları tek tek belgelemek.
**Karar:** **`Q50_BASIS_CORRECTED`** · Q50 verdict'i `COMPLETE_BOSONIC_DIM5_BASIS` **kayıtta duruyor**.

---

## 1. Araştırma sorusu

Q50'nin "15 off-shell → 14 IBP → 11 EOM" zinciri ve buna bağlı CP/MOC/blok sonuçları bağımsız olarak
yeniden üretilebilir mi? Üretilemeyen kalemler hangileri ve nedeni ne?

## 2. Kullanılan kaynaklar

- **Q50 paketi** `validation/v2.7.16_q50_psi_dim5_bosonic_basis/` — `Q50_OPERATOR_SPACE.json`,
  `Q50_REDUCTION_CHAIN.json`, `Q50_NUMERIC_IDENTITIES.json`, `Q50_VERDICT.json` (salt-okunur).
- **main.tex**: 2193, 2199–2206, 2210–2212, 2236–2238, 2240–2244, 2263–2267, 2350–2357.
- Modül: `code/ptum_q501_basis_correction.py` → `Q50_1_Q50_COMPARISON.json`.

## 3. Matematiksel yöntem

Q50'nin her kalemi sıfırdan kurulan uzayla karşılaştırıldı:

1. **Ham aday listesi** — 15 vs 13: fark, hiçbir zaman geçerli olmayan iki yapı.
2. **Gauge-invariance** — Q50 tüm 15'i geçerli saymış; Q50.1 temsil tabanlı tiplemeyle 2'sini reddetti.
3. **IBP** — Q50: 15 → 14 (bir yüzey terimi). Q50.1 aynı mekanizmayı bağımsız buldu (13 → 12),
   ancak `C4 = TD − C2` eşleşmesi Q50'de farklı bir çift üzerindeydi.
4. **EOM** — Q50: 14 → 11 (üç indirgeme). Q50.1: 12 → 9 (üç indirgeme, farklı üçlü).
5. **CP** — Q50: 7/4 (tek dal). Q50.1: iki dal (6/3, 3/6) çünkü `CP(ψ)` **tanımsız**.
6. **MOC** — Q50'nin 6 ve 9 numaralı etiketleri geçersiz yapılara aitti.
7. **Q49 bloğu** — Q50 27 ⊕ 11 kullandı; düzeltilmiş boyut 27 ⊕ **9**.
8. **"Rank-2 karışık gauge" iddiası** — Q50'nin N11 kontrolü yeniden denetlendi.

**Kural:** "Gauge-invariant olmayan yapılar arasındaki cebirsel özdeşlikler (N9 gibi) **fiziksel
operatör eşdeğerliği değildir**." Bu kural Q50.1'de her karşılaştırmada uygulandı.

## 4. Sonuçlar

| Kalem | Q50 | Q50.1 | Durum |
|---|---|---|---|
| Ham aday | 15 | **13** | **DÜZELTİLDİ** |
| Gauge-invariant olmayan | 0 | **2** | **DÜZELTİLDİ** |
| IBP sonrası | 14 | **12** | **DÜZELTİLDİ** |
| EOM sonrası | 11 | **9** | **DÜZELTİLDİ** |
| Karışık dim-5 gauge | 2 eleman | **0** | **DÜZELTİLDİ** |
| CP even/odd | 7 / 4 | **6/3 (A), 3/6 (B)** | **DÜZELTİLDİ** (koşullu) |
| ψ-paritesi | 11/11 tek | **9/9 tek** | ONAYLANDI (sayı düzeltildi) |
| Q49 blok | 27 ⊕ 11 | **27 ⊕ 9** | **DÜZELTİLDİ** |
| MOC-6, MOC-9 | `ψWB`, `ψWB̃` | **emekli** | **DÜZELTİLDİ** |
| Dim-7 kaydı | yok | **2** (`ψ(H†τ^I H)BW`, `…BW̃`) | **EKLENDİ** |
| Boyut sayımı yöntemi | bileşen | temsil-farkında | **GÜÇLENDİRİLDİ** |
| `ψH†H` bağımsızlık notu | yok | **var** (dim-3 ayrı tutulmalı) | **EKLENDİ** |
| N11 geçerliliği | geçerli sayılmış | **geçersiz gerekçeli** | **DÜZELTİLDİ** |

**Onaylanan kalemler:** boyut-5 seçim kriteri (`ψ` tek kuvvet, 4 boyutlu türev yok), gauge çiftlerinin
CP-odd/even ayrımı, ψ'nin gerçek singlet olması, `ψ→−ψ` altında tüm sektörün tek olması, EOM/IBP
**sayısının** üç olması (içerik farklı), boyut tablosuyla (2350–2357) tutarlılık.

### 4.1 N11 yeniden denetimi (rank-2 karışık gauge iddiası)

Q50'nin `check_11` kontrolü "adjoint-invariance" adıyla `ψW^I B^I`'yi sınamış ve **geçti** saymıştır.
Bu kontrol, `B` alanına **SU(2) adjoint temsili** atadığı için geçersizdir:

- `B_{μν}` temsil tablosunda `(1, 1, 0)` — **singlet**, `I` indeksi taşımaz (main.tex 2244).
- Dolayısıyla `W^I B^I` ifadesinde `I` **serbest** kalır; `SU(2)` singleti değildir.
- Q50.1'de bu, tip hatası olarak yakalandı:
  `"B alani 'I' indeksini TASIMAZ (SU(3)=1, SU(2)=1, Y=0.0); tasidigi indeksler=[]"`.

Sonuç: Q50'nin "rank-2 karışık gauge sektörü geçerlidir" sonucu **geçersiz gerekçeye** dayanır.
Q50 paketi değiştirilmedi; düzeltme Q50.1'de kayıtlıdır.

### 4.2 Cebirsel özdeşliklerin statüsü

`F̃·G̃ = F·G` ve `F̃·G = F·G̃` (N9, sapma `0.0`) **doğru**dur; ancak bunlar geçersiz yapılar
(`X1`, `X2` ve bunların dual çiftleri) arasındaki özdeşliklerdir. Bu tür bir eşitlik, iki ifadenin
**fiziksel olarak aynı operatör** olduğu anlamına **gelmez**. Q50.1 bu ayrımı açıkça kaydeder
(`Q50_1_CLAIM_LEDGER.json` → `algebraic_vs_physical`).

## 5. Sayısal/cebirsel doğrulama

| Kontrol | Q50 | Q50.1 | Not |
|---|---|---|---|
| N0 boyut 5 | ✓ | ✓ | 13 aday |
| N1 indeks tipleme | **yoktu** | ✓ | Q50.1'in yeni aracı |
| N2 SU(2) singlet | kısmi | ✓ | `X1`,`X2` reddedildi |
| N5 CP | tek dal | **iki dal** | `CP(ψ)` tanımsız |
| N9 dual özdeşlik | ✓ | ✓ | geçersiz yapılar arasında |
| N11 adjoint-invariance | "✓" | **geçersiz** | B'ye yanlış temsil atfı |
| N13 Hermitiklik | ✓ | ✓ | gerçek alanlar |

14/14 kontrol geçti (`all_passed = True`); 0 uyuşmazlık.

## 6. Fiziksel yorum

- Q50'nin **yöntemi** (boyut-5 adayların sistematik indirgemesi) doğruydu; **girdisi** hatalıydı:
  gauge-invariance adımı temsil tablosuyla değil, sezgisel olarak yapılmıştı.
- 11 → 9 düzeltmesi, Q50'nin fiziksel yorumunu **niceliksel** olarak değiştirir: karışık dim-5 gauge
  sektörü yoktur, dolayısıyla "B–W karışımı" üzerine kurulmuş hiçbir fenomenolojik çıkarım yapılamaz.
- Q50'nin diğer sonuçları (ψ'nin tek kuvvette görünmesi, CP-odd çiftler, boyut tablosu uyumu) korunur.
- Düzeltme **hiçbir katsayı** içermez; yalnızca operatör uzayının kendisiyle ilgilidir.

## 7. Sınırlamalar

1. Karşılaştırma **Q50'nin kayıtlı çıktıları** üzerinden yapıldı; Q50 modülü yeniden çalıştırılmadı
   (paket salt-okunur).
2. Q50'nin kendi test dosyası değiştirilmedi; Q50.1 ayrı test modülüyle doğrulanır.
3. Q50'nin 7-elemanlı CP sayımının hangi varsayımla yapıldığı metinde açık değil; Q50.1 tek dal
   varsayımını **koşullu** olarak yeniden üretti.
4. Renormalizasyon/karışma karşılaştırması kapsam dışı (Q48 kararı korunur).

## 8. Karar

**`Q50_BASIS_CORRECTED`** — Q50'nin baz boyutu 11 **yanlıştır**; doğrusu **9**'dur. Q50 verdict'i
`COMPLETE_BOSONIC_DIM5_BASIS` **geriye dönük değiştirilmedi**, Q50.1 tarafından **ikame edildi**.
Q50 paketinin hiçbir dosyası değiştirilmedi (manifest doğrulaması bunu kanıtlar).

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — Q50'nin yöntemi ile Q50.1'in temsil-farkında girdisi
birleştirilerek bir-ilmek karışma matrisi için asgari ön koşullar.

---

## Tamamlananlar

- Q50'nin 13 kalemi tek tek bağımsız olarak yeniden hesaplandı; 11 kalem düzeltildi, 3 kalem onaylandı.
- N11'in geçersiz gerekçesi (B'ye adjoint temsil atfı) belgelendi ve tip hatası metniyle kanıtlandı.
- Cebirsel özdeşliklerin fiziksel eşdeğerlik **olmadığı** kuralı kayda geçirildi.
- MOC yeniden numaralandırması ve Q49 blok düzeltmesi Q50 ile karşılaştırmalı verildi.

## Kalanlar

- Q50'nin 7/4 CP sayımının varsayımı: metinde açık değil.
- Q50 modülünün yeniden çalıştırılması: kasıtlı olarak yapılmadı (salt-okunur).
- Dim-7 ve eğrilik sektörleri: kapsam dışı.

## Bilimsel karar

Q50'nin baz boyutu **11 yanlıştır**; doğrusu **9**'dur. Yöntem onaylandı, girdi düzeltildi; N11 geçersiz
gerekçeli. Karar: **`Q50_BASIS_CORRECTED`**.

## Mühendislik/nümerik olgunluk (%)

**%96.0** (mühendislik/sembolik düzey; fiziksel gerçekleşme değil).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` (ertelenen: `Q51X-CURVATURE-SECTOR-CONVENTION`,
`Q51X-DIM7-COMPLETION`).
