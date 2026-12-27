# O4 — Analitik Pompa Sınırı ve P01 Parametre Uzayının Teorik Denetimi

**Tarih:** 2026-12-25 · **Dal:** `arena/df1d29e2-ptum-phase-transition-universe` · **PR #37 (DRAFT)**
**Girdi:** `validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json` (eşik bloğu `fd233d2befde5952…`,
okuma öncesi ve sonrası **aynı**: `O4_INVARIANCE.json`)
**Üreten:** `validation/v2.7.2_analytic_pump_bound/code/ptum_o4_pump_bound.py`
**Kapsam:** yalnızca kapalı-form cebir + yayımlanmış eserlerin yeniden okunması. **Hiçbir P01 satırı entegre
edilmedi**, hiçbir eşik değişmedi, hiçbir kapı hareket etmedi.

**Genel etiket: `DERIVED_WITH_APPROXIMATIONS`** — alt sonuçların etiketleri §5'te tek tek verilmiştir.

---

## §0 Kısa cevap (istenen soruya)

> **P01'in pompa sınırı analitik olarak türetilebiliyor mu?**

**Evet — ve türetilen değer, P01'in sıfır-tohum kolunda *tam olarak sıfırdır*.**
ψ sektörü ψ'ye göre **birinci dereceden homojendir** ve ψ'den bağımsız hiçbir kaynak terimi yoktur; bu yüzden
ψ ≡ 0 **tam bir çözümdür** (yaklaşık değil). Bu, kaynak kodun kendisi üzerinde doğrulandı:
`ptum_task1_simulation.background_equations` sıfır tohumda **60/60** parametre noktasında `psi_ddot = 0.0`
döndürüyor (`O4_ZERO_SEED_THEOREM.json`). "Pompanın getirdiği enerji" diye bir nicelik bu sistemde yoktur,
çünkü inhomojen bir terim yoktur; türetilebilen tek şey **bir başlangıç koşulunun büyütme üssüdür**.

> **Türetilemiyorsa matematiksel neden ne?**

İki ayrı neden var ve ikisi karıştırılmamalı:

1. **Sıfır tohum kolu için neden "sıfır" değil, "tanımsız eşik":** bir sınır, ancak bir *kaynak terimi*
   varsa anlamlıdır. Denklem homojense sınır sıfırdır ve **sıfır bir hacmi ayırt edemez**. P01'in birincil
   kolu (190 satırın 90'ı) bu nedenle keşif değil **özdeşlik testidir**.
2. **Pompa sınırının *karar eşiği* olarak türetilememesi:** büyütme üssünün sınırı türetilebiliyor ve
   türetildi: `G = ∫λ dt ≤ λ_max·T`, `λ_max = ½(−3H+√(9H²+4m_ψ²))`. Izgara üzerinde **G = 1.44 … 141.8
   e-kat**, gereken üs ise **≤ 5 e-kat**; yani marj **≥ 39 e-kat** (`O4_PUMP_BOUND_GRID.json`). Marjın bu
   kadar büyük olması, eşiği **etkisiz** kılar: pompa hacmin hiçbir noktasında belirleyici değildir.

> **P01'in hangi sonuçları bu nedenle yorumlanamaz?**

| Çıktı | Neden yorumlanamaz |
|---|---|
| **O1** satır başına quartic sınıflandırma | sıfır-tohum kolunda `Q = 0/0` **tanımsız** (yayımlanmış kayıtta bu iki satır zaten "insufficient oscillation data"); tohumlu kolda ise `Q` **pompayı değil başlangıç yer değiştirmesini** ölçer |
| **O2** kuplajın teslim ettiği enerji | sıfır-tohum kolunda **özdeşlikle sıfır**; tohumlu kolda da tavan `|V_min| = m_ψ⁴/(4λ_ψ)` ve bu tavan ızgaranın 45 noktasının 31'inde `ρ_Φ`'nın **10⁻¹⁹ – 10⁻²** katı |
| **O6** hacim haritası | "hacim" **teori uzayında değil tohum uzayında** bir hacimdir: sonucu belirleyen nicelik `ψ_seed/ψ_min(t₀)` |
| **T7'nin SUPPORTED dalı** | sıfır-tohum teoremiyle **analitik olarak dışlanmış** |
| **T7'nin FALSIFIED dalı** | pompa marjı ≥ 39 e-kat olduğu için **ulaşılamaz** |

Geriye **tek** bir dal kalır: `NOT_FOUND`. Yani P01, mevcut hâliyle **sonucu önceden belli bir kampanyadır**;
bunu söylemek kampanyayı yasaklamaz ama sonucunun *kanıt değeri* olmadığını söyler.

---

## §1 Yöntem

| Adım | Ne yapıldı | Nerede |
|---|---|---|
| Teorinin yeniden kurulması | eylem, işaret, normalizasyon, quartic terim, arka plan/pertürbasyon denklemleri **koddan** okundu | `O4_THEORY_AND_DIMENSIONS.json` |
| Sıfır-tohum teoremi | gerçek RHS üzerinde noktasal değerlendirme (60 nokta) + ψ-lineerlik testi | `O4_ZERO_SEED_THEOREM.json` |
| Büyütme üssü | karakteristik polinom, kesin kök; sınır `λ_max·T` | `O4_PUMP_BOUND_GRID.json` |
| Rezonans indirgemesi | Mathieu formu türetildi, `a, q` ızgara üzerinde değerlendirildi | `O4_RESONANCE_ANALYSIS.json` |
| Kriter cebiri | `R_vir = 1−1/Q`, `w = 1/(3−4/Q)` türetildi, **yayımlanmış satırlara** karşı sınandı | `O4_CRITERION_ALGEBRA.json`, `O4_PUBLISHED_IDENTITY_CHECK.json` |
| Beş eşik ayrımı | her okuma için tanık noktalar | `O4_FIVE_THRESHOLDS.json` |
| Bağımsız doğrulama | 3 yol + sentetik sayısal kontrol (7×10⁻¹⁵) | `O4_INDEPENDENT_DERIVATION.json` |
| P01 eşik denetimi | 7 eşik × 7 alan; eşik **değiştirilmedi** | `O4_P01_THRESHOLD_AUDIT.json` |

---

## §2 On sonuç

| # | Sonuç | İfade | Etiket |
|---|---|---|---|
| **S1** | Sıfır-tohum teoremi | ψ ≡ 0 tam çözüm; kuplaj ψ-denb. ∝ ψ, Φ-denb. ∝ ψ² olduğu için sıfırda hiçbir şey üretilmez. 60/60 noktada `psi_ddot = 0.0`, ψ-lineerlik oranı tek değer | `ANALYTICALLY_DERIVED` |
| **S2** | Büyütme üssü kesin | `λ² + 3Hλ − m_eff² = 0 ⇒ λ = ½(−3H+√(9H²+4m_eff²))`; aşırı sönümlü limitte `m²/3H`, sönümsüz limitte `m − 3H/2` | `ANALYTICALLY_DERIVED` |
| **S3** | Sınır ve marj | `G = ∫λdt ≤ λ_max T`; ızgarada `G = 1.44 … 141.8`, gereken `ln(ψ_basin/ψ_floor) ≤ 5`, marj `≥ 39.4` → **pompa bağlayıcı değil** (38/45 sınıfsal-geçerli noktada) | `ANALYTICALLY_DERIVED` |
| **S4** | Kriter çöküşü | `R_vir = 1 − 1/Q` **tam**; `w = 1/(3−4/Q)`. Dolayısıyla **T3 ⟺ Q>10**, **T2 ⟺ Q>10.22**, **T1 ⟺ Q>2** ve T1, T2/T3 tarafından **kapsanır**. "Üç bağımsız kriter" aslında **tek** kriterdir | `ANALYTICALLY_DERIVED` |
| **S5** | Q'nun yapısı | `λ_ψ` tamamen sadeleşir: `Q = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)`; izleme (tracking) çözümünde `Q = 1` **her parametrede**. Demek ki `Q>2` bir **uyarılma** kriteridir, "kuplajın kanıtı" değil | `ANALYTICALLY_DERIVED` |
| **S6** | Mathieu indirgemesi var, bandlar yok | `Φ = A_Φ sin m_Φt` ile `ω_ψ² = ω̄²(1+h cos 2m_Φt)`, `a = (m_ψ/m_Φ)²(ρ_A²/2−1)`, `q = −(m_ψ/2m_Φ)²ρ_A²`. Enerji korunumundan **ρ_A = 0.9952 (V₀'dan bağımsız)**, `a ≥ 0` için gereken **√2 = 1.4142**, fark **0.419 (%42 genlik, 2.02× enerji)**. 45/45 noktada **a<0** → tachyonik şerit; **band yapısı yok** | `ANALYTICALLY_DERIVED` |
| **S7** | Sonucu belirleyen nicelik | `Q−1 ∝ (A/ψ_min)²` ve `A ∝ ψ_min^{-1/2}` (adyabatik değişmez) ⇒ **`Q−1 ∝ ψ_min^{-3}`**. Yani kuyu derinleşirken uyarılma silinir; sonucu **başlangıç yer değiştirmesi oranı** belirler | `DERIVED_WITH_APPROXIMATIONS` |
| **S8** | Enerji tavanı | Kuyunun tamamı en fazla `|V_min| = m_ψ⁴/(4λ_ψ)` soğurabilir; `|V_min|/ρ_Φ` ızgarada **1.3×10⁻¹⁹ … 1.3×10⁸**. 1'i aştığı 14 noktada ψ vakum enerjisi tek başına arka plandan büyüktür, yani **modelin kendisi tutarsız**. Sonuç: enerjik olarak anlamlı transfer **yalnızca tutarsız bölgede** mümkün | `ANALYTICALLY_DERIVED` |
| **S9** | Pencere/ölçek asimetrisi | `H_c/m_Φ = 0.4007` **her V₀'da aynı** (ikisi de ∝√V₀/M); buna karşılık kampanya penceresi `5.9×10⁻⁶ … 1853` Φ periyodu ve `0.0015 … 46.7` Hubble zamanı kapsıyor. Yani "tek geçiş" varsayımı ızgaranın bir köşesinde doğru, diğerinde 1853 kez yanlış | `ANALYTICALLY_DERIVED` |
| **S10** | Eşiklerin kaynağı | T2 ve T3 sırasıyla **kodun 0.05'i** ve **kodun 0.2'si** ile aynı değil: ön-kayıt T3'te 0.10 kullanıyor (kod 0.2 → Q>5). Ayrıca `q`'nun iki normalizasyonu (`Q` vs `Q/2`) aynı "2.0" eşiğiyle iki farklı kriter veriyor | `ANALYTICALLY_DERIVED` |

---

## §3 Beş "pompa sınırı" okuması ayrıdır

`O4_FIVE_THRESHOLDS.json` — aynı noktada beş okumanın beşi de bağımsız olarak sağlanır/sağlanmaz:

| Okuma | Tanık **A** (V₀=10⁶⁴, m_ψ=10¹¹) | Tanık **B** (V₀=10⁵⁵, m_ψ=10¹⁵) |
|---|---|---|
| 1 Band girişi | ✅ (Φ(t=0)=0.99Φ_c, kinematik) | ✅ |
| 2 Net büyüme | ✅ üs **1.436** | ✅ üs **141.78** |
| 3 Arka plan düzeyinde transfer | ❌ `\|V_min\|/ρ_Φ = 1.3×10⁻¹⁸` | ✅ ama **1.3×10⁷** — yani model tutarsız |
| 4 Lineer kuramın bozulması | ✅ (ψ ~ ψ_min) | ✅ |
| 5 Hacimden bağımsız mekanizma | ❌ | ❌ |

**Kanıt:** 2 sağlanırken 3 sağlanmıyor ⇒ "büyüme" ≠ "transfer". 3 yalnızca modelin çöktüğü yerde sağlanıyor ⇒
"transfer" ≠ "fiziksel mekanizma". Beş okuma tek bir eşiğe indirgenemez; **fiziksel pompa eşiği** adını
hak eden tek okuma **3**'tür ve model onu tutarlı bölgede **26 mertebe** kaçırır.

---

## §4 P01 ile ilişki (özet; ayrıntı `P01_ESIK_DENETIMI_O4.md`)

- **T1 (`q>2.0`)**: enerji baskınlığı (`V4>|V2|`); `λ_ψ` sadeleştiği için kuplajı **test etmez**.
- **T2 (`|w−1/3|<0.05`)**: `Q>10.22`'ye **cebirsel olarak denk**.
- **T3 (`|R_vir−1|<0.10`)**: `Q>10`'a **tam denk**; yayımlanmış satırlarda `R=0.9061` ölçümü formülün
  verdiği `0.90611` ile **9.3×10⁻⁵** içinde uyuşuyor ⇒ kimlik doğrulandı.
- **T4/T5**: sıfır-tohum kolunda **boş** (ölçülecek yarım çevrim yok; NaN her toleransa duyarsız).
- **T6**: türetildi, ama **karar eşiği değil** → `NOT_APPLICABLE` (eşiğin kendisi silinmedi; durumu
  `UNRESOLVED` olarak **korundu**, O4 yalnızca neden işlemediğini raporluyor).
- **T7**: tek ulaşılabilir dal `NOT_FOUND`.

**Uyarı (tuning):** yayımlanmış tek pozitif satır `Q = 10.651`, `1/Q = 0.09389` — ön-kayıtlı T3 bandı
`0.10`. Yani **en sıkı ön-kayıtlı kriter, bilinen tek pozitiflerin özelliğine %6.1 mesafede**. Bu bir hata
değil, ama bir **tuning tehlikesidir** ve kayda geçmesi gerekir.

---

## §5 Etiketler ve sınırlar

| Alt sonuç | Etiket |
|---|---|
| Sıfır-tohum teoremi (S1) | `ANALYTICALLY_DERIVED` |
| Büyütme üssü + sınır (S2,S3) | `ANALYTICALLY_DERIVED` |
| Kriter cebiri (S4,S5) | `ANALYTICALLY_DERIVED` |
| Mathieu indirgemesi ve `a<0` (S6) | `ANALYTICALLY_DERIVED` |
| Tohum → kuyruk genliği haritası (S7) | `DERIVED_WITH_APPROXIMATIONS` |
| Enerji tavanı (S8) | `ANALYTICALLY_DERIVED` |
| Kuantum-tohumlu *fiziksel* hacim | `NOT_APPLICABLE` — kod `quantum_vacuum_seeded = False` diyor; bu bir ölçüm eksiği değil, **tanım alanı** sınırı |
| T6 (pompa sınırı ↔ eşik) karar eşiği olarak | `NOT_APPLICABLE` |
| Kuantum sektörünün sayısal kanıtı | `NUMERICALLY_SUPPORTED_ONLY` (yalnızca sentetik denklem kontrolü, modele dair değil) |

**Bu raporun yapmadıkları:** hiçbir P01 satırı koşulmadı; hiçbir kapı ilerletilmedi; `T1`–`T7`
değiştirilmedi (dosya hash'i önce = sonra); v2.1–v2.7.1 paketleri **8/8** doğrulandı ve dokunulmadı.

---

## §6 Kontroller (özet; ayrıntı `KONTROLLER_O4.md`)

| Kontrol | Beklenen | Analitik dayanak |
|---|---|---|
| C1 tohumlu yayımlanmış satır | `Q>10`, `R≈0.906` | `R=1−1/Q` kimliği; ölçümle 9.3×10⁻⁵ |
| C2 `V₀=10⁶⁴` sıfır tohum | **sinyal yok** (NaN) | S1 |
| C3 `α→0` | `W_pump = 0`; kuplaj kapanınca `m_eff² = −m_ψ²` sabit | S1/S2 |
| C4 `H=0` saf quartic | `w = 1/3`, `R_vir = 1` | `Q→∞`; virial `⟨ψ̇²⟩=λ⟨ψ⁴⟩` |
| C5 gate-7 no-go | `Q→1`, `w→0` | S5 (izleme çözümü) |
| **C6 (yeni)** | `a<0` her noktada ⇒ band yok | S6 |
| **C7 (yeni)** | sentetik denklemde ölçülen üs = formül (7×10⁻¹⁵) | §7 |

---

## §7 Bağımsız doğrulama (ayrıntı `BAGIMSIZ_DOGRULAMA_O4.md`)

- Yol 1 (karakteristik polinom) ile Yol 2 (WKB/Riccati: `√(m²−9H²/4) − 3H/2`) **cebirsel olarak aynı**
  formüldür (fark 2.4×10⁻⁷ göreli = kayan nokta). **İki türetim sayılmaz.**
- Yol 3 (Hamiltonyen/adyabatik değişmez) **üs vermez**; `A ∝ ω^{-1/2}` verir. Üs doğrulaması olarak
  kullanılamaz.
- Gerçekten bağımsız olan tek kontrol: **sentetik sabit katsayılı denklemin sayısal integrasyonu**
  (`ψ̈+3Hψ̇−m²ψ=0`, H ve m sabit, PTUM parametresi yok, P01 satırı yok): ölçülen üs ile formül
  **7.2×10⁻¹⁵** göreli farkla aynı.
- Yayımlanmış ölçümlere karşı: `R=1−1/Q` **9.3×10⁻⁵**; `Q→1` izleme değeri yayımlanmış 4 düşük-ölçek
  satırında `Q = 1.0001 … 1.1842` ile uyumlu.

---

## §8 Son rapor

### Tamamlananlar

1. Teori koddan yeniden kuruldu: eylem, `(−+++)`, normalizasyonlar, `U_int`, `m_eff²`, iki EOM; her denklem
   için **dosya + fonksiyon** bağlantısı verildi (`TURETIM_O4_TAM.md` §1).
2. Sıfır-tohum teoremi **kanıtlandı ve kod üzerinde doğrulandı** (60/60 nokta, tam sıfır).
3. Büyütme üssü kesin olarak türetildi, sınırı ızgara üzerinde değerlendirildi (`G = 1.44 … 141.8`),
   pompanın **bağlayıcı olmadığı** gösterildi (marj ≥ 39.4 e-kat).
4. Mathieu indirgemesi türetildi; enerji korunumundan `ρ_A = 0.9952` bulundu; `a<0` (45/45) ⇒ **band yapısı
   yok**; genlik açığı %42 / enerji açığı 2.02× olarak sayısallaştırıldı.
5. Kriter cebiri türetildi: **T1, T2, T3 tek bir `Q` kriteridir** (T3 ⟺ Q>10, T2 ⟺ Q>10.22) ve `λ_ψ`
   `Q`'dan tamamen sadeleşir.
6. Beş pompa-sınırı okuması tanıklarla ayrıldı; yalnızca 3.'sünün fiziksel olduğu, modelin onu tutarlı
   bölgede 26 mertebe kaçırdığı gösterildi.
7. Enerji tavanı haritalandı: `|V_min|/ρ_Φ = 10⁻¹⁹ … 10⁸`; anlamlı transferin **yalnızca tutarsız bölgede**
   mümkün olduğu saptandı.
8. P01'in yedi eşiği yedi alanla denetlendi; **hiçbiri değiştirilmedi**; beş öneri (R-1…R-5) ayrı sunuldu.
9. Bağımsız doğrulama: gerçekten bağımsız **tek** yolun ne olduğu açıkça yazıldı; sentetik sayısal kontrol
   7.2×10⁻¹⁵, yayımlanmış veri kontrolü 9.3×10⁻⁵.
10. Değişmezlik: eşik bloğu hash'i okuma öncesi/sonrası aynı, 8/8 paket dokunulmadı, kampanya sayısı **0**.
11. 8 Türkçe belge + 11 makine-okunur JSON + manifest üretildi; testler yazıldı ve koşturuldu.

### Kalanlar

1. **Tohum → kuyruk genliği haritası** kapalı formda yok; `Q−1 ∝ ψ_min^{-3}` ölçeklemesi adyabatik
   varsayıma dayanıyor ve büyük genlikli (yayımlanmış pozitif) satırlar bu varsayımın **dışında**.
   Bunun için ya tam nümerik harita ya da yeni bir analitik kısayol gerekir.
2. **Kuantum-tohumlu fizik** bu kodun tanım alanında değil (`quantum_vacuum_seeded = False`); O4 bunu
   kapatmıyor, yalnızca adını koyuyor. Gereken: ayrık mod toplamı olan bir kod (P05/P05 sonrası).
3. **`t_max` yetersizliği** ölçüldü (pencere 5.9×10⁻⁶ … 1853 Φ periyodu): "yerleşmiş" bir durum iddiası
   için `t ~ birkaç /m_Φ` gerekir. Bu **yeni bir kampanya** demektir; O4 yetkisi dışında.
4. **İki `q` normalizasyonu** (`Q` vs `Q/2`) hâlâ belgelerde karışık; v2.8 envanterinin sözlük işi (R-5).
5. **T6/T7'nin yeniden yazımı** öneri olarak duruyor; ön-kayıt dondurulmuş olduğu için **uygulanmadı**.

### Değişmeyen sınırlar

Gate 5 `NOT MET` · Gate 6 `NOT MET` · Gate 8 `PARTIAL` · Stage-5 `CLOSED` · PR #36 **OPEN** · PR #37
**DRAFT** · olgunluk `%87.5 HOLD Δ0.0` (tarihsel mühendislik kaydı) · P01 `DESIGNED_NOT_RUN` · kampanya
başlatılmadı · yeni fiziksel sonuç yok · üst katmana aktarım yok.
