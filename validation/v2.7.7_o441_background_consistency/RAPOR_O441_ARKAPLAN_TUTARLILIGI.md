# O4.4.1 — Arka Plan Tutarlılığı ve Sınır Mutabakatı Denetimi

**Durdurucu problem.** O4.4'ün kaynak denklem envanteri `Ḣ = −Φ̇²/(2M_Pl²)` yazıyor; O4.4'ün A denetimi
ise `−(3/2)Ḣ = (3/4)(Φ̇²+ψ̇²)/M_Pl²` kullanıyor. Bu ikisi **aynı modelde aynı anda doğru olamaz**. O4.4'ün
sonuçları, bu kapsam boşluğu kapatılmadan **nihai kabul edilemez**.

**Araştırma sorusu.** PTUM'un kanonik arka plan denklemleri gerçekte hangi modeli tanımlıyor; O4.4'ün
kullandığı denklemler bu modelle tutarlı mı; tutarsızlık hangi sonuçları etkiliyor; doğrusal büyüme nerede
biter?

**Başarı ölçütü.** Olumlu bir sonuç bulmak değil: **model kapsamını ve matematiksel sınırları sabitlemek.**
Bu paket yeni bir fiziksel sonuç, yeni bir büyüme kanıtı veya yeni bir kapı başarısı **ilan etmez**.

| | |
|---|---|
| Paket | `validation/v2.7.7_o441_background_consistency/` (11. doğrulama dizini) |
| Modül | `code/ptum_o441_background.py` (tek dosya, `numpy`/`scipy`/`sympy`) |
| Çalışma süresi | ~60 s (tek komut, `exit 0`) |
| Yapıtlar | 11 JSON + 8 Markdown + 1 modül + manifest (`SHA256_MANIFEST_O441.json`) |
| Bağımsızlık | O4–O4.4 kodundan **hiçbir import yok**; `ptum_task1_simulation.py` import **edilmez**, yalnızca AST ile satır aralığı/hash okunur |
| Denetlenen | O4.4 paketi, commit `9c00136` (salt-okunur) |
| Değişmezler | Gate 5 `NOT MET`, Gate 6 `NOT MET`, Gate 8 `PARTIAL`, Gate 9 `NOT MET`; Stage-5 `CLOSED`; P01 `NOT STARTED`; v1.0 ön-kayıt hash'i korunur |

**Kaynak doğrulaması.** `ptum_task1_simulation.py` sha256 `c957bbe5…9974a9` ve P01 v1.0 ön-kaydı
sha256 `e384e6f1…f375d` bu çalışmanın başında ve her koşuda yeniden doğrulanır (`O441_FROZEN_INPUTS.json`).
O4.4'ün beş JSON'u `raw/o44_readonly_input/` altına **kopyalanır**, kaynağıyla bit-bit aynı olduğu
doğrulanır (`O441_INVARIANCE.json → read_only_inputs_unmodified`). O4.4 paketi **değiştirilmedi**.

---

## 0. Altı doğrudan cevap

### (1) O4.4'ün arka plan denklemleri kanonik PTUM ile tutarlı mı?

**Kısmen — ve tutarsızlık sayısal değil, kapsam(tır).** [`CONDITIONALLY_SUPPORTED`]

Kanonik model **A dalıdır**: ψ dinamik bir arka plan alanıdır (`background_equations` L323–344,
`rho_total` L211–214, P01 `model.fields/friedmann/equations`). O4.4'ün **sayıalları** ise kanonik modelin
`ψ=0` dilimi olan **B dalını** kullanır (`O44_A_DAMPING.json → assumptions.background`), **iddia metni** ise
A dalını (`→ symbolic_damping_removal.sign_table`). B, A'nın bir dilimidir: dilim üzerinde A'nın
denklemleriyle çelişmez, ama dilim dışına taşınamaz. O4.4 bu etiketi yazmadı.

### (2) Hangi sonuçlar etkilenir?

**Sayısal olan hiçbiri.** [`MATHEMATICALLY_PROVEN`]

İki dal arasındaki tek fark `Ω²_A − Ω²_B = (3/4)ψ̇²/M_Pl² ≥ 0`'dır ve bu düzeltme, doğrusal tavan
noktasında 8 büyüme satırında `r_Ω ≤ 5.2e-36`, `β_ρ ≤ 5.6e-34` mertebesindedir — yani **hiç**. Malzemeli
olduğu tek yer, zaten `|V_min| ≥ ρ_Φ` nedeniyle geçersiz olan satırlardır (`r_Ω ≤ 3.3e-4`, `β ≥ 1`).
Etkilenen şey **iddia kapsamıdır** (O44-2, O44-9) ve iki **metin hatasıdır** (O44-6, O44-3 parantezi).

### (3) Sekiz `RESOLVED_GROWTH` satırından kaçı kalır?

**8/8.** [`NUMERICALLY_REPRODUCED`]

Bağımsız yeniden türetimde Sturm alt sınırları 58.00 / 58.00 / 15.07 / 15.07 / 15.07 / 31.06 / 31.06 / 31.06;
gereksinimler 0.991–4.445. Sıkı üst sınırlar O4.4 ile %0.03 içinde (136.95 vs 136.99 vb.). **Hiçbir büyüme
hükmü değişmedi.**

### (4) 21 satırdan hangileri fiziksel olarak yorumlanabilir?

**8 satır doğrudan, 1 satır koşullu, 12 satır yorumlanamaz.** [`NUMERICALLY_REPRODUCED`]

Satır 20 **kriter-duyarlıdır**: O4.4'ün tohum-referanslı derinlik kriteriyle `RESOLVED_NO_GROWTH`, tam
derinlik kriteriyle `INVALID_BACKGROUND` (oran 2525.3 = (1−0.99²)⁻²). Her iki hâlde de büyüme iddiası
kurulmaz. 12 geçersiz satırın 7'si tohum < kuantum tabanı `H/2π`, 5'i `|V_min| ≥ ρ_Φ`.
**Geçersiz ≠ büyüme yok:** geçersizlik, büyümenin *yokluğunu* değil o arka planın *sürdürülemezliğini* söyler.

### (5) Doğrusal büyüme nerede doğrusal olmayan fiziğe devreder?

**`|ψ| = ψ_min = √(|m²|/λ)` noktasında.** [`MATHEMATICALLY_PROVEN`]

Orada katsayı oranı `λψ²/|m²|` tam **1**, enerji oranı `¼λψ⁴/(½m²ψ²)` tam **1/2**'dir (enerjiler
`√2·ψ_min`'da eşitlenir — iki kriter karıştırılmamalıdır). P01 normalizasyonunda tavana kadar
`G_nl = 1.9585` e-kat vardır ve tabandan toplam `req + G_nl`'dir. 8 satırda sıkı alt sınır `req + G_nl`'i
aşar: **doğrusal aşama tavana kadar yeterlidir**; tavandan sonrası kanıtlanmamış doğrusal olmayan fiziktir.

### (6) Hangi O4.4 iddiaları korunur / koşullu / geri çekilir?

**11 korunur, 4 kapsamı düzeltilerek korunur, 1 geri çekilir.** [`ANALYTICALLY_DERIVED`]

Geri çekilen **O44-6**'nın metnidir: `m² > 0` için noktasal infimum `−3H/2` değil **0**'dır
(`k₀ = √(m²)`); O4.4'ün kendi JSON'u (`stable_branch_gives_zero: true`) doğru değeri kaydetmiştir, metin
yanlıştır — ve hata **iyimser yöndedir** (kanıtlanmamış bir sönüm iddiası olurdu). Sayısal üst sınır
`k₀` ızgarasında minimum alınarak hesaplandığı için **etkilenmemiştir** (`G_upper > 0`).

---

## 1. Yönetici özet

O4.4'ün çelişkisi **çözüldü** ve çözüm, çelişkinin iki tarafını da *meşru* kılan bir ayrımdır:

| | A dalı — tam iki alan | B dalı — `ψ=0` dilimi |
|---|---|---|
| ρ | `ρ_φ + ρ_ψ` | `ρ_φ` |
| `Ḣ` | `−(Φ̇²+ψ̇²)/(2M²)` | `−Φ̇²/(2M²)` |
| `−(3/2)Ḣ` | `+(3/4)(Φ̇²+ψ̇²)/M²` | `+(3/4)Φ̇²/M²` |
| `Ω²` | `m_eff² − (9/4)H² + (3/4)(Φ̇²+ψ̇²)/M²` | `m_eff² − (9/4)H² + (3/4)Φ̇²/M²` |
| Kanonik mi? | **Evet** | Evet, ama yalnızca dilim olarak |
| O4.4 sayıalları | hayır | **evet** |
| O4.4 iddia metni | **evet** | hayır |

Kritik nokta: **`Ω²_A ≥ Ω²_B`**, yani A dalı tachyonu *zayıflatır*. Buna rağmen 8 büyüme satırında
düzeltme `1e-34` mertebesindedir, çünkü `ψ̇²/M_Pl² ≪ |Ω²|` ve `ρ_ψ/ρ_φ ≪ 1` linear rejimde tanım gereği
sağlanır. Sonuç: **O4.4'ün sayısal tablosu ayakta kalır; iddialarının etiketlenmesi kalkmaz.**

İkinci bağımsız bulgu (§3): tachyon nötrleşme eşiği `|m| ≲ 1.5H` **evrensel değildir**. Tam koşul
`m² ≤ (9/4)H²(1−(2/3)ε_H)`'dir ve PTUM'da `ε_H = (3/2)Φ̇²/ρ ∈ [0,3]`, medyan ≈ 1.5'tir. Dolayısıyla
gerçek eşik `1.5H`'den **küçüktür** (satır bazında 0.45–0.75 katı) ve `ε_H > 3/2` olan anlarda hiçbir `m²`
tachyonik `Ω²` vermez. `1.5H` yalnızca **yeterli koşul** olarak okunabilir.

Üçüncü bulgu (§7): `−0.394` enerji oranı **bağımsız olarak yeniden üretilemedi** (bu pakette `+0.0485`).
Nedeni yapısaldır: `Q = ½(dm²/dt)ψ²` işaretini `sign(Φ) = −sign(Φ̇)` olduğunda değiştirir; O4.4'ün kendi
kaydı bunu doğrular (`Q_positive_fraction`: tam pencerede 0.4498, defter penceresinde 0.0). Oran pencere
dilimine göre `−6.8 … +0.05` arasında salınır ve **fiziksel bir büyüklük olarak raporlanamaz**. Tam satır
penceresinde ise net transfer/sönüm oranı büyüme satırlarında **≤ 0.015**'tir: zamana bağlı kütle kanalı
Hubble sönümüne göre ihmal edilebilir.

---

## 2. Kaynak denklem matrisi (özet)

Ayrıntı ve satır aralıkları/hash'ler: **`KAYNAK_DENKLEM_MATRISI_O441.md`** ve `O441_SOURCE_MATRIX.json`.

| Soru | Cevap | Kanıt |
|---|---|---|
| Q1 ψ dinamik mi? | **Evet** | `background_equations` L323–344; P01 `model.equations` |
| Q2 H'a geri tepki var mı? | **Evet** | `rho_total` L211–214 = φ+ψ+other; P01 `model.friedmann` |
| Q3 `Ḣ` nedir? | A: `−(Φ̇²+ψ̇²)/2M²`; B: `−Φ̇²/2M²` | `ρ+p = Φ̇²+ψ̇²` (potansiyeller iptal) |
| Q4 O4.4 sayıalları hangi dal? | **B** | `O44_A_DAMPING.json → assumptions.background` |
| Q5 O4.4 iddia metni hangi dal? | **A** | `O44_A_DAMPING.json → sign_table` |

**Konvansiyon uyarısı.** Bu paket `veff_phi` (L178–186) kod konvansiyonunu kullanır:
`V = V0(1−e^{−λ_φ(Φ/M)²})`. P01 **metni** `V0(1−e^{−λΦ²/(2M²)})` yazar. Fark O4.3/E2 olarak
**UNRESOLVED** durumdadır; bu paket onu **retro-düzeltmez**, yalnızca hangi konvansiyonun kullanıldığını
yazar. (Bu, `V_c` ve dolayısıyla `H_pot`, `q_floor`, `req` üzerinde √2'lik bir fark demektir; O4.4 de kod
konvansiyonunu kullanmıştır, dolayısıyla karşılaştırma elmayla elmadır.)

---

## 3. İki model dalı ve tachyon eşiği

Ayrıntı: **`MODEL_DALLARI_O441.md`**, `O441_BRANCHES.json`.

1. **Dönüşüm yeniden türetildi** (sembolik, artık sıfır, ileri ve geri):
   `ψ'' + 3Hψ' + m²ψ = a^{−3/2}(χ'' + Ω²χ)`, `ψ = a^{−3/2}χ`.
2. **`Ḣ` yerine koyma dal başına**: `Ω²_A − Ω²_B = (3/4)ψ̇²/M²` **tam olarak** doğrulandı.
3. **İşaretler**: `−(9/4)H² ≤ 0` her zaman; `−(3/2)Ḣ ≥ 0` **her iki dalda** ⇒ O44-2'nin özü
   ("sönüm tek işaretli düzeltme değildir") korunur; yalnızca ifade dal etiketlenmelidir.
4. **Tam eşik**: `Ω² ≤ 0 ⟺ m² ≤ (9/4)H²(1−(2/3)ε_H)`, `ε_H = −Ḣ/H² ∈ [0,3]` (B dalında
   `ε_H = (3/2)Φ̇²/ρ`, maksimumu tam 3 — sayısal olarak doğrulandı).
   * `|m| ≤ 1.5H` ⇔ `ε_H = 0` (de Sitter) — **evrensel değil, yeterli koşul**.
   * `ε_H > 3/2` ⇒ `−(9/4)H²−(3/2)Ḣ > 0` ⇒ **hiçbir** `m²` için tachyonik `Ω²` yok (kinetik egemenlik
     büyümeyi bastırır). PTUM'da pencerenin ~%50'sinde `ε_H > 1.5`.
5. **Dal duyarlılığı** (tavanda): 8 büyüme satırında `r_Ω ≤ 5.2e-36`, `β_ρ ≤ 5.6e-34` → **DUYARSIZ**;
   `(1e55,1e15)` ve `(1e58,1e15)` geometrilerinde `r_Ω ≈ 3.2e-4` → **MARJİNAL** (ve o satırlar zaten
   geçersiz).

---

## 4. Grönwall / log-norm denetimi

Ayrıntı: **`GRONWALL_DENETIMI_O441.md`**, `O441_GRONWALL.json`.

| Öğe | Değer |
|---|---|
| Durum vektörü | `v = (κ₀ψ, ψ̇)`, `κ₀ > 0` sabit |
| Norm | `‖v‖_W = √(κ₀²ψ² + ψ̇²)` (ağırlıklı pozitif Öklid normu) |
| Matris | `A_w = D A D⁻¹ = [[0, κ₀], [−m²/κ₀, −3H]]` |
| Simetrik parça | `[[0, (κ₀²−m²)/(2κ₀)], [(κ₀²−m²)/(2κ₀), −3H]]` |
| Log-norm | `μ(κ₀,t) = λ_max(S) = −3H/2 + ½√(9H² + (κ₀ − m²/κ₀)²)` **sembolik doğrulandı** |
| Sınır | `‖v(t)‖_W ≤ ‖v(0)‖_W exp(∫μ dt)` — her **sabit** `κ₀ > 0` için |
| γ | `γ(H,\|m²\|) = ½√(9H²+4\|m²\|) − 3H/2` |
| Noktasal infimum | `m²<0`: **γ** (sembolik doğrulandı); `m²>0`: **0** (`κ₀=√(m²)`) |
| İntegral versiyonu | `inf_{κ₀ sabit} ∫μ dt ≥ ∫γ dt`; eşitlik **yalnızca** sabit katsayılarda |

**Kapsam beyanı (iddia edilmeyen şeyler):** (i) norm seçimine bağlıdır — başka bir norm başka bir `μ`
verir; (ii) `κ₀` **sabit** tutulur, zamana bağlı `κ₀` normu değiştirir ve `W`'ye ek terim getirir;
(iii) katsayı sınıfı keyfi sürekli `H>0`, `m²` (PTUM'a özgü değil); (iv) "infimum tam olarak γ'dır" ifadesi
yalnızca **noktasal** olarak kanıtlanmıştır, integral biçimde değil — bu yüzden "nihai optimal" bir iddia
kurulmaz; (v) üst sınır ile gerçekleşen büyüme oranı ayrı şeylerdir.

**Bağımsız doğrulamalar:** 40 rastgele `(H(t), m²(t))` için sınır **hiç ihlal edilmedi** (en kötü marj
`1.000014`); sabit katsayıda ölçülen oran `0.9058688458` ile `γ = 0.9058688457` arasındaki göreli fark
**3.2e-11** → noktasal infimum gerçekten keskin; `m²>0` için optimumda `μ = 0.000e+00` (**O44-6 düzeltmesi**).

---

## 5. Yirmi bir satırın eski/yeni karşılaştırması

Tam tablo: **`SATIR_KARSILASTIRMASI_O441.md`**; makine-okunur: `O441_ROWS.json`.

| Hüküm | O4.4 | O4.4.1 | Fark |
|---|---|---|---|
| `RESOLVED_GROWTH` | 8 | **8** | — |
| `RESOLVED_NO_GROWTH` | 1 | 0 | satır 20 |
| `INVALID_BACKGROUND` | 12 | **13** | satır 20 |
| `CONDITIONALLY_RESOLVED` / `UNRESOLVED` | 0 / 0 | 0 / 0 | — |

Değişen tek hüküm **satır 20**'dir ve nedeni kriter tanımıdır (tohum-referanslı derinlik vs tam derinlik).
Karar **her iki hâlde de "büyüme iddiası kurulmaz"** olduğu için fiziksel sonuç değişmez.

---

## 6. Doğrusal olmayan tavan

Ayrıntı: **`DOGRUSAL_OLMAYAN_SINIR_O441.md`**, `O441_NONLINEAR.json`.

* Sembolik: `ψ_min = √(m²/λ)` (tek sıfırdan farklı durağan nokta), `λψ_min²/m² = 1`,
  `¼λψ_min⁴/(½m²ψ_min²) = 1/2`, enerjiler `√2·ψ_min`'da eşit.
* `G_nl = ln(ψ_min/ψ₀)`: P01 (`ψ₀/ψ_min = 0.1411`) için **1.9585**; `0.25 → 1.386`, `0.5 → 0.693`, `1 → 0`.
  ⇒ `G_nl` **tohum normalizasyonuna bağlıdır**, satırdan bağımsızdır (ψ_min ve ψ₀ aynı `|m²|` ile ölçeklenir).
* O4.2/O4.3 gereksinimi `ln(ψ₀/floor)`'dur; ψ₁'e toplam `req + G_nl`'dir. **İki bacak ayrı raporlanmalıdır.**
* 8 satırda `G_lower ≥ req + G_nl` (marjlar 13.1–56.0): doğrusal aşama **tavana kadar yeter**.
  Bu, "ψ_min ötesinde fiziksel büyüme" **değildir**.

---

## 7. Enerji aktarımı

Ayrıntı: **`ENERJI_AKTARIMI_O441.md`**, `O441_ENERGY.json`.

* Sembolik (EOM uygulanmış): `dE_ψ/dt = −3Hψ̇² + Q`, `Q = ½(dm_eff²/dt)ψ²`, **tam olarak**;
  kuartik terim (`ψ³ψ̇`) **iptal olur** — O44-3'ün "kuartik tutulursa `−λψ³ψ̇` eklenir" parantezi yanlıştır.
* `Q` işaret konvansiyonu: `Q > 0` ⇒ ψ sektörü kazanır. İnfall'de `Φ>0`, `Φ̇<0` ⇒ `ṁ²<0` ⇒ `Q<0` ⇒
  **ψ kaybeder, Φ kazanır** (etkileşim potansiyeli `ρ_ψ`'ye atfedildiği için).
* `−0.394` **yeniden üretilemedi** (`+0.0485`); oran pencere dilimine göre `−6.8 … +0.05`;
  tohum ölçeğinden bağımsız (`5.5e-11`, analitik olarak da beklenen). ⇒ `CONDITIONALLY_SUPPORTED`,
  **tek başına enerji korunumu kanıtı değil**.
* Tam satır penceresinde net oran **≤ 0.015** ⇒ zamana bağlı kütle kanalı Hubble sönümü yanında ihmal edilebilir.

---

## 8. O4.4 iddialarının kararı

| Karar | Sayı | Maddeler |
|---|---|---|
| `KEPT` | 11 | O44-1, O44-4, O44-5, O44-7, O44-8, O44-10, O44-11, O44-12, O44-13, O44-15, O44-16 |
| `KEPT_WITH_CORRECTED_SCOPE` | 4 | O44-2 (dal etiketi), O44-3 (kuartik parantezi), O44-9 (dal etiketi), O44-14 (katsayı/enerji ayrımı + `G_nl` bağımlılığı) |
| `RETRACTED` | 1 | **O44-6** — `m²>0` için infimum `0`'dır, `−3H/2` değil |

Bu paketin kendi iddiaları (`O441_CLAIMS.json`, 18 madde):
9 `MATHEMATICALLY_PROVEN`, 2 `ANALYTICALLY_DERIVED`, 3 `NUMERICALLY_REPRODUCED`,
2 `CONDITIONALLY_SUPPORTED`, 1 `RETRACTED` (O441-7 = O44-6'nın geri çekilmesi), 1 `UNRESOLVED` (O441-16).

---

# Zorunlu kapanış bölümleri

## Tamamlananlar

1. Kanonik arka plan denklemleri **dosya/fonksiyon/satır aralığı/hash** ile envanterlendi (Q1–Q5).
2. İki yorum **ayrı model dalları** olarak yazıldı; hiçbir yerde birleştirilmedi.
3. `ψ = a^{−3/2}χ ⇒ χ'' + (m² − (3/2)Ḣ − (9/4)H²)χ = 0` **her dal için ayrı** yeniden türetildi;
   `−9H²/4` işareti, `−3Ḣ/2` işareti, `m_eff²` ile toplam `Ω²` arasındaki fark ve tachyon koşulunun
   dayandığı **ek varsayımlar** (ε_H) ayrı ayrı raporlandı.
4. Grönwall/log-norm makinesi bağımsız denetlendi: durum vektörü, norm, `κ₀`, `μ`, `γ` açık yazıldı;
   noktasal infimumun **tam olarak γ** olduğu sembolik + sayısal doğrulandı; kapsamı (norm, sabit `κ₀`,
   katsayı sınıfı, optimizasyon) beyan edildi; "nihai optimal" iddiası kurulmadı.
5. 21 satır düzeltilmiş arka planla yeniden değerlendirildi; eski/yeni değerler **yan yana** verildi;
   12 `INVALID_BACKGROUND` satırının fiziksel varsayımı tek tek açıklandı.
6. `|ψ| < √(|m²|/λ)` bağımsız türetildi; `G_nl = 1.96`'nın neye bağlı olduğu (tohum genliği, zaman
   penceresi, satır, alan normalizasyonu) tablolandı; "doğrusal büyüme kanıtlandı" ile "doğrusal
   yaklaşımın geçerlilik sınırı" ayrıldı.
7. Enerji aktarımı Hubble sönümü / zamana bağlı kütle olarak ayrıldı; `Q` işaret konvansiyonu ve hangi
   sektörün kaybettiği türetildi; `−0.394` bağımsız olarak **sınandı ve üretilemedi**, sonucu dürüstçe yazıldı.

## Kalanlar

1. **A dalının tam iki-alanlı entegrasyonu yapılmadı** (salt-okunur denetim; yeni simülasyon kampanyası yok).
   Dal duyarlılığı bu yüzden *analitik oran* (`r_Ω`, `β_ρ`) üzerinden ölçüldü, tam yeniden koşu ile değil.
2. **ψ_min sonrası doğrusal olmayan evrim** (waterfall tamamlanması, kuvartik salınım, `q`, `w`) kapsam dışı.
3. `−0.394`'ün neden bu uygulamada `+0.0485` çıktığı **tam olarak** kapatılmadı; yapısal neden (işaret
   değiştiren pay) gösterildi ve O4.4'ün kendi `Q_positive_fraction` sayılarıyla desteklendi.
4. Metin/kod potansiyel farkı (O4.3/E2) hâlâ açık; bu paket kod konvansiyonunu kullanır ve farkı belgeler.

## O4.4'e göre düzeltilen sonuçlar

| # | O4.4 | O4.4.1 | Etki |
|---|---|---|---|
| 1 | `−(3/2)Ḣ = (3/4)(Φ̇²+ψ̇²)/M²` **evrensel** iddia | yalnızca **A dalında**; O4.4 sayıalları B'de | kapsam, sayı yok |
| 2 | `Ḣ = −Φ̇²/(2M²)` "tam olarak" | B diliminde doğru, kanonik modelde eksik (`−ψ̇²` terimi) | kapsam |
| 3 | `m²>0` için infimum `−3H/2` | **0** | geri çekildi (metin) |
| 4 | "kuartik tutulursa `−λψ³ψ̇` eklenir" | EOM ile **tam iptal**, ek terim yok | metin |
| 5 | geri tepki kriteri `\|μ_sq\|²/(4λ)` | `\|V_min\| = m_ψ⁴/(4λ)`; fark **2525.3** kat | satır 20 |
| 6 | `m_ψ < 1.5H ⇒ büyüme yok` | `m² ≤ (9/4)H²(1−(2/3)ε_H)`; `1.5H` yeterli koşul | kapsam |

## Çözülen unresolved satırlar

Bu pakette **hiçbir satır "unresolved"dan çözülmedi** ve **hiçbir satır çözülmüş sayılmadı**. O4.4'ün
`UNRESOLVED` kategorisi zaten boştu; O4.4.1 yeni bir satır kapatmaz. Satır 20'nin durumu *netleştirildi*
(kriter-duyarlı), *çözülmedi*.

## Hâlâ unresolved satırlar

1. O4.3/E2: P01 metni ile kod potansiyeli arasındaki √2 farkı (bu paket kod konvansiyonunu kullanır).
2. Φ_c = ε_H = 1 uç noktası (O4.3/E1).
3. ψ_min sonrası doğrusal olmayan rejim (O441-16).
4. A dalının tam entegrasyonu.

## Geçersiz arka planlar

12 satır geçersiz; iki ayrı fiziksel varsayım çiğneniyor:

| Neden | Satırlar | Çiğnenen varsayım |
|---|---|---|
| `seed_below_quantum_floor` (7) | 2, 3, 4, 5, 9, 10, 11 | "tohum klasik bir alan olarak verilebilir": `ψ₀ < H/2π`; bu durumda klasik homojen alan tanımı geçersizdir |
| `\|V_min\| ≥ ρ_Φ` (5) | 15, 16, 17, 18, 19 | "ψ, Φ arka planını bozmaz": ψ sektörünün enerjisi Φ sektörünü aşar; `H² > 0` korunamaz |
| kriter-duyarlı (1) | 20 | tam derinlikte `\|V_min\|/ρ_Φ = 1298`, tohum-referanslı derinlikte `0.514` |

**Geçersiz ≠ büyüme yok.** Geçersizlik, o satırdaki *arka planın* kullanılamayacağını söyler; büyümenin
olmadığını **söylemez**. Bu satırlara "bastırılmış" demek de yanlış olur.

## Fiziksel enerji aktarımına ilişkin sonuç

**Kanıtlanmış olan:** `dE_ψ/dt = −3Hψ̇² + Q` (tam); in­fall'de `dm_eff²/dt < 0` ⇒ `Q < 0` ⇒ enerji
ψ'den Φ'ye akar. **Kanıtlanmamış olan:** net aktarımın *nicel* büyüklüğü. `E_ψ` tachyonik fazda
işaretsizdir (`m_eff²<0`), bu yüzden "ψ sektörü şu kadar enerji kaybetti" denemez; yalnızca *işaret* beyan
edilebilir. `−0.394` bu beyanı desteklemez — pencere dilimine bağlı bir orandır.

## Matematiksel sınırlar

1. Doğrusal yaklaşım `|ψ| < √(|m²|/λ)` ile sınırlıdır; orada katsayı oranı 1, enerji oranı 1/2'dir.
2. Log-norm üst sınırı **seçilen norma** ve **sabit `κ₀`**ya bağlıdır; "gerçek büyüme oranı" değildir.
3. Noktasal infimum `= γ` kanıtlıdır; integral biçimde eşitlik **yalnızca sabit katsayılarda** geçerlidir.
4. Tachyon eşiği `ε_H`'ye bağlıdır; `1.5H` evrensel değildir, yeterli koşuldur.
5. Wronskian `Ẇ = −3HW`: ikinci bir büyüyen mod yoktur; `G_lower` tek modun alt sınırıdır.
6. Sturm alt sınırı, `Ω² ≤ −κ²` olan **tek bir bitişik aralık** üzerinde kurulur; aralık seçimi sayıyı
   değiştirir (bu paket: en uzun aralık; O4.4: farklı seçim → 58.0 vs 86.0). İkisi de **geçerli alt sınırdır**.

## Açık problemler

1. A dalının tam entegrasyonu ile satır 20'nin ve geçersiz satırların yeniden koşulması.
2. Doğrusal olmayan evre: ψ_min sonrası waterfall tamamlanması, `q`, `w_exc`, virial.
3. `−0.394` yerine **pencere-bağımsız** bir enerji aktarım ölçütü tanımlamak (ör. `∫|Q|`'ya göre normalize).
4. P01 metin/kod potansiyel farkının (√2) resmî kararı — **v1.1 açılmadan** yalnız analitik belgeleme.

## Sonraki araştırma adımı

**Öneri: O4.4.2 — "A dalı iki-alan entegrasyonu ve kriter duyarlılığı".** Gerekçe: bu denetim dal
farkının *doğrusal rejimde* ihmal edilebilir olduğunu gösterdi, ama kriter-duyarlı satır 20 ve geçersiz
satırlar için tam iki-alan koşusu yapılmadı. Adımlar: (i) `background_equations` ile birebir aynı iki-alan
sistemi, ama bağımsız bir uygulamayla; (ii) satır 20 ve 15–19 için yeniden koşu; (iii) geri tepki
kriterinin iki tanımı arasındaki 2525 katlık farkın hangi rejimde karar değiştirdiğinin haritası.
**Bu adım P01 değildir**; P01 başlatılmamıştır, ön-kayıt v1.0 değişmemiştir.

## Mühendislik olgunluğu

**Seviye: yüksek (ölçülebilir, tekrarlanabilir).**

| Ölçüt | Durum |
|---|---|
| Tek komutla tekrar üretim | `python code/ptum_o441_background.py` → ~60 s, `exit 0` |
| Determinizm | rastgelelik yok; tek "rastgele" blok sabit tohumlu (`default_rng(20261225)`) ve yalnızca Grönwall makinesini sınar |
| Yapıt bütünlüğü | tüm paket `SHA256_MANIFEST_O441.json`; kendi kendini yeniden üretir |
| Girdi dondurma | kaynak sha256'ları + ön-kayıt sha256'sı her koşuda doğrulanır |
| Bağımsızlık | O4–O4.4 importları yok (AST ile denetlenir, `PASS`) |
| İki bağımsız sayısal yol | üretici matris (`DOP853`) vs `expm` çarpımı — 21/21 satırda uyum |
| Sınır bütünlüğü | `G_state_norm_W ≤ G_upper` ve `G_seeded ≥ G_lower` her satırda sağlanır |
| Değişmezlikler | `ε_H ≤ 3`, `Ḣ ≤ 0`, iki rota uyumu, tohum ölçek bağımsızlığı, `μ` kapalı formu |

**Eksikler:** tam iki-alan koşusu yok; ~60 s (CI için kabul edilebilir).

## Bilimsel doğrulama olgunluğu

**Seviye: düşük–orta (yalnızca matematiksel iç doğrulama; fiziksel doğrulama yok).**

| Ölçüt | Durum |
|---|---|
| Matematiksel kanıt | 9 `MATHEMATICALLY_PROVEN` (dönüşüm, dal ayrımı, eşik, log-norm, enerji kimliği, tavan) |
| Analitik türetme | 2 `ANALYTICALLY_DERIVED` (doğrusal aşama yeterliliği, geri tepki kriteri farkı) |
| Sayısal yeniden üretim | 3 `NUMERICALLY_REPRODUCED` (21 satır, `G_nl` tablosu, enerji oranı sınaması) |
| Bağımsız veri | **yok** — gözlem, deney veya literatür karşılaştırması kullanılmadı |
| Model varsayımları | B dilimi (tek alan arka plan), homojen, bozunum yok, ψ geri tepkisi yok |
| Gate durumu | Gate 5 `NOT MET`, Gate 6 `NOT MET`, Gate 8 `PARTIAL`, Gate 9 `NOT MET`; Stage-5 `CLOSED` |
| P01 | `NOT STARTED`; ön-kayıtlı eşikler değişmedi |

**Yorum.** O4.4.1 matematiksel olarak sağlamdır ve O4.4'ün kapsam boşluğunu kapatır; fakat **hiçbir yeni
fiziksel kanıt üretmez**. Katkısı negatiftir ve bilinçli olarak negatiftir: bir metin hatasını geri çeker,
iki iddianın kapsamını daraltır, bir satırı kriter-duyarlı olarak işaretler ve bir oranın yeniden
üretilemediğini gösterir. Mühendislik olgunluğu ile bilimsel doğrulama olgunluğu **tek bir yüzdeye
indirgenmemiştir**; ikisi ayrı ve farklı seviyelerdedir.
