# Q50.1 — Gauge-Invariance Baz Düzeltmesi (Bağımsız Denetim)

**Paket:** `validation/v2.7.17_q501_gauge_invariant_basis_correction/`
**Karar:** **`Q50_BASIS_CORRECTED`** — boyut-5 bosonik baz **11 → 9**.
**Fiziksel tamamlanma:** **%0.0** (hiçbir katsayı hesaplanmadı).

---

## 1. Araştırma sorusu

Q50'nin 11 elemanlı bazında yer alan

```
psi B_{mu nu} W^{I mu nu} ,      psi B_{mu nu} Wtilde^{I mu nu}
```

gerçekten `SU(2)_L` singleti mi? Değilse, düzeltilmiş boyut-5 bosonik baz kaç elemanlıdır ve bu
düzeltme Q49/Q50 zincirini nasıl etkiler?

## 2. Kullanılan kaynaklar

| Çapa | Satır | İçerik |
|---|---|---|
| Gauge grubu | 2193 | `SU(3)_c × SU(2)_L × U(1)_Y`, `Q_em = T_3 + Y` |
| Temsiller | 2199–2206 | `H(1,2,1/2)`; `B` ve `G` alan şiddetleri; `u_R(3,1,2/3)` … |
| Dört PTUM skaleri | 2210–2212 | `Φ, ψ, χ, Φ_res` gerçek `(1,1,0)` singletleri |
| Alan şiddetleri | 2240–2244 | `G^A_{μν}` (renk adjoint), `W^I_{μν}` (zayıf adjoint), `B_{μν} = 2∂_{[μ}B_{ν]}` (singlet) |
| Gauge kinetik | 2263–2266 | `−¼G² − ¼W² − ¼B²` (kanonik normalizasyon) |
| Higgs türevi | 2236–2238 | `D_μH = (∂_μ − igW_μ^Iτ^I/2 − i(g'/2)B_μ)H` |
| Z₂ (açık kırılma) | 1085–1089 | "explicitly broken when any `C_f ≠ 0`" |
| Z₂ (kendiliğinden) | 1140–1144 | `ψ_min = ±√(−m_eff²/λ_ψ)`, "Z₂ domain-wall problem" |
| CP ifadeleri | 2171, 2174, 2740 | yalnızca topluluk/genlik bağlamında — **ψ'nin CP'si tanımlı değil** |
| Q50 paketi | `329acaf`, `1a4179c` | salt-okunur; 23 girdilik manifest 0 uyuşmazlık |

Provenans: **TAM DOĞRULANDI**, `failing_checks: []` (16 kontrol; Q50 head/base, ebeveyn, kapsam,
7 manifest, 3 donmuş hash). Provenans ile bilimsel hesap ayrı raporlanır
(`PROVENANS_VE_DEGISMEZLER_Q501.md`).

## 3. Matematiksel yöntem

Temel araç **temsil-farkında indeks tiplemesi**: her alanın hangi indeksleri taşıyabileceği
temsil tablosundan gelir.

| Alan | SU(3) | SU(2) | Y | taşıdığı indeksler | boyut |
|---|---|---|---|---|---|
| `ψ` | 1 | 1 | 0 | — | 1 |
| `H` | 1 | 2 | +1/2 | `α, β` | 1 |
| `H†` | 1 | 2 | −1/2 | `α, β` | 1 |
| `H†H` | 1 | 1 | 0 | — | 2 |
| `H†τ^I H` | 1 | 3 | 0 | **`I`** | 2 |
| `G^A` | 8 | 1 | 0 | `A` | 2 |
| `W^I` | 1 | 3 | 0 | `I` | 2 |
| `B` | **1** | **1** | 0 | **—** | 2 |
| `D_μ` | 1 | 1 | 0 | `μ` | 1 |
| `J^μ = i(H†D^μH − h.c.)` | 1 | 1 | 0 | `μ` | 3 |

Bir aday operatör geçerlidir ancak ve ancak: (i) her indeks o indeksi **taşıyan** bir alana atanmışsa,
(ii) her indeks tam iki kez görünüyorsa, (iii) Lorentz indeksleri bir yukarı bir aşağı ise.

**Kritik nokta:** `B_{μν}` bir **singlet**tir; `I` indeksini taşımaz. `B^{Iμν}` yazımı bu nedenle
matematiksel olarak **tipte hatalıdır** — "gauge-invariant değil" demekten daha güçlü: *böyle bir nesne
yoktur*. `W^I_{μν}`'nin `I` indeksi hiçbir şeyle kapatılamaz; tek `W` ile `SU(2)` singleti kurulamaz.

## 4. Sonuçlar

| Kalem | Q50 | **Q50.1** |
|---|---|---|
| Boyut-5 ham aday | 15 | **13** |
| Bunlardan geçersiz | 0 | **2** (`X1`, `X2`) |
| IBP sonrası | 14 | **12** |
| EOM sonrası = bağımsız | 11 | **9** |
| Karışık dim-5 gauge sektörü | "rank 2" | **BOŞ** (0) |
| CP (tek dal) | 7 even / 4 odd | **iki dal: 6/3 ve 3/6** |
| Dim-7 kaydı | yok | **2** (`ψ(H†τ^I H)B W`, `…B W̃`) |

**Düzeltilmiş 9'lu baz** (dosya: `DUZELTILMIS_DIM5_BAZ.md`):

```
psi(H^dag H)^2,  psi G^2,  psi G Gtilde,  psi W^2,  psi W Wtilde,
psi B^2,  psi B Btilde,  psi^3 H^dag H,  psi^5
```

**Q49/Q50 MOC etiketleri:** MOC-6 (`ψWB`) ve MOC-9 (`ψWB̃`) **emekliye ayrıldı**
(`RETIRED_NOT_GAUGE_INVARIANT`); geçerli 9 sınıf MOC-1…MOC-9 olarak yeniden numaralandı.

**Q49 blok yapısı:** `Z = Z_ferm(27×27) ⊕ Z_bos(9×9)` (önce 27 ⊕ 11).

## 5. Sayısal/cebirsel doğrulama

**14/14 kontrol geçti** (`Q50_1_NUMERIC_IDENTITIES.json`):

| ID | Kontrol | Sonuç |
|---|---|---|
| N0 | 13 adayın boyutu = 5 | ✓ |
| **N1** | **temsil-farkında indeks tiplemesi** | geçerli 13 ✓, `X1`/`X2` hata: *"B alanı 'I' indeksini TAŞIMAZ"* |
| **N2** | `SU(2)_L` singlet | yalnızca `X1`, `X2` başarısız |
| N3 | U(1)_Y nötrlük | tümü 0 |
| N4 | Lorentz skaler (serbest indeks yok) | ✓ |
| N5 | CP iki dal | A: 6/3, B: 3/6 ✓ |
| N6 | ψ-paritesi (hepsi tek) | ✓ |
| N7 | `(D^μH)†H = ½∂^μ(H†H) + (i/2)J^μ` (yeni rastgele veri) | sapma `0.0` |
| N8 | `∂·J = 0` (H EOM) | `0.0` |
| N9 | `F̃·G̃ = F·G`, `F̃·G = F·G̃` | `0.0` — **ama** geçersiz yapılar arasında; fiziksel eşdeğerlik değil |
| N10 | mükerrer yok | 13/13 tekil |
| N11 | dim-7 karşılıklar: boyut **7**, gauge-invariant | ✓ |
| N12 | aritmetik: 13−1=12, 12−3=9 | ✓ |
| N13 | Hermitiklik (gerçek alanlar) | ✓ |

> Bu kontroller **operatör uzayının ve sembolik cebirin** tutarlılığını doğrular. Fiziksel katsayıları
> veya operatörlerin doğada gerçekleştiğini **kanıtlamaz**.

## 6. Fiziksel yorum

- Karışık `B–W` yapısının **fiziksel karşılığı yoktur**; `SU(2)` singletini kurmanın tek yolu Higgs
  üçlüsüdür: `ψ(H†τ^I H) B_{μν}W^{Iμν}` — boyutu **7**'dir, dolayısıyla dim-5 bazına **ait değildir**
  (dim-7 defterine iki karşılık olarak kaydedildi; uzay burada numaralandırılmadı).
- Kalan 9 operatör fiziksel olarak: Higgs portalının dim-5 uzantısı (1), gauge bozon çifti üretimi
  (6: 3 CP-even + 3 CP-odd *dal A* varsayımıyla), ψ'nin kendi sektörünün çoklu-ψ düzeltmeleri (2).
- `ψ→−ψ` **tam** simetri olarak dayatılırsa 9'u da yasaklıdır; metin bu simetrinin `C_f ≠ 0` iken
  açıkça kırıldığını (1085–1089) ve potansiyelin kendiliğinden kırdığını (1140–1144, domain-wall)
  yazar. Üç dal ayrı kaydedildi.
- Katsayılar hakkında **hiçbir** iddia yoktur; Z₂/CP koşullu olduğu için katsayı uydurulmadı.

## 7. Sınırlamalar

1. **CP(ψ) metinde tanımlı değildir** → tek bir CP etiketi ilan edilmedi, iki koşullu dal verildi.
2. **Dim-7 uzayı numaralandırılmadı**; yalnızca kaldırılan iki yapının Higgs'li karşılıkları kaydedildi.
3. Eğrilik sektörü ve diğer PTUM skalerleri (Φ, χ, Φ_res) kapsam dışı (Q50 kararı korunur).
4. `ψH†H` (boyut 3) bazda ayrı tutulmazsa 9 bağımsız **değildir**.
5. Katsayılar, `Λ`, `Z_ψ`: **yok**. Renormalizasyon/anormal boyut **hesaplanmadı**.

## 8. Karar

**`Q50_BASIS_CORRECTED`** — iki yapı gauge-invariant olmadığı için fiziksel bağımsız bazdan çıkarıldı;
baz 11 → **9**. Düzeltilmiş baz kapsam içinde **kapalıdır** (13 → 12 → 9, her adım özdeşlik ve
numerik kontrolle).

**Değişmeyen kararlar:** Q47 `OPERATOR_NOT_PHYSICALLY_SPECIFIED` · Q48 `RENORMALIZATION_INCOMPLETE` ·
Q49 `SYMBOLIC_STRUCTURE_ONLY` · Q50 `COMPLETE_BOSONIC_DIM5_BASIS` (kayıtta duruyor; Q50.1 tarafından
*ikame edildi*, geriye dönük değiştirilmedi) · S1 `SUSPENDED_PENDING_PREREQUISITE` ·
Gate 5/6/9 NOT MET · Gate 8 PARTIAL · Stage-5 CLOSED · P01 NOT STARTED · PR #36 OPEN · PR #37 DRAFT.

## 9. Sonraki araştırma sorusu

**`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`** — 9 elemanlı düzeltilmiş baz için bir-ilmek
renormalizasyonunun asgari ön koşulları. Ertelenen: `Q51X-CURVATURE-SECTOR-CONVENTION`,
`Q51X-DIM7-COMPLETION`.

---

## Tamamlananlar

- `ψ B W` ve `ψ B W̃` yapılarının `SU(2)_L` singleti **olmadığı** temsil tablosundan kanıtlandı
  (B'nin `I` indeksini taşımadığı; `B^{Iμν}` yazımının tipte hatalı olduğu).
- Q50'nin N11 kontrolünün **geçersiz** olduğu belgelendi: B'ye yanlışlıkla adjoint temsil atfedilmişti.
- Düzeltilmiş baz bağımsız olarak yeniden kuruldu: 13 aday → IBP 12 → EOM **9**.
- Higgs ile kapatılmış karşılıklar sınıflandırıldı ve boyutları **7** olarak doğrulandı.
- CP iki dala, Z₂ üç dala ayrıldı; "gauge izinliliği / PTUM ek simetrisi / Lagrangian'da açıkça bulunma"
  kavramları ayrı ayrı kaydedildi.
- 16 çapa + 15 kalem yokluk taraması; 14/14 numerik-cebirsel kontrol; 26 iddia; manifest 0 uyuşmazlık.
- Q49 blok yapısı düzeltildi (27 ⊕ 9); MOC-6 ve MOC-9 emekliye ayrıldı.

## Kalanlar

- 9 katsayı ve dim-7 katsayıları: **yok** (atama 0).
- CP(ψ) tanımı: kanonik metinde **yok** (koşullu dallar).
- Dim-7 uzayının tam numaralandırılması: yapılmadı.
- Eğrilik ve diğer-skaler sektörleri: kapsam dışı.
- Bir-ilmek `Z` matrisi, `γ`: **hesaplanmadı**.

## Bilimsel karar

**`Q50_BASIS_CORRECTED`**: boyut-5 bosonik baz **9** elemandır; `ψ B W` ve `ψ B W̃` geçersizdir;
karışık dim-5 gauge sektörü **boştur**; karşılıkları dim-7'dir. Katsayılar hakkında iddia yoktur.

## Mühendislik/nümerik olgunluk (%)

**%96.0** (ağırlık toplamı 1.0). Bileşenler: provenans 0.07 · çapa+yokluk 0.06 ·
temsil-farkında indeks denetimi 0.14 · düzeltilmiş uzay 0.14 · IBP/EOM 0.12 · CP/Z₂ 0.12 ·
Q50 karşılaştırması 0.12 · Q49 bloğu 0.06 · numerik 0.10 · iddia defteri 0.03 (hepsi 1.0);
katsayı/bir-ilmek bileşeni (ağırlık 0.04) **0.00**.
Bu yüzde **yalnızca mühendislik, sembolik ve numerik doğrulama** düzeyidir; teorinin doğruluğu veya
fiziksel gerçekleşme olasılığı **değildir**.

## Fiziksel tamamlanma (%)

**%0.0** — hiçbir katsayı hesaplanmadı, hiçbir gözlemsel nicelik üretilmedi.

## Q51 için önerilen araştırma sorusu

**`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`**: 9 elemanlı baz için bir-ilmek ön koşullarının asgari listesi
ve sıralaması. Ertelenen: `Q51X-CURVATURE-SECTOR-CONVENTION`, `Q51X-DIM7-COMPLETION`.
