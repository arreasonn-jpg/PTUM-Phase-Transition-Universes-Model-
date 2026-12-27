# O4 — P01 Ön-Kayıt Eşiklerinin Teorik Denetimi

**Kural:** bu belge **hiçbir eşiği değiştirmez**. Ön-kayıt dosyası
(`validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json`) O4 tarafından okundu; SHA-256'sı işlem
öncesi ve sonrası **aynı** (`before == after`), eşik bloğu `fd233d2befde5952…` değişmedi
(`O4_INVARIANCE.json`). Burada yapılan tek şey: her eşiğin **matematiksel tanımı, boyutu, analitik
gerekçesi, geçerlilik aralığı, hata sınırı, kodla ilişkisi ve fiziksel yorum sınırı**nı yazmak ve O4'ün
bulgusunu ayrı bir alanda tutmak.

Makine-okunur: `O4_P01_THRESHOLD_AUDIT.json`.

---

## §1 Özet tablo

| # | Eşik | `Q` cinsinden | Ön-kayıt durumu | O4 bulgusu |
|---|---|---|---|---|
| T1 | `q > 2.0` | `Q > 2` | `PRE_EXISTING_CODE_CONVENTION` (korundu) | `λ_ψ` sadeleşir ⇒ kuplajı test etmez; T2/T3 tarafından kapsanır |
| T2 | `|w_exc − 1/3| < 0.05` | **`Q > 10.222`** | `PRE_EXISTING_CODE_CONVENTION` (korundu) | T3 ile %2 farkla **aynı** kriter |
| T3 | `|R_vir − 1| < 0.10` | **`Q > 10`** | `PRE_EXISTING_CODE_CONVENTION` (korundu) | kimlik **tam**; kodun kendi eşiği 0.2 (⇒ Q>5), ön-kayıt 2× daha sıkı |
| T4 | tolerans kararlılığı | — | `NUMERICAL_RESOLUTION` (korundu) | sıfır-tohumda **boş** |
| T5 | ızgara kararlılığı | — | `NUMERICAL_RESOLUTION` (korundu) | sıfır-tohumda **boş** |
| T6 | pompa sınırı ↔ eşik | — | **`UNRESOLVED` (korundu)** | türetildi ama **karar eşiği değil** |
| T7 | karar kuralı | — | `DESIGN_DECISION` (korundu) | tek ulaşılabilir dal: `NOT_FOUND` |

---

## §2 Eşik eşik denetim

### T1 — quartic enerji baskınlığı `q > 2.0`

- **Matematiksel tanım:** `Q ≡ λ_ψ⟨ψ⁴⟩/⟨|m_eff²|ψ²⟩ > 2`, yarım-çevrim ortalamalarıyla.
- **Boyut:** boyutsuz.
- **Analitik gerekçe:** `Q = 2⟨V4⟩/⟨|V2|⟩` (kodun kendi yorumu, `classify_outcome`), yani `Q>2 ⟺ ⟨V4⟩>⟨|V2|⟩`.
- **Geçerlilik aralığı:** yalnızca kırık fazda (`ψ_min>0`). `Φ→Φ_c` iken `ψ_min→0` ve **`Q→∞`**: kriter,
  eşiğe yakınlıkla **bedava** sağlanabilir.
- **Hata sınırı:** tanım gereği yok; ölçüm hatası yarım-çevrim örnekleme hatası `O(1/n)`.
- **Kodla ilişki:** `compute_quartic_dominance`; `classify_outcome` `0.5·Q > 1.0` kullanır (aynı ifade).
- **Fiziksel yorum sınırı:** `λ_ψ` **tamamen sadeleştiği** için T1 kuplajın büyüklüğü hakkında **hiçbir şey
  söylemez**; ölçtüğü şey genliğin o anki kuyuya oranıdır.
- **O4 bulgusu:** aynı "2.0" sayısı `ptum_gate7_nogo_audit`'te diğer normalizasyonla kullanılıyor
  (`q_gate7 = Q/2` ⇒ `q_gate7>2` ⟺ `Q>4`). **İki dosya, aynı sayı, 2 kat farklı kriter.**

### T2 — radyasyon-benzeri durum denklemi `|w_exc − 1/3| < 0.05`

- **Tanım:** `w_exc = p_exc/ρ_exc`, minimumdan çıkarılmış potansiyelle, kuyruk ortalaması.
- **Boyut:** boyutsuz.
- **Analitik gerekçe:** virial bağıntısı `⟨ψ̇²⟩ = 2⟨V2⟩+4⟨V4⟩` ile `w = 1/(3 − 4/Q)` (D12). `Q→∞` ⇒ `1/3`;
  `Q=2` ⇒ `w=1`.
- **Geçerlilik aralığı:** virial rejim, yani `|d ln m_eff²/dt| ≪ ω` (adyabatik izleme). Büyük genlikli
  satırlarda **bozulur**.
- **Hata sınırı:** yayımlanmış quartic satır `w = 0.3736`, kimliğin verdiği `0.3810` ⇒ **%2 sistematik**
  (hareketli minimumdan). 0.05 bandının içinde ama küçük değil.
- **Kodla ilişki:** `classify_outcome` aynı `0.05`'i kullanır — **uyumlu**.
- **Fiziksel yorum sınırı:** `Φ_c` yakınında alan **neredeyse kütlesizdir**; `w → 1/3` çünkü kütle
  sıfırlanıyor, çünkü "quartic akışkan" var olduğu için değil.
- **O4 bulgusu:** T2, `Q > 10.222`'ye **cebirsel olarak denk**; bağımsız bir kriter değil.

### T3 — quartic virial `|R_vir − 1| < 0.10`

- **Tanım:** `R_vir = ⟨K⟩/(2⟨V4⟩) = ⟨ψ̇²⟩/(λ_ψ⟨ψ⁴⟩)`.
- **Boyut:** boyutsuz.
- **Analitik gerekçe:** `R = 1 − 1/Q` **tam kimlik** (D11).
- **Geçerlilik aralığı:** T2 ile aynı virial rejim.
- **Hata sınırı:** kimlik, yayımlanmış satır ölçümlerini **9.3×10⁻⁵** mutlak hatayla yeniden üretir; sistematik
  yine hareketli minimumdan.
- **Kodla ilişki:** `classify_outcome` **`|virial−1| < 0.2`** kullanır (⇒ `Q>5`). Ön-kayıt `0.10` ⇒ **kodun
  iki katı sıkı**. Uyumsuzluk kayda geçti; eşik değiştirilmedi.
- **Fiziksel yorum sınırı:** `Q→∞` için `R→1`; kriter genliği **yukarıdan sınırlamaz**.
- **O4 bulgusu (tuning uyarısı):** yayımlanmış tek pozitif satır `Q = 10.651` ⇒ `1/Q = 0.09389`, eşik `0.10`
  ⇒ **marj 6.1×10⁻³**. En sıkı ön-kayıtlı kriter, bilinen tek pozitiflerin özelliğine %6 mesafede.

### T4 — tolerans kararlılığı (`rtol` 1e-10 ↔ 1e-11)

- **Tanım:** sınıflandırma, çözücü toleransı değişince değişmemeli. **Boyut:** yok.
- **Gerekçe:** toleransa bağlı sınıflandırma fiziğin değil çözücünün özelliğidir.
- **Geçerlilik:** en az bir ölçülebilir yarım-çevrim gerektirir. **Sıfır-tohum kolunda hiç yoktur** ⇒ T4
  orada **boş** (NaN her toleransa duyarsızdır — test "geçer" ama hiçbir şey test etmez).
- **Kodla ilişki:** `run_simulation(rtol, atol)`.

### T5 — çıktı ızgarası kararlılığı (1001 … 16001)

- **Tanım:** sınıflandırma, çıktı ızgarası incelince değişmemeli.
- **Gerekçe:** yarım-çevrim ortalamaları çıktı örnekleri üzerinden karedratürdür.
- **Geçerlilik:** T4 ile aynı; sıfır-tohumda boş.
- **Kodla ilişki:** `n_points` merdiveni.

### T6 — analitik pompa sınırı ↔ eşik (**durum: `UNRESOLVED`, korundu**)

- **Tanım:** `G` (analitik sınır) ile `ln(ψ_hedef/ψ_seed)` (gereken üs) karşılaştırması.
- **Boyut:** her iki taraf e-kat (boyutsuz).
- **Analitik gerekçe:** `G = ∫λ dt ≤ λ_maxT`, `λ = ½(−3H+√(9H²+4m_eff²))` (D6–D7). Sınır **kesin bir
  eşitsizliktir**.
- **Geçerlilik:** eşitsizlik her yerde geçerli; ayırt ediciliği **yok**.
- **Hata sınırı:** sınır için yok. `H/2π` tabanı bir **tahmindir**, `O(1)` belirsizlik taşır ve öyle
  etiketlendi.
- **Kodla ilişki:** hiçbir kod bu eşiği uygulamıyor; ön-kayıt onu "boş ızgarayı FALSIFIED saymanın önkoşulu"
  olarak adlandırıyor.
- **Fiziksel yorum sınırı:** ızgarada marj **≥ 39 e-kat**; pompa hacmin hiçbir noktasında belirleyici değil.
- **O4 bulgusu:** T6 artık **türetilmiş** bir niceliktir, ama **karar eşiği değildir**: `FALSIFIED` ile
  `NOT_FOUND`'u asla ayıramaz. İçeriği "pompa ayırt edici değildir" — bu bir **sonuç**, eşik değil.
  Durumu `UNRESOLVED` bırakıldı (değiştirme yetkisi yok); neden işlemediği burada yazılı.

### T7 — karar kuralı

- **Tanım:** H1 SUPPORTED ⟺ en az bir sıfır-tohum noktası T1–T5'i iki integratörde ve iki merdivende geçer;
  aksi halde NOT_FOUND, ya da T6 eşiğin altındaysa FALSIFIED.
- **Geçerlilik:** `SUPPORTED` dalı **sıfır-tohum teoremiyle dışlanmış** (S1); `FALSIFIED` dalı **T6 marjı
  nedeniyle ulaşılamaz** (S3). Geriye `NOT_FOUND` kalır.
- **O4 bulgusu:** tek ulaşılabilir dallı bir kural **karar veremez**. Donmuş olduğu için değiştirilmedi;
  öneri R-1.

---

## §3 Kesişen bulgular

1. **Üç kriter = tek kriter.** `R = 1−1/Q`, `w = 1/(3−4/Q)` ⇒ T3 ⟺ Q>10, T2 ⟺ Q>10.22, T1 ⟺ Q>2.
   T1 zayıf bir koruma; bağlayıcı olan `Q ≳ 10`.
2. **`λ_ψ` kriterlerden sadeleşiyor.** Üç kriterin hiçbiri `λ_ψ`'ye duyarlı değil ⇒ ızgaranın `λ_ψ`
   ekseni bu kriterler açısından **ölçülemeyen** bir eksendir (yalnızca `ψ_min` üzerinden dolaylı etki).
3. **Sıfır-tohum teoremi** T7'nin SUPPORTED dalını, **T6 marjı** FALSIFIED dalını kaldırıyor.
4. **Tuning uyarısı:** T3 bandı bilinen tek pozitifin %6'sında. Bu, "eşikler önceden ilan edildi" savunmasını
   zayıflatmaz (ilan edilmişlerdir) ama "eşikler bağımsız bir tahmin" iddiasını zayıflatır.

---

## §4 Ayrı öneriler (uygulanmadı — gelecek sürüm 1.1 için)

| # | Öneri | Neden |
|---|---|---|
| **R-1** | Karar kuralını **var olan** bir nicelik üzerine yaz: örn. "`Q>10` için gereken tohum, hacmin tamamında de Sitter tabanının 10 katını aşıyor" — yanlışlanabilir bir ifade | T7 şu hâliyle tautoloji |
| **R-2** | Sıfır-tohum birincil kolunu, ilan edilmiş bir **tohum tabanı** kolu ile değiştir (geçiş anında `ψ_seed = H/2π`), ya da sıfır-tohum kolunu **açıkça** `ptum_task1_scan`'in zaten adlandırdığı gibi *invariant control* olarak tut | 90 satır şu hâliyle özdeşlik testi |
| **R-3** | T1–T3'ü tek bir `Q` kriteri + gerçekten bağımsız bir **enerjetik** kriter (`|V_min|/ρ_Φ`) olarak yeniden yaz | üç kriter tek kriter |
| **R-4** | `t_max`'ı birkaç `1/m_Φ`'ya çıkar; "yerleşmiş" durum iddiası için gerekli | pencere 5.9×10⁻⁶ … 1853 Φ periyodu |
| **R-5** | Belgelerde `q`'nun hangi normalizasyonu (`Q` mi `Q/2` mi) kastedildiğini her yerde yaz | iki dosya, iki kriter |

**Bu öneriler P01'i değiştirmez:** P01 v1.0 donmuştur ve ancak **yeni bir sürüm** (1.1) ile değişebilir;
değişiklik koşumdan **önce** commit edilmek zorundadır (ön-kayıt §16).
