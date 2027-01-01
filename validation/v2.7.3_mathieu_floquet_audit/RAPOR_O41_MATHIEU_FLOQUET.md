# O4.1 — Mathieu–Floquet Kararlılık Denetimi ve Pompa Sınırının Bağımsız Kapanışı

**Paket:** `validation/v2.7.3_mathieu_floquet_audit/`
**Kod:** `code/ptum_o41_floquet.py` (tek dosya, 12 JSON üretir)
**Testler:** `tests/test_ptum_o41_floquet.py`
**Denetlenen konu:** `validation/v2.7.2_analytic_pump_bound/` (O4) — **salt-okunur**, hash ile doğrulanmış
**Yeni fizik kampanyası:** YOK. P01 simülasyonu çalıştırılmadı, P01 parametre taraması yapılmadı, hiçbir eşik değiştirilmedi.

Bu belge O4.1'in ana raporudur. Ayrıntılı türetimler yedi dosyaya dağıtılmıştır:

| Dosya | İçerik |
|---|---|
| `LINEER_PERTURBASYON_O41.md` | §2 — ψ=0 çevresinde tam lineer pertürbasyon denklemi |
| `MATHIEU_FLOQUET_O41.md` | §3 — indirgeme, `a`/`q` tanımları, kararlılık haritası, Floquet |
| `G_VE_MARJ_DENETIMI_O41.md` | §4 — `G = λ_max·T`, T'nin birimi, 5 ve 39 e-kat sayıları |
| `P01_KRITER_CEBIRI_O41.md` | §5 — `q`/`Q`, `R_vir`/`w` özdeşlikleri, iç içelik kanıtı |
| `BAGIMSIZ_DOGRULAMA_O41.md` | §6 — altı bağımsız rota, uyuşmazlık listesi |
| `TEST_VE_MANIFEST_O41.md` | test listesi, manifest, yeniden üretim komutları |

---

## 0. Özet

Bu denetimin **beş bulgusu** ve **üç düzeltmesi** vardır. Üç düzeltme, O4'ün *sayılarını* değil, *gerekçelerini* hedef alır; ikisi O4'ün bir sonucunu daraltır.

### Bulgular

1. **ψ = 0 tam çözümdür ve kanıtı sağlamdır.** 14 noktada (Φ/Φ_c = 1.2, 1.0, 0.99, 0.5 × Φ̇ = ±1e26, 0 GeV²) `ψ̈` tam olarak `0.0` döner; Jacobian'ın ψ-bloku tam üçgenseldir. Kanıt, O4'ün işaret argümanından farklı bir rotayla (büyüklük-mertebesi argümanı yerine blok-üçgensellik) yeniden elde edildi. **(`MATHEMATICALLY_PROVEN`)**
2. **Lineer operatör kaynaktan yeniden inşa edildi ve iki bağımsız rotayla doğrulandı.** Sonlu-fark Jacobian'ı `[[0,1],[−m_eff²,−3H]]` bloğunu 1e-6 bağıl doğrulukla verir; kaynağın ψ-satırının tam artık değeri (reconstructed residual) `0.0`'dır (beş nokta, ψ_b ≠ 0 dahil). **(`MATHEMATICALLY_PROVEN`)**
3. **Mathieu indirgemesi geçerlidir, ama `a < 0` "kararsızlık yok" demek değildir — tam tersidir.** 45 ızgara noktasının 45'inde Floquet üssü pozitiftir. Parametrik rezonans mekanizması yoktur: Floquet üssü, sabit-katsayılı tachyon üssünün **0.910–1.000** katıdır, yani modülasyon büyümeyi her zaman *azaltır*, hiçbir zaman artırmaz. **(`NUMERICALLY_SUPPORTED_ONLY` + `DERIVED_WITH_APPROXIMATIONS`)**
4. **`G` sınırı kanıtlıdır, ama "pompa asla bağlayıcı değildir" cümlesi fazla iddialıdır.** Üst sınır `G = λ_max·T ≥ 41.5` her geçerli satırda gerekeni aşar (en dar marj 39.37). Ancak üs, `|m_eff| = m_ψ` olan *son*noktada hesaplanmıştır; koşu `Φ = 0.99Φ_c`'de başlar ve aşırı-sönümlü köşede (`m_ψ/H ≤ 3`) başlangıçtaki üs ile marj **−1.24** olur. O üç satırda pompanın yeterliliği **`UNRESOLVED`**'dır.
5. **P01'in üç kriteri tek bir koşulu ölçer, ama O4'ün sıralaması terstir.** `R = 1 − 1/Q` kesindir ve `|R−1| < 0.10 ⟺ Q > 10`. `w` için O4'ün `w = 1/(3−4/Q)` formülü **kodun kullandığı potansiyel değildir**; kod potansiyeli kuyu dibinden ölçtüğü için `w = (Qy−1)/(3Qy−4y+1)`, `y = ⟨ψ²⟩/ψ_min²`. Yayımlanmış satırlardan çıkan `y ≈ 6.64` ile `w` bandı yalnız `Q > 8.84` ister — yani `w` kriteri `R` kriterinden **zayıftır**, O4'ün dediği gibi güçlü değil. **(`MATHEMATICALLY_PROVEN` + `NUMERICALLY_SUPPORTED_ONLY`)**

### Düzeltmeler (O4'e)

| # | O4 ne dedi | Ölçülen | Sonuç |
|---|---|---|---|
| **C1** | "gereksinim ≤ 5 e-kat, dolayısıyla marj ≥ 39" | gereksinim **0.99–18.26** e-kat | 39.37 marjı doğru, ama iki 39 alakasız; O4'ün 5'i kendi kaba sınırıydı ve ızgarada yanlış |
| **C2** | "pompa asla bağlayıcı değil" | üst sınır için doğru; **3 satırda** gerçekçi alt tahmin marjı negatif (−1.240, −0.492, −0.089) | aşırı-sönümlü köşe `UNRESOLVED` |
| **C3** | `H` yalnız potansiyelden | kodun beyan ettiği konvansiyon `H = √1.5·H_pot` (%22.5 büyük) | en dar satırda `G` %16.1 düşer (41.52 → 34.84); marjı **kötüleştirir**, iyileştirmez |

**C1–C3 hiçbiri O4'ün ana sonucunu çevirmez** (ψ=0 teoremi, sınırın varlığı, kriterlerin iç içeliği). C2, sonucun *kapsamını* daraltır: "her yerde yeterli" değil, "her geçerli satırda üst sınır yeterli, üç satırda alt tahmin yetmiyor".

### Etiket özeti

- En güçlü alt-sonuç: **`MATHEMATICALLY_PROVEN`** (yedi kalem: ψ=0 değişmezliği, denklem yeniden inşası, lineer operatör ve özdeğerler, üç-kavram ayrımı, kriter iç içeliği, `w` konvansiyon çözümü, ikinci argüman `y`)
- En zayıf alt-sonuç: **`UNRESOLVED`** (iki kalem: kuantum-vakum tohumlu büyüme, aşırı-sönümlü köşede pompa yeterliliği)
- Genel etiket: **`DERIVED_WITH_APPROXIMATIONS`** — ve genel etiket, en zayıf alt-sonucu gizlemek için **kullanılmamıştır**; iki `UNRESOLVED` kalemi §7 tablosunda adıyla durmaktadır.

---

## 1. Kapsam, kaynaklar ve yöntem

### 1.1 Denetlenen nesne

O4 (`validation/v2.7.2_analytic_pump_bound/`) artık bir *denek*tir: O4.1 onu okur, alıntılar ve **değiştirmez**. Denetim, O4 manifestosundaki 24 dosyanın hash'ini yeniden hesaplar (`O41_IMMUTABILITY.json`, `o4_package_files_unchanged: true`).

### 1.2 Fiziksel girdiler (hepsi salt-okunur)

| Girdi | Kaynak | Kullanım |
|---|---|---|
| Izgara: `V0 ∈ {1e55…1e64}`, `m_ψ ∈ {1e11,1e13,1e15}`, `λ_ψ ∈ {0.01,0.1,1}` | `P01_PREREGISTRATION_v1.0.json` → `scanned_parameters` | 45 nokta |
| `λ_φ`, `E_th`, `Φ_c`, `t_span = [0,20]μ⁻¹` | aynı dosya → `fixed_parameters`, `volume_and_grid` | sabitler |
| Eşikler ve `threshold_block_sha256` | aynı dosya → `thresholds` | yalnız okundu, **değiştirilmedi** |
| Yayımlanmış `Q_final`, `virial_final`, `w_final` | `reports/ptum_work_package_verification_2026-12-10.json` | yeniden üretim |
| Denklemler | `ptum_task1_simulation.py` (`background_equations`, `meff_sq_psi`, `hubble_rate`, `psi_excitation_potential`, `compute_quartic_dominance`, `compute_quartic_virial_ratio`) | yeniden inşa |

### 1.3 Yapılmayanlar (açıkça)

- P01 kampanyası **başlatılmadı** (`campaign_started: false`, `campaign_rows_integrated: 0`)
- P01 parametre uzayında sonuç aramak için tarama **yapılmadı**; ızgara yalnız O4'ün yayımladığı satırları yeniden hesaplamak için kullanıldı
- Hiçbir eşik **değiştirilmedi** (`thresholds_changed: false`; eşik bloğunun SHA256'sı önce ve sonra aynı: `fd233d2b…05ef`)
- P01 v1.0 dosyası **açılmadı-yazılmadı**: hash `e384e6f1…375d`, önce = sonra
- v1.1 dosyası **açılmadı**
- O4 paketi **değiştirilmedi** (24/24 hash eşleşiyor)

### 1.4 Sentetik integrasyonlar

104 adet sayısal integrasyon yapıldı: Mathieu monodromi matrisleri, `(a,q)` kararlılık haritası ve dört sentetik kuartik yörünge. Bunların hiçbiri bir PTUM parametre setini evrimleştirmez; entegre edilen tek denklemler sabit-katsayılı Mathieu denklemi ve sentetik çift kuyudur. **Sentetik test fiziksel kanıt değildir** ve bu raporda hiçbir yerde fiziksel kanıt olarak sunulmamıştır (`O41_INVARIANCE.json`).

---

## 2. §1 — Sıfır-tohum teoreminin kapsamı

### 2.1 Denklemin kaynaktan yeniden inşası

`ptum_task1_simulation.background_equations` ψ-satırı:

```
ψ̈ = −3H ψ̇ − m_eff²(Φ) ψ − λ_ψ ψ³ ,      m_eff²(Φ) = m_ψ²(α Φ²/E_th² − 1) = m_ψ²(Φ²/Φ_c² − 1)
H  = √[(ρ_Φ + ½ψ̇² + ½m_eff²ψ² + ¼λ_ψψ⁴) / 3M_Pl²]
```

İki bağımsız rota ile doğrulandı (`O41_PSI_EQUATION_SCOPE.json`):

- **Rota A (Jacobian, türev):** üç noktada sonlu-fark Jacobian'ı tam olarak `J[2,3] = 1`, `J[3,2] = −m_eff²`, `J[3,3] = −3H` verir; `J[0,2]=J[0,3]=J[1,2]=J[1,3] = 0`.
- **Rota B (artık, türevsiz):** yeniden kurulan satır, kaynağın verdiği değere **tam olarak** eşittir: `max_rel_residual = 0.0` (beş nokta, `ψ_b = 0, 1e12, −3e12, 5e12` dahil).

ψ_b ≠ 0'da sonlu-fark rotasının neden kullanılamadığı da kayıtlıdır: `ψ̈`'nin baskın terimi `m_eff²ψ_b ~ 2e36` iken çözülmek istenen fark `3H·h ~ 9.8e15`; float64'ün bu terimdeki çözünürlüğü `4.4e20`, yani sinyal/çözünürlük = `2.2e-5` — türev temsil edilemez ve merkezi fark tam `0.0` döner. Bu bir denklem özelliği değil, 19 mertebe yayılan boyutlu artığın türevlenememesidir; rota B aynı içeriği kapsar.

### 2.2 Değişmezlik

**İfade.** `S = {(Φ, Φ̇, ψ, ψ̇) : ψ = ψ̇ = 0}` kümesi, `background_equations` akışı altında değişmezdir; her `(Φ, Φ̇)` ve her parametre noktası için.

**Kanıt.** `S` üzerinde vektör alanının ψ-bileşenleri `(ψ̇, ψ̈) = (0, −3H·0 − m_eff²·0 − λ_ψ·0) = (0,0)`; Φ-bileşenleri `ψ²` üzerinden bağlanır (`Φ̈ ∋ (α m_ψ²/E_th²)Φψ²`), dolayısıyla `S` üzerinde `Φ`-dinamiği kendi kapalı sistemidir. Ölçülen: 14 noktada `ψ̈ = 0.0` **tam**. **(`MATHEMATICALLY_PROVEN`)**

**Kapsam sınırı (bu madde kritiktir).** Teorem *yalnızca klasik, homojen, iki-alanlı kesme* için geçerlidir:

- kuantum-vakum tohumlu başlangıç koşulları için geçerli **değildir** — kod `quantum_vacuum_seeded = False` beyan eder ve `ψ` başlangıç değeri deterministik bir formüldür;
- homojen olmayan (`k ≠ 0`) modlar için geçerli **değildir** — bu çözücüde böyle bir serbestlik derecesi yoktur;
- kafes/ağ kodları için geçerli **değildir** — onlar gradyan ve rastgele tohum ekler.

**Sıfırdan farklı pertürbasyonun büyümesi ayrı bir problemdir** ve §3'te ayrıca ele alınır. ψ=0'ın değişmezliği, komşu yörüngelerin *yakınsadığını* söylemez; yalnızca tam sıfırın sıfır kaldığını söyler. Bu ikisini karıştırmak O4'ün en kolay yanlış okunacak yeridir.

**Ek sınır (bu denetimde bulundu):** `V_eff(0) = 0` olduğundan `Φ = 0, Φ̇ = 0` noktasında `ρ_total = 0` olur ve `hubble_rate` açıkça `ValueError` fırlatır. Yani modelin boşluğu **sıfır enerji yoğunluğundadır**: tamamen yerleşmiş bir `Φ` boş bir evren bırakır. Bu, "yerleşmiş durum" dilinin geç-geçmişe doğru zorlanamayacağı anlamına gelir; ψ sektörünün bir özelliği değil, potansiyelin özelliğidir (kayıt: `domain_boundary_of_the_coded_model`).

---

## 3. §2 — Lineer kararlılık (özet)

Tam türetim: `LINEER_PERTURBASYON_O41.md`. Sonuç:

```
δψ̈ + 3H δψ̇ + [ m_eff²(Φ) + 3λ_ψ ψ_b² ] δψ = 0        (ψ_b = 0'da 3λ_ψψ_b² düşer)
L = d²/dt² + 3H d/dt + m_eff²(Φ(t))                     (homojen, k = 0)
```

Dondurulmuş katsayılarda özdeğerler `½(−3H ± √(9H² − 4m_eff²))`:

| Φ/Φ_c | m_eff² (GeV²) | özdeğerler (GeV) | yerel |
|---|---|---|---|
| 1.05 | +1.025e25 | −4.936e9, −4.936e9 | kararlı |
| 1.00 | 0 | −9.873e9, 0 | marjinal |
| 0.90 | −1.900e25 | −4.364e12, **+4.354e12** | kararsız |
| 0.50 | −7.500e25 | −8.665e12, **+8.655e12** | kararsız |
| 0.00 | −1.000e26 | −1.0005e13, **+9.995e12** | kararsız |

Analitik limitler: `m ≫ H → γ ≈ m − 3H/2`; `m ≪ H → γ ≈ m²/(3H)`.

**Üç kavram ayrı tutulmuştur** (`MATHEMATICALLY_PROVEN` bir ayrım olarak):

1. **Yerel kararlılık** — dondurulmuş lineerleştirmenin en büyük özdeğerinin işareti. Zaman içermez, evet/hayır.
2. **Sonlu-süreli büyüme** — `G = ∫γ dt`, pencereye ve `Φ(t)`'ye bağlı. Yerel hız küçükken büyük, pencere kısken küçük olabilir.
3. **Net enerji transferi** — ψ sektörüne gerçekten aktarılan enerji `ρ_ψ − ρ_ψ(0)`. Tohum, doyum ve geri-tepki gerektirir; `|V_min| = m_ψ⁴/(4λ_ψ)` ile sınırlıdır. **Üs bir transfer değildir:** sıfırdan başlayan bir yükselteç, üssü ne olursa olsun sıfır enerji taşır.

---

## 4. §3 — Mathieu–Floquet denetimi (özet)

Tam türetim: `MATHIEU_FLOQUET_O41.md`.

```
Φ(t) = A_Φ sin(m_Φ t),  m_Φ² = 2λ_φV₀/M_Pl²,  ρ_A = A_Φ/Φ_c
Φ² = (A_Φ²/2)(1 − cos 2m_Φt)   ⇒   ω_ψ² = ω̄²(1 + h cos 2m_Φt)
ω̄² = m_ψ²(ρ_A²/2 − 1),   h = −(ρ_A²/2)/(ρ_A²/2 − 1)
z = m_Φt:   x'' + (a − 2q cos 2z) x = 0
a = (m_ψ/m_Φ)²(ρ_A²/2 − 1)        q = −(m_ψ/(2m_Φ))²ρ_A²
```

**`a` ve `q` ayrı ayrı tanımlanmıştır ve orantılı değildir**: `a` içinde `(ρ_A²/2 − 1)`, `q` içinde `ρ_A²/2` vardır. Bu yüzden `a`'nın işaretinden `q`'nun büyüklüğü çıkarılamaz — O4'ün yaptığı en tehlikeli kısaltma buydu.

### 4.1 Kararlılık haritası (yalnızca denklemin analizi)

| a | q=0: \|tr M\| | q=0.2: \|tr M\| | q=0.2 kararsız mı |
|---|---|---|---|
| −2.0 | 85.03 | 84.40 | evet |
| −1.0 | 23.18 | 22.82 | evet |
| −0.5 | 9.329 | 9.059 | evet |
| 0.0 | 2.000 | 1.803 | hayır |
| 0.5 | 1.211 | 1.353 | hayır |
| 0.75 | 1.825 | 1.944 | hayır |
| 1.0 | 2.000 | **2.099** | **evet** |
| 1.25 | 1.864 | 1.945 | hayır |
| 2.0 | 0.533 | 0.575 | hayır |
| 2.5 | 0.504 | 0.479 | hayır |
| 4.0 | 2.000 | 2.000 | sınır (2. dil) |

Rezonans dili: `a ≈ 1 ± |q|` konumu, birinci mertebe genişliği ile uyuşur:

| q | ölçülen kararsız bant | analitik 1. mertebe |
|---|---|---|
| 0.05 | [0.950, 1.048] | [0.95, 1.05] |
| 0.10 | [0.900, 1.098] | [0.90, 1.10] |
| 0.20 | [0.798, 1.193] | [0.80, 1.20] |

**Kritik ifade:** `a < 0` bölgesinde Floquet üssü **her q için pozitiftir** (karakteristik değer `cos π√a` hiperbolik olduğu için). Yani "`a < 0` ⇒ bant yok ⇒ kararsızlık yok" **yanlıştır**; doğrusu "`a < 0` ⇒ kararsızlık her yerde, parametrik mekanizma yok"tur. Bu cümle O4'ün §3 metninde yanlış kurulmuştu ve burada açıkça düzeltilmiştir.

### 4.2 Izgara üzerinde Floquet (45 nokta, 18'inde monodromi)

`|a| > 100` olan 27 noktada monodromi matrisi double precision'da taşar (`e^{√|a|π}`), bu noktalar kayıtlı gerekçeyle atlanmıştır. Ölçülen 18 noktanın tekil satırları:

| V₀ | m_ψ | a | q | \|tr M\| | μ_Floquet/π | μ_adiyabatik/π | μ/√\|a\| |
|---|---|---|---|---|---|---|---|
| 1e58 | 1e11 | −74.83 | −36.70 | 6.728e10 | 7.9361 | 7.8713 | 0.9174 |
| 1e61 | 1e11 | −0.0748 | −0.0367 | 2.778 | 0.2724 | 0.2489 | 0.9958 |
| 1e63 | 1e11 | −7.483e−4 | −3.67e−4 | 2.007 | 0.02735 | 0.02489 | 1.0000 |
| 1e63 | 1e13 | −7.483 | −3.670 | 3123 | 2.5613 | 2.4891 | 0.9363 |
| 1e64 | 1e11 | −7.483e−5 | −3.67e−5 | 2.001 | 0.00865 | 0.00787 | 1.0000 |
| 1e64 | 1e13 | −0.7483 | −0.3670 | 14.16 | 0.8420 | 0.7871 | 0.9734 |

- Floquet üssü ile adiyabatik ortalama arasındaki **en büyük bağıl sapma %9.9**'dur.
- `μ_Floquet / √|a|` oranı **0.910–1.000** aralığındadır: modülasyon büyümeyi **azaltır**, asla artırmaz.
- `q = 0` sınırında oran tam olarak 1'e gider — beklenen sınır.

### 4.3 Periyodik-katsayı yaklaşımının geçerlilik koşulu

`ρ_A` ve `m_Φ`'nin bir periyot boyunca sabit kalması, yani `|d ln ρ_A/dt| ≪ m_Φ` gerekir. `H/m_Φ = 0.4007` ile genlik her periyotta `exp(−3πH/m_Φ) = 0.0229` faktörü kadar söner. Dolayısıyla Mathieu tanımı **≲ 1 salınım** için geçerli *yerel* bir araçtır; kampanya penceresi 0.059–1853 Φ-periyodu arasındadır ve pencere ilerledikçe modülasyon söner, geriye sabit `−m_ψ²` tachyon kalır. Sonucu değiştirmez (iki tarif de aynı pozitif üssü verir), ama "bant yapısı" dilinin uzun zamanlarda anlamsız olduğunu gösterir. **(`DERIVED_WITH_APPROXIMATIONS`)**

---

## 5. §4 — `G` denetimi ve 39 e-kat (özet)

Tam belge: `G_VE_MARJ_DENETIMI_O41.md`.

- **`λ_max` nedir:** ψ-blok Jacobian'ı `∂(ψ̇,ψ̈)/∂(ψ,ψ̇)`'nin `m_eff² = −m_ψ²`'deki en büyük özdeğeri; eşdeğer olarak *donmuş* lineer sistemin Floquet üssü. Bir enerji ya da transfer hızı **değildir**.
- **`T` nedir:** kampanyanın fiziksel süresi `t = 20/μ`, `μ = √|m_eff²(0.99Φ_c)| = 0.1411 m_ψ`. Birim GeV⁻¹ (kodun `τ = μt` değişkeni 0→20).
- **Boyutsuzluk:** `λ [GeV] × T [GeV⁻¹] = boyutsuz (e-kat)`. ✓
- **1.44–141.8 satırlarının kaynağı:** `G = λ_max·T`, `λ_max ∈ [0.281H, 0.85m_ψ]`, `T ∈ [1.42e-13, 1.42e-9] GeV⁻¹`. En küçük `G` aşırı-sönümlü köşede (1e64, 1e11: `λ ∝ 1/H`), en büyük `G` underdamped köşede (1e55, 1e15).
- **39 e-kat:** `G(λ_maxT) − ln(ψ₀/ψ_floor)` farkı, en dar satırda `41.5167 − 2.1421 = 39.3746`.

**Düzeltme C1.** O4 bu farkı "gereksinim ≤ 5" diye gerekçelendirdi. Ölçülen gereksinim `0.9908–18.2601` e-kattır. `41.52 − 2.14 = 39.37` doğrudur; ama "39" ile "39" arasındaki yakınlık **tesadüftür** ve farklı satırlarda oturur. O4'ün 5'i, havuzu `m_ψ/√λ_ψ` sanmasından geliyordu; kodun başlangıcı `0.99Φ_c·(m_ψ/√λ_ψ)` yani `Φ_c`'de bunun 0.141'i.

**Düzeltme C2.** "Pompa asla bağlayıcı değil" cümlesi *üst sınır* için doğrudur (38/38 geçerli satırda pozitif marj). Ama üs `|m_eff| = m_ψ`'de, yani `Φ = 0`'da hesaplanmıştır; koşu `Φ = 0.99Φ_c`'de başlar. Başlangıçtaki `|m_eff|` ile `G_realistic = λ(0.1411m_ψ)·T` üç satırda gerekenin **altında** kalır:

| V₀ | m_ψ | λ_ψ | m_ψ/H | G_bound | G_realistic | gereken | marj (üst sınır) | marj (gerçekçi) |
|---|---|---|---|---|---|---|---|---|
| 1e61 | 1e11 | 0.01 | 0.961 | 41.517 | 0.902 | 2.142 | +39.375 | **−1.240** |
| 1e61 | 1e11 | 0.1 | 0.961 | 41.517 | 0.902 | 0.991 | +40.526 | **−0.089** |
| 1e64 | 1e13 | 0.01 | 3.039 | 88.123 | 2.802 | 3.293 | +84.829 | **−0.492** |

Üçü de `m_ψ/H ≤ 3` olan aşırı-sönümlü köşededir. O köşede `λ ∝ 1/H` olduğu için `H` konvansiyonu (C3) da marjı **kötüleştirir**: en dar satırda `H = √1.5·H_pot` alınınca `G` 41.517 → 34.839 (%16.1 düşüş).

Bu satırların `UNRESOLVED` olması, O4'ün "pompa yeterli" sonucunun o köşede **kanıtlanmadığı** anlamına gelir; aksi yönde bir kanıt da yoktur. Gerçek karar `Φ(t)` yörüngesine — `|m_eff|`'in ne kadar hızlı büyüdüğüne — bağlıdır ve bu, P01 kampanyası olmadan ölçülemez. **Kampanya bu görevde yasak olduğu için bu kalem `UNRESOLVED` olarak kapatılmıştır, tahminle doldurulmamıştır.**

**Doğru üst-sınır yorumu:** `G` bir *yükselteç* üssüdür. `G > gereken`, "sönümün yol kapattığı"nı çürütür; yörüngenin o büyümeyi gerçekten elde ettiğini **kanıtlamaz** ve **enerji transferi hakkında hiçbir şey söylemez**. Sıfır tohumda transfer, `G` ne olursa olsun tam olarak sıfırdır.

---

## 6. §5 — P01 kriter cebiri (özet)

Tam belge: `P01_KRITER_CEBIRI_O41.md`.

### 6.1 Normalleştirmeler

| Sembol | Tanım | Kaynak | Minimumda değeri |
|---|---|---|---|
| `Q` (task-1) | `λ_ψ⟨ψ⁴⟩/⟨\|m_eff²\|ψ²⟩` | `compute_quartic_dominance` | 1.0 |
| `q` (gate-7) | `¼⟨s⁴⟩/(½\|η\|⟨s²⟩)` | `ptum_gate7_nogo_audit` | 0.5 |

`q = Q/2` **tam olarak**. `q > 2` iki okumaya sahiptir: gate-7 metni `⟨V₄⟩ > 2⟨\|V₂\|⟩ ⟺ Q > 4`; task-1 sınıflandırıcısı `0.5·Q_final > 1.0 ⟺ Q > 2`. Fark iki katıdır ve **maddi değildir**: `R` ve `w` kriterleri `Q > 10` ve `Q > 8.84` istediği için `T1` her iki okumada da gereksizdir.

### 6.2 `R_vir` ve `w` — kodun gerçekte ne ölçtüğü

`A = λ_ψ⟨ψ⁴⟩`, `B = |m_eff²|⟨ψ²⟩`, `C = |m_eff²|²/λ_ψ` (kuyu derinliği) olsun. `⟨ψ̇²⟩ = ⟨ψV'⟩` özdeşliğinden `⟨K⟩ = ½(A − B)`, `Q = A/B`:

```
R_vir = ⟨K⟩/(2⟨V₄⟩) = (A − B)/A = 1 − 1/Q                     (sabit terim içermez → kesin)
```

`w` için kod `psi_excitation_potential`'ı **kuyu dibinden** ölçer, `V_exc = ¼λ_ψ(ψ² − ψ_min²)²`, bu da `C/4` sabitini ekler:

```
w = ¼(A − C)/(¾A − B + ¼C) = (Qy − 1)/(3Qy − 4y + 1),   y = ⟨ψ²⟩/ψ_min²
```

- `y → ∞` limiti O4'ün `w = 1/(3 − 4/Q)` formülünü verir.
- **O4'ün açıklanamayan %2 `w` sapması tam olarak budur** ve başka hiçbir şey değildir: yayımlanmış kuartik satırda `Q = 10.65106`, `w = 0.37363`; `y` için ters çözüm `y = 6.6357` verir ve `w(Q,y) = 0.37363` **tam** çıkar, tek-argümanlı formül ise `0.38103` verir (fark `0.0074` = %2.0). Aynı satırda `R` sapması `9.3e-5`'tir — çünkü `R`'de sabit terim yoktur.
- **İkinci argüman:** `y` yayımlanan satırlarda **raporlanmaz**. Dolayısıyla `w` kriteri, ön-kayıtın tanımladığı istatistiğin (`Q`) bir fonksiyonu değildir. **(`MATHEMATICALLY_PROVEN` + `NUMERICALLY_SUPPORTED_ONLY`)**

### 6.3 Eşikler ve iç içelik

| Kriter | Eşdeğer koşul | `y`'ye bağlı mı |
|---|---|---|
| T1 (kuartik baskınlık) | `Q > 2` (kod) veya `Q > 4` (metin) | hayır |
| T_vir (`\|R−1\| < 0.10`) | `Q > 10.00` | hayır |
| T_w (`\|w−1/3\| < 0.05`) | `Q > Q*(y)`: `Q*(∞) = 10.22`, `Q*(100) = 10.13`, `Q*(6.64) = 8.84`, `Q*(3) = 7.15`; `y = 1`'de bant tüm dalda sağlanır | **evet** |

- `T_vir ⟹ T1` ve `T_w ⟹ T1` her iki okumada doğrudur.
- `Q*(y) < 10 ⟺ y < 18.2`; yayımlanmış satırlar `y ≈ 6.64` verir, dolayısıyla **`T_vir ⟹ T_w`** ve **`T_w` zayıftır**. O4 bunu ters sırada yazmıştı (`y → ∞` formülüyle).
- **Bağımsız kriter sayısı: 1** (`Q`), artı `w`'nun sessizce taşıdığı ve hiç sınanmayan ikinci parametre `y`.
- **`λ_ψ` iptali:** `Q = ⟨ψ⁴⟩/(ψ_min²⟨ψ²⟩)`; `ψ_min² = |m_eff²|/λ_ψ` olduğundan `λ_ψ` sadeleşir. Sonuç: hiçbir P01 kriteri `λ_ψ`'yi sınayamaz, ızgaranın `λ_ψ` ekseni T1–T3 için görünmezdir.

### 6.4 Geçersizlik bölgeleri

| Kriter | Geçersiz olduğu yer |
|---|---|
| T1 | `ψ_min = 0` (`\|Φ\| ≥ Φ_c`); `Φ → Φ_c`'de sabit genlik için `Q` ıraksar |
| T_vir | `Q ≲ 4` (özdeşlik fiziksel değil), kuvvetli zamana-bağlı `m_eff²` |
| T_w | `m_eff² > 0` (kod ham potansiyeli kullanır, `y` tanımsız), tam yarım-çevrim yoksa |
| üçü birden | sıfır-tohum kolu: hepsi `0/0` |

**Ön-kayıt dosyasına dokunulmadı** (`preregistration_untouched: true`).

---

## 7. §6 — Bağımsız doğrulama (özet)

Tam belge: `BAGIMSIZ_DOGRULAMA_O41.md`. Altı rota kullanıldı, üçü ana türetimden **matematiksel olarak farklı**:

| Rota | Ne yapar | Gerçekten bağımsız mı | Sonuç |
|---|---|---|---|
| A | O4'ün virial türetimi | — (referans) | — |
| B | Tam eliptik `cn` çözümü | yalnız saf-kuartik limit için evet | `R = 1` (3.3e-16), `w = 1/3` (1.1e-16) |
| C | Gerçek 4-D sağ tarafın türevi | evet (lineer operatör için) | Jacobian tam `[[0,1],[−m²,−3H]]`, artık `0.0` |
| D | Monodromi / Floquet | evet (büyüme hızı için) | üs pozitif, adiyabatik ortalama ile %9.9 içinde |
| E | Sentetik yörünge entegrasyonu | türetim olarak hayır, sayısal doğrulama olarak evet | `R` 5.6e-13, `w_raw` 2.6e-13, `w_shifted` 2.6e-13 |
| F | Yayımlanmış satırların yeniden okunması | evet (dış ölçüm) | `R` 9.3e-5; `w` %2 → C1'de açıklandı |

**Sentetik testler fiziksel kanıt olarak sunulmamıştır.** `ψ̈ = −m²ψ − λψ³` denkleminin sentetik yörüngesi, virial teoremini *doğrular*, ama virial teoremi *kanıtlamaz*; etiketi `NUMERICALLY_SUPPORTED_ONLY`'dır ve öyle kalır.

**Tüm uyuşmazlıklar raporlanmıştır:** C1 (5 vs 18.26), C2 (üst sınır vs gerçekçi alt tahmin), C3 (`H` konvansiyonu), `w` konvansiyonu, ve O4'ün `a<0` cümlesi. Başka uyuşmazlık bulunmamıştır; O4'ün yayımladığı `R` satırları 1e-4 içinde yeniden üretilmiştir.

---

## 8. §7 — Etiketler

Kelimeler: `MATHEMATICALLY_PROVEN` / `ANALYTICALLY_DERIVED` / `DERIVED_WITH_APPROXIMATIONS` / `NUMERICALLY_SUPPORTED_ONLY` / `NOT_INDEPENDENTLY_VERIFIED` / `UNRESOLVED`.

| Alt-sonuç | Etiket |
|---|---|
| Sıfır-tohum değişmezliği | `MATHEMATICALLY_PROVEN` |
| ψ-denkleminin yeniden inşası (rota A + B) | `MATHEMATICALLY_PROVEN` |
| Lineer operatör ve özdeğerler | `MATHEMATICALLY_PROVEN` |
| Üç kavramın ayrımı | `MATHEMATICALLY_PROVEN` |
| Mathieu indirgeme formu | `ANALYTICALLY_DERIVED` |
| Floquet üsleri (monodromi) | `NUMERICALLY_SUPPORTED_ONLY` |
| Floquet ≈ adiyabatik ortalama | `DERIVED_WITH_APPROXIMATIONS` |
| Periyodik yaklaşımın geçerlilik penceresi | `DERIVED_WITH_APPROXIMATIONS` |
| `G` üst sınırı | `ANALYTICALLY_DERIVED` |
| `G` marjının yeniden hesabı | `ANALYTICALLY_DERIVED` |
| Kriter iç içeliği | `MATHEMATICALLY_PROVEN` |
| `R`/`w` özdeşlikleri | `ANALYTICALLY_DERIVED` |
| Özdeşliklerin geçerlilik bölgeleri | `DERIVED_WITH_APPROXIMATIONS` |
| Yayımlanmış satırların yeniden üretimi | `ANALYTICALLY_DERIVED` |
| **`w` konvansiyonunun çözümü** | `MATHEMATICALLY_PROVEN` |
| **İkinci argüman `y`** | `MATHEMATICALLY_PROVEN` |
| **Pompa yeterliliği — üst sınır** | `ANALYTICALLY_DERIVED` |
| **Pompa yeterliliği — aşırı-sönümlü köşe** | `UNRESOLVED` |
| **Gereksinimin yeniden hesabı** | `NUMERICALLY_SUPPORTED_ONLY` |
| Kuantum-tohumlu büyüme | `UNRESOLVED` |
| "Fiziksel hacim" iddiası | `NOT_INDEPENDENTLY_VERIFIED` |

**O4'ün 5-kelimelik sözlüğünden eşleme:** `ANALYTICALLY_DERIVED` → argüman bir özdeşlik veya işaret teoremi ise `MATHEMATICALLY_PROVEN`, fiziksel model varsayımına dayanıyorsa `ANALYTICALLY_DERIVED`; `DERIVED_WITH_APPROXIMATIONS` → değişmedi; `NUMERICALLY_SUPPORTED_ONLY` → değişmedi; `NOT_APPLICABLE` → **O4.1'de karşılığı yok**. Eşik olarak `NOT_APPLICABLE` şöyle yeniden ifade edildi: marjın `>0` olduğu `MATHEMATICALLY_PROVEN`, bir karar kuralı olarak ise `UNRESOLVED` — çünkü hiçbir eşik değeri iki sonucu ayırmıyor.

**Genel etiket kuralı:** en güçlü ve en zayıf alt-sonuç ayrı ayrı adlandırılmıştır; genel etiket (`DERIVED_WITH_APPROXIMATIONS`) hiçbirini örtmez.

---

## 9. §8 — Değişmezler

`O41_INVARIANCE.json` ve `O41_IMMUTABILITY.json` içinde makine-okunur biçimde:

| Değişmez | Durum |
|---|---|
| P01 kampanyası | başlatılmadı, 0 satır |
| P01 v1.0 | dokunulmadı, hash `e384e6f1…375d` önce = sonra |
| P01 v1.1 | açılmadı |
| Eşikler | değişmedi, blok hash `fd233d2b…05ef` eşleşiyor |
| Gate 5 | **NOT MET** |
| Stage-5 | **CLOSED** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| PR #36 | **OPEN**, birleştirilmedi |
| PR #37 | **DRAFT** |
| v2.1–v2.7.1 | manifestolar doğrulandı: 36+16+10+14+12+15+11+… dosya, 0 uyuşmazlık |
| O4 paketi | 24/24 hash eşleşiyor, değişmedi |
| Yukarı katmana aktarılan yeni fiziksel sonuç | **YOK** (`new_physical_result: false`) |
| Olgunluk | tarihsel **87.5 % HOLD Δ 0.0**; tek yüzde **null** (uydurulmamıştır) |

---

## 10. §9 — Teslimatlar

| Teslimat | Nerede |
|---|---|
| O4.1 raporu | bu dosya |
| Tam lineer pertürbasyon türetimi | `LINEER_PERTURBASYON_O41.md` |
| Mathieu–Floquet analizi | `MATHIEU_FLOQUET_O41.md` |
| `a`/`q_M` parametre tablosu | `MATHIEU_FLOQUET_O41.md` §3, JSON: `O41_MATHIEU_FLOQUET.json` |
| `G` ve 39 e-kat yeniden üretim tablosu | `G_VE_MARJ_DENETIMI_O41.md`, JSON: `O41_G_AUDIT.json` (45 satır) |
| P01 eşiklerinin cebirsel uzlaştırılması | `P01_KRITER_CEBIRI_O41.md`, JSON: `O41_CRITERIA_ALGEBRA.json` |
| Bağımsız doğrulama | `BAGIMSIZ_DOGRULAMA_O41.md`, JSON: `O41_INDEPENDENT_VERIFICATION.json` |
| Güncellenmiş kanıt defteri | `O41_EVIDENCE_LEDGER.json` |
| Test ve manifest raporu | `TEST_VE_MANIFEST_O41.md` |

---

## 11. §10 — Nihai kararlar (altı soru, ayrı ayrı)

**1. ψ = 0 değişmez çözümü kanıtlandı mı?**
**EVET — `MATHEMATICALLY_PROVEN`.** Vektör alanının `S = {ψ = ψ̇ = 0}` üzerinde ψ-bileşenleri özdeş sıfırdır; Φ-bileşenlerinin `ψ`-bağımlılığı `ψ²` üzerindendir, dolayısıyla `S`'te kaybolur. 14 noktada `ψ̈ = 0.0` tam ölçüldü, Jacobian ψ-bloku tam üçgensel çıktı. Kapsam: yalnız klasik homojen iki-alanlı kesme; kuantum-vakum tohumlu başlangıç ve `k ≠ 0` modları kapsam dışıdır.

**2. Tohumlu pertürbasyon büyümesi sınırlandırılabilir mi?**
**KISMEN.** Üs için evet: `G = ∫γdt ≤ λ_maxT`, her geçerli satırda `G ≥ 41.5` ve gereksinimi en dar satırda 39.37 e-kat aşıyor. Ama (i) gereksinim O4'ün sandığı gibi ≤ 5 değil, ≤ 18.26'dır; (ii) üst sınır `Φ = 0`'da elde edilir, koşu `0.99Φ_c`'de başlar, ve aşırı-sönümlü köşede (`m_ψ/H ≤ 3`) başlangıç üssüyle marj **negatiftir** (en kötü −1.24). O üç satırda pompanın yeterliliği **`UNRESOLVED`**'dır. Genliğin kendisi hiçbir durumda sınırlanmaz: doyum ve derinleşen kuyu kapalı-form dışıdır (O4'ün S7'si bir yaklaşımdır).

**3. Mathieu kararsızlık bölgeleri mevcut parametrelerde gerçekten dışlanabilir mi?**
**HAYIR — ve soru yanlış kurulmuş.** Kararsızlık *dışlanamaz*, çünkü zaten her yerde vardır: 45/45 noktada Floquet üssü pozitiftir. Dışlanabilen şey **parametrik rezonans mekanizmasıdır**: `μ_Floquet/√|a| ∈ [0.910, 1.000]` ve Floquet üssü sabit-katsayılı tachyon üssünün 0.910–1.000 katıdır, yani modülasyon yalnızca *azaltır*. `a < 0` bölgesinde "bant yok ⇒ kararsızlık yok" çıkarımı geçersizdir; O4'ün bu cümlesi düzeltilmiştir.

**4. 39 e-kat marjı matematiksel olarak doğru mu?**
**Sayı doğru, gerekçe değil.** `41.5167 − 2.1421 = 39.3746` aritmetiği ve `G = λ_maxT − ln(ψ₀/ψ_floor)` kurgusu doğrudur. Ama O4 bunu "gereksinim ≤ 5" ile gerekçelendirdi; ölçülen gereksinim 0.99–18.26'dır. İki 39 farklı satırlardan gelir ve akrabalıkları yoktur. Ayrıca marj yalnızca *üst sınır* içindir (bkz. soru 2).

**5. P01'in kriterleri aynı fiziksel koşulu mu ölçüyor?**
**EVET — tek koşul, ama O4'ün sıralaması terstir.** `R = 1 − 1/Q` kesin ve `T_vir ⟺ Q > 10`. `T_w` kodun konvansiyonunda `(Qy−1)/(3Qy−4y+1)` olup `y ≈ 6.64` ile `Q > 8.84` ister; yani `T_w`, `T_vir` tarafından kapsanır ve **zayıftır**. `T1` (`Q > 2` veya `Q > 4`) her iki okumada da gereksizdir. Bağımsız kriter sayısı **1**'dir; ayrıca `w` raporlanmayan ikinci bir argümana bağlıdır ve `λ_ψ` üç kriterin hiçbirinde sınanmaz.

**6. O4 sonrası P01 v1.0 ön-kaydı hâlâ bilimsel olarak kullanılabilir mi?**
**KISMEN.** Bir *regresyon testi* olarak kullanılabilir: yayımlanmış `R` satırlarını 1e-4 içinde yeniden üretir ve tohumlu kontrol kolunda kusur yakalayıcıdır. Bir *H1 kanıtı* olarak kullanılamaz: birincil kolu (sıfır tohum) analitik olarak boştur, karar kuralının ulaşılabilir tek dalı vardır ve "üç bağımsız kriter" tek kriter çıkar. Ön-kayıt dondurulmuştur ve bu denetimde değiştirilmemiştir. **O4.1'in tamamlanması P01'i başlatmaz.**

---

## 12. Açık kalemler ve yanlışlanabilirlik

**Açık kalemler (kapatılmadı, kaydedildi):**

1. **Aşırı-sönümlü köşede pompa yeterliliği** — `UNRESOLVED`. Kapatmak için `Φ(t)` yörüngesi gerekir; bu bir P01 kampanyasıdır ve bu görevde yasaktır.
2. **Kuantum-vakum tohumlu büyüme** — `UNRESOLVED`. Kod kuantum tohumu içermez; `H/2π` tabanı dışarıdan bir tahmindir ve hiçbir zaman kod girdisi değildir (C-7).
3. **Doyum ve derinleşen kuyu** — O4'ün S7'si yaklaşımdır; genlik tahmini `DERIVED_WITH_APPROXIMATIONS`.
4. **`ψ_excitation_potential`'ın kuyu-dibi konvansiyonunun fiziksel uygunluğu** — bu denetim bir konum almaz; yalnızca `w`'nun `Q`'nun tek değerli fonksiyonu olmadığını kanıtlar.

**Bu raporu yanlışlayacak gözlemler:**

- Mathieu denkleminin ızgara parametrelerinde kararlı bir bölgede bulunması (Floquet üssü ≤ 0) — ölçülen 45/45 pozitif; tek bir negatif üs §4.2'yi çürütür.
- Yayımlanmış bir satırda `R ≠ 1 − 1/Q` (1e-3'ten büyük sapma) — §6.2'yi çürütür.
- `w`'nun iki farklı `y` değeriyle aynı `Q`'da aynı çıkması — §6.2'nin ikinci argüman iddiasını çürütür.
- Üst sınırın `λ_maxT`'yi aşması — `|m_eff| ≤ m_ψ` monotonluğunu çürütür.

---

## 13. Kaynaklar

- `validation/v2.7.2_analytic_pump_bound/` — denetlenen O4 paketi (24 dosya, hash doğrulandı)
- `validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json` — ızgara ve eşikler (salt-okunur)
- `ptum_task1_simulation.py` — denklemler, `compute_quartic_dominance`, `compute_quartic_virial_ratio`, `psi_excitation_potential`, `classify_outcome`
- `ptum_gate7_nogo_audit.py` — `q` normalleştirmesi ve `q_dom > 2.0`
- `reports/ptum_work_package_verification_2026-12-10.json` — yayımlanmış satırlar
- `PTUM_10_OF_10_ACCEPTANCE.md:15` — kabul aralıkları
- McLachlan, *Theory and Application of Mathieu Functions* — Mathieu karakteristik değerleri ve kararlılık bölgeleri
- Floquet/Lyapunov: monodromi matrisi ve karakteristik üs tanımları
