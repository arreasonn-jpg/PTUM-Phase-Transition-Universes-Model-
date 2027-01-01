# PTUM Research Master Program 1.0 — §16–§20: Tam Bilimsel Envanter (v2.7)

**Tarih:** 2026-12-25 · **Dal:** `arena/df1d29e2-ptum-phase-transition-universe` · **PR #37 (DRAFT)**
**Paket:** `validation/v2.7_master_program_inventory/` · **Üretici:** `ptum_v27_inventory.py`
**Yapı verisi:** `INVENTORY_v2.7.json`, `raw/gate_matrix_v27.json`, `raw/claims_v27.json`,
`raw/code_evidence_v27.json`, `raw/top20_v27.json`

Bu belge **envanter**tir. Yeni fiziksel iddia üretmez, kapı ilerletmez, olay yoğunluğu veya gözlemsel
tahmin vermez. Ölçülebilen her sayı `ptum_v27_inventory.py` tarafından depodan okunur; yargı içeren her
madde kaynağına **çözülebilir bir işaretçi** (dosya + birebir metin) taşır ve bu işaretçiler derleme
sırasında doğrulanır: **33/33 işaretçi çözüldü**.

---

## §A Program anlayışının doğrulanması (§1–§15 + §16–§20)

Bu mesajı, önceki ana programın devamı olarak, tek bir **PTUM Research Master Program 1.0** görevi
sayıyorum. Anladığım haliyle:

**§1–§15 (değişmeyen anayasa):** PTUM bir *etkili fenomenolojik* çerçevedir; iddialar
`PROVEN / DERIVED / NUMERICALLY_SUPPORTED / UNRESOLVED / FAILED` etiketleriyle ayrılır; asimptotik
argüman sayısal kanıt sayılmaz; cebirsel özdeşlik doğrulanmış aktarım sayılmaz; sonlu kesme Hadamard
kanıtı değildir; olay yoğunluğu, gözlemsel tahmin ve parametre uydurma yoktur; G6/G8 kapılarına bu
fazdan girdi verilmez; Hartree terimleri doğrulanmış sayılmaz; hiçbir şey CI'dan önce mühürlenmez;
olgunluk yalnızca **bağımsız doğrulanmış sayısal kanıtla** hareket eder; Gate 5 `NOT MET`, Stage-5
`CLOSED`, Gate 6 `NOT MET`, Gate 8 `PARTIAL`, G6 relic `NOT_AVAILABLE`, G8 `OPEN`; v2.1–v2.5 dondurulmuş
ve hash ile doğrulanmış; PR #36 açık, PR #37 taslak.

**§16–§20 (bu mesaj):** (i) önce **tam envanter**, sonra bağımlılık sırasına göre araştırma kolları;
(ii) bir kolun bütün kriterleri tamamlanmadan o kolun **fiziksel sonuçları üst katmana aktarılmaz**;
(iii) her önemli aşamada kanıt paketi + CI; (iv) amaç yeni sürüm değil, **PTUM'un ne olduğunun**
ortaya konması; (v) başarı görüntüsü bilimsel başarının önüne geçmez.

Bu fazda yalnızca **(a) güvenli başlangıç** ve **(b) envanter** yürütüldü. Hiçbir araştırma kolu
"tamamlandı" ilan edilmedi; hiçbir kolun sonucu üst katmana aktarılmadı.

**Güvenli başlangıç (bu oturumda ölçüldü):** çalışma ağacı temiz, `HEAD = d534766` (v2.6), dal
`arena/df1d29e2-…`; `requirements-ci.txt` sabitlenmiş sürümlerle **birebir** kuruldu
(`numpy 2.4.6`, `scipy 1.17.1`, `pytest 9.2.0`), yani bu paketteki sayılar CI ortamının aynısıyla
üretildi. v2.1–v2.6 manifestlerinin **6/6**'sı bayt bayt doğrulandı (`IMMUTABILITY_v2.7.json`).

---

## §B Bugün PTUM gerçekte nedir

PTUM, **eşik tetiklemeli bir deşarjı parametrize eden etkili fenomenolojik bir kozmolojik çerçevedir**:
aday karanlık madde, kalıntı karanlık enerji benzeri ve proxy-akışkan karanlık radyasyon sektörleri
tanımlanır. Homojen nümerik model **yalnızca `Phi–ψ` alt sistemini** evrimleştirir; sektörlerin
mikroskobik üretimi, enerji paylaşımı ve deşarj sonrası tam termal tarih **kurulmuş değildir**.

Kuantum katmanı (v2.1–v2.6 zinciri) bir **oracle zinciridir**: serbest-alan eğri-FRW yeniden
normalleştirme oracle'ı, keyfî de Sitter/Radyasyon-FRW kontrolleri, adiabatik çıkarmanın tanımı ve
kararlılığı doğrulanmıştır. Bu, **etkileşen yeniden normalleştirilmiş bir simülasyon değildir**; ve v2.6
gösterir ki mod-bazlı çıkarma tek başına **korunan bir gerilim tensörü üretmez** (§E, P06).

**Sayılarla (bu paket):** 113 modül, 53 test dosyası, **623 test** toplanıyor, 8 kanıt paketi,
2 kapı `MET` (kendi ilan edilmiş alanlarında), 4 `PARTIAL`, 4 `NOT MET`.

---

## §C Desteklenen fiziksel iddialar

Kaynak: `PTUM_THEORETICAL_INVENTORY_REPORT.md` tablosu — **55 unsur: 26 PROVEN, 3 fenomenolojik,
19 varsayım, 7 çözülmemiş** (`raw/claims_v27.json`). Ayrıca v2.x paketlerinin etiket toplamı:
`PROVEN 2 · DERIVED 4 · NUMERICALLY_SUPPORTED 1 · UNRESOLVED 1 · FAILED 0` (v2.6 §2).

Sağlam dayanağı olan başlıca iddialar — her biri kendi kapısının kapsamıyla sınırlı:

| # | İddia | Dayanak |
|---|---|---|
| 1 | Eylem ve konvansiyonlar eksiksiz (klasik ağaç seviyesi EFT) | Gate 1 `MET`, kapsam: klasik ağaç seviyesi |
| 2 | Homojen deşarj-sonrası iki-alan arka planı yakınsamış | Gate 4 `MET`, 100/100 + 400 karşılaştırma |
| 3 | Sektör Hilbert tensörleri tek eylemden; akımlar 4.62e−18'de iptal | Gate 3 `PARTIAL` (SM alanları evrimleşmiyor) |
| 4 | Sonlu mertebede adiabatik çıkarma **tanımlıdır** | v2.6 E (PROVEN, 6.9e−12), F (PROVEN, fark tam 0.0) |
| 5 | Alan kendi korunum özdeşliğini mod bazında sağlar | v2.6: 8.9e−14 (analitik türevle) |
| 6 | Eşik koşulu ve işaret konvansiyonu tutarlı | Gate 2 kapsamı + v2.6 §2 A |

**Bunların hiçbiri** "deşarj quartic rejime ulaşır", "Ω_χ h² ≈ 0.12 üretilir", "T_reh hesaplanır" veya
"posteriorlar bağımsız yeniden üretildi" demek değildir. O iddialar §D'dedir.

---

## §D Yalnızca varsayım olan iddialar

19 varsayımın içinden en ağır üçü — çünkü üstlerindeki her sayı onlara bağlı:

| # | Varsayım | Neden kritik | İşaretçi |
|---|---|---|---|
| D1 | Deşarj, benchmark ölçeklerinde **quartic baskınlığa** ulaşır | Proxy-akışkan, relic ve reheating hatları bunu miras alır | "Quartic regime ONLY achieved when H ≪ μ" |
| D2 | Z₂ kırılması **ilan edilmiştir**, türetilmemiştir (boyut-5 portal 10.7 dex, fermion–Higgs 18.0 dex ile başarısız) | Duvar yok olma sonucu buna koşulludur | "10.7 dex (dimension-3" |
| D3 | `Ω_χ h² ≈ 0.12` bir **hedef**, çıktı değil | Gate 6 tanımı gereği kapanamaz | "Ω_χh² ~ 0.12 is a *target benchmark*" |

Ek olarak: `Φ_res`'in ikili rolü (deşarj sırasında yüksek frekans, bugün hafif DE), geniş rezonans
rejimi `q ≫ 1`, lattice `μ_max` ve `Ω_χh²` değerlerinin analitikle uyuşması, perturbatif/rezonans/
termalizasyon ayrılabilirliği, `Γ_ψ ~ y²m_ψ/8π`, anlık termalizasyonla `T_rh ~ 10¹⁴–10¹⁵ GeV`,
`S_obs ~ 10⁸⁸` — hepsi varsayım olarak duruyor.

---

## §E Eksik matematiksel türetimler

| # | Eksik türetim | Kol | İşaretçi |
|---|---|---|---|
| E1 | Çıkarılan gerilim tensörünü koruyacak **yerel karşıterim ıraksaması** | B3 | v2.6: S_ref `k_max⁴` gibi ıraksıyor (üsler 4.84, 4.22, 4.05) |
| E2 | `Φ` üzerinde bir-ilmek **in-in geri tepkisi** (R2) | B3 | "R2. Interacting one-loop backreaction" |
| E3 | Metastabil arka planın **birinci ilkelerden** türetilmesi | B11 | "Metastable background not derived from first principles" |
| E4 | Somut **UV tamamlanma** ve saygı duyulan EFT kesme | B11 | "No concrete UV completion" |
| E5 | `Γ_ψ`'nin PTUM operatörlerinden (Wilson katsayıları, kanallar) | B7 | D2.1 |
| E6 | Rezonansın termal-olmayan dinamiğinin Boltzmann evrimine **bağlanması** | B5 | "Full self-consistent coupling of non-equilibrium resonance" |
| E7 | Proxy-akışkan kapanışının **mikroskobik türetilmesi** (w, c_s², σ) | B6 | "a microscopic derivation of the proxy-fluid closure" |

E1 bu listenin en yenisi ve en somut olanı: v2.6, ihlalin sayısal değil **yapısal** olduğunu ölçtü.
Kapandığında Gate 5'in kuantum ayağı ilk kez korunan bir tensörle çalışabilir.

---

## §F Fiziksel olarak doğrulanmamış kod

Ölçüm (113 modül, `raw/code_evidence_v27.json`):

| Sınıf | Modül |
|---|---|
| test **ve** kanıt eseri referansı var | **68** |
| yalnızca kanıt eseri referansı var (test yok) | **45** |
| hiçbirine bağlı değil (orphan) | **0** |
| modül içinde `"schema"` dizgesi var | 65 |

**45 module** hiçbir test bağlı değil; örnekler: `ptum_g6_g8_transfer_v2`, `ptum_g6_uv_convergence_v2`,
`ptum_provenance_wilson_v2`, `ptum_qcd_scope_e2e_v2`, `ptum_entropy_thermo_audit_v2`,
`ptum_v21_audit_chain`, `ptum_v21_bdf_robustness`, `ptum_ms_modes`, `ptum_prethreshold_convergence_audit`.

**Bu sayının anlamı — ve anlamı olmayan:** "kanıt eseri referansı var", modül adının bir eser/test/rapor
içinde geçtiğini söyler. **Fiziksel doğrulama demek değildir.** Bir modülün adı bir JSON'da geçiyorsa o
modül *denetlenebilir bir şeye bağlıdır*; fiziğinin doğru olduğu gösterilmiş değildir. Gerçek anlamda
"fiziksel olarak doğrulanmış" sayılabilecek şey, §C tablosundaki altı madde ve onların kapı kapsamlarıdır.

---

## §G Gate'ler: neden kapalı veya kısmi

`PTUM_10_OF_10_ACCEPTANCE.md` matrisinden **birebir** ayrıştırıldı (`raw/gate_matrix_v27.json`), ve
v2.5/v2.6 eserleriyle çapraz kontrol edildi (çelişki yok):

| Gate | Durum | Neden |
|---|---|---|
| 1 Eylem ve konvansiyonlar | **MET** | kapsam: klasik ağaç seviyesi EFT; kuantum/UV tamamlanma bu kapının dışında ve ayrıca açık |
| 2 İnflasyon→deşarj bağlantısı | **PARTIAL** | geri tepki sonlu k-bandında; sürekli Hadamard UV renormalizasyonu, IR/UV-tam ilk durum, metrik pertürbasyonlar, doğrusal olmayan saçılma, SM kaynakları yok |
| 3 Hilbert tensörleri ve korunum | **PARTIAL** | akımlar 4.62e−18'de iptal ediyor ve `C_FRW` yakınsıyor, ama SM gauge/Higgs/fermiyon alanları çözücüde evrimleşmiyor |
| 4 Arka plan nümerik çözümü | **MET** | kendi alanında: 100/100 + 400 karşılaştırma; homojen deşarj-sonrası ile sınırlı |
| 5 Waterfall/tachyon dinamiği | **NOT MET** | üç aktif engel: `network_coarsens` **FAIL**, `wall_annihilation_under_bias` **NOT_VALIDATED**, `conditional_analytic_disappearance_before_bbn` **CONDITIONAL**; ayrıca kuantum yeniden normalizasyon yok |
| 6 Rezonans ve relic | **NOT MET** | genişleyen arka planda yakınsamamış spektrum; geri tepki, termalizasyon, entropi seyrelmesi ve bağımsız yeniden üretim yok |
| 7 Proxy-akışkan gerçekleşmesi | **NOT MET** | 100 satırın 5'i quartic, hepsi elle tohumlanmış düşük ölçek kontrolünde; c_s², σ, inhomojen kararlılık, hacim kanıtı yok |
| 8 Reheating ve entropi | **PARTIAL** | koşullu genişlikler + değişken `g_*(T)` entropi entegratörü var; Wilson matrisleri, kesme, lattice-QCD EoS, kuasipartikül kütle tarihi, enerji paylaşımı yok |
| 9 Gözlemsel yeniden üretilebilirlik | **NOT MET** | CLASS yaması ağaç içinde doğrulanmış (5/9); Cobaya YAML, likelihood sürümleri, zincirler ve bağımsız posterior yeniden koşusu yok (4/9 eksik) |
| 10 Yazılım ve makale | **PARTIAL** | 623 test, sabit ortam, şema dizgeleri var; PDF yeniden derlemesi, Underfull uyarıları ve izlenmeyen `PTUM.zip` açık |

**Sayaç:** 2 MET · 4 PARTIAL · 4 NOT MET. PTUM **10/10 değildir** ve bu belge bir yüzde atamaz
(`PTUM_10_OF_10_ACCEPTANCE.md` bunu açıkça yasaklıyor).

---

## §H Araştırma kollarının bağımlılık haritası

11 kol, 15 bağımlılık kenarı. Kural: bir kol kendi denetimini istediği an yayımlayabilir; **fiziksel
sayısını** üstteki kola ancak kendi kriterleri tamamlandığında ödünç verir.

```
B1 homojen arka plan (G4 MET) ──► B2 eşik + lineer modlar (G2) ──► B3 kuantum renormalizasyon ──┐
   │                                   │                                                        │
   └──────────► B4 lattice/deфект (G5) ◄┘                                                        │
                    │  │                                                                        │
                    │  └──► B6 proxy-akışkan (G7) ──► B8 gözlem (G9)                            │
                    ├─────► B5 rezonans/relic (G6) ──────────────────► B8                        │
                    └─────► B7 reheating/entropi (G8) ───────────────► B8                        │
B10 Hilbert/korunum (G3) ──► B4, B6                                                              │
B9 yazılım/makale (G10) ──► hepsi (altyapı)          B11 UV tamamlanma (kapısız, temel) ◄────────┘
```

Kritik bağımlılık üçlüsü: **B3 → B4** (kuantum katmanı olmadan lattice "kuantum" etiketi alamaz),
**B4 → B6** (quartic rejim olmadan proxy-akışkan ölçülemez), **B6/B5/B7 → B8** (fizik olmadan gözlem
zinciri yalnızca fenomenolojik bir kapanışı test eder).

---

## §I En kritik 20 bilimsel problem

Her problem: kol · kapı · tür · neden kritik · kapanma koşulu (yanlışlanabilir). Tam metin ve iş
programı: `raw/top20_v27.json`.

| # | Problem | Kol | Kapı | Tür |
|---|---|---|---|---|
| P01 | Tachyonik→quartic geçiş, benchmark ölçeklerinde gerçekten oluyor mu? | B4/B6 | G5, G7 | sayısal |
| P02 | `Φ→ψ` enerji aktarımı eylemden, elle tohum olmadan | B4/B10 | G5, G3 | teorik |
| P03 | Z₂ bias'ın kökeni (portal 10.7/18.0 dex ile başarısız) | B4 | G5 | teorik |
| P04 | Defekt ağı ölçeklenmesi ve bias altında yok olma | B4 | G5 | sayısal |
| P05 | Waterfall'un kuantum durumu: kesme değişimine dayanan gerilim tensörü | B3 | G5 | teorik |
| P06 | Çıkarılan tensörün korunum kusuru (yerel karşıterim ıraksaması) | B3 | G5, G3 | teorik |
| P07 | Bir-ilmek geri tepki: `⟨ψ²⟩_ren` ve `ρ_ψ`nin `Φ`yi sürmesi | B3 | G5 | teorik |
| P08 | Genişleyen arka planda yakınsamış Floquet/monodromi büyümesi | B5 | G6 | sayısal |
| P09 | Relic bolluğu **çıktı** olarak: momentum integrali, geri tepki, termalizasyon | B5 | G6 | sayısal |
| P10 | Termal-olmayan rezonansın Boltzmann evrimine bağlanması | B5/B7 | G6, G8 | teorik |
| P11 | Proxy-akışkan: `w=1/3`, `c_s²=1/3`, `σ=0` **ölçülen** çıktılar | B6 | G7 | sayısal |
| P12 | Kondensat varlığında proxy-akışkanın pertürbatif kararlılığı | B6 | G7 | teorik |
| P13 | `Γ_ψ` PTUM operatörlerinden | B7 | G8 | teorik |
| P14 | `g_*(T)` sıcaklığa bağlı, `T_reh` sonuç | B7 | G8 | sayısal |
| P15 | Tüm deşarj için BBN-uyumlu termal tarih | B7 | G8 | sayısal |
| P16 | Gözlem zinciri: açık konfig/zincir + bağımsız yeniden koşu | B8 | G9 | gözlemsel |
| P17 | Gözlemsel ayırt ediciler ve kanıtın **işareti** | B8 | G9 | gözlemsel |
| P18 | SM alanlarının çözücüde evrimleşmesi (G3'ün kalan boşluğu) | B10 | G3 | sayısal |
| P19 | UV tamamlanma, metastabil arka plan, hiyerarşi | B11 | — | teorik |
| P20 | Kanıt hijyeni: kronolojik log yerine tek makine-okunur durum kaynağı | B9 | G10 | sayısal |

**P17 hakkında dürüst not:** makalenin kendi sayıları (`Δχ² = +0.26`, `ΔAIC = +2.26`) **ΛCDM'yi hafifçe
destekliyor**. Envanter bunu bir "sorun" olarak listeliyor çünkü modelin kendi analizi modelin lehine
değildir ve bu, herhangi bir tanıtım metninden önce kayda geçmelidir.

---

## §J Çözüm sırası

`ptum_v27_analysis.py` içinde ilan edilen kenarlar + ilan edilen öncelik ile **topolojik sıralama**
(`raw/top20_v27.json`); çevrim yok (`acyclic = true`), dolayısıyla sıra tekrar üretilebilir:

```
P01 → P02 → P05 → P06 → P03 → P04 → P07 → P08 → P11 → P09
    → P10 → P12 → P13 → P14 → P15 → P16 → P17 → P18 → P19 → P20
```

Gerekçe (öncelik dosyasında ilan edilmiş): önce **merkezî iddia** (P01) ve mekanizması (P02); sonra
kuantum katmanının doğruluğu (P05, P06) — çünkü o katman olmadan hiçbir "kuantum" etiketi
kullanılamaz; sonra defekt hattı (P03, P04, P07); sonra rezonans/relic (P08, P09, P10) ve proxy-akışkan
(P11, P12); sonra reheating (P13–P15), gözlem (P16, P17), SM alanları (P18), temel sorular (P19) ve
altyapı (P20).

**Bağımsız başlatılabilirler** (hiçbir önkoşulu yok): P01, P05, P13, P18, P19, P20.
**En uzun zincir:** P01 → P02 → P03 → P04 → P11 → P16 → P17 (7 adım).

---

## §K Her problem için gereken analitik / teorik / sayısal / gözlemsel çalışma

Tam iş programı `raw/top20_v27.json` içinde problem başına dört alan olarak yazılı. Özet dağılım:

| İş türü | Baskın olduğu problemler |
|---|---|
| **Analitik** | P02 (akım türetimi), P05 (Hadamard kısa-mesafe formu), P06 (karşıterim ıraksaması), P11/P12 (kondensatın ortalama `w`, `c_s²`, `σ`), P13 (Wilson eşlemesi) |
| **Teorik** | P03 (bias kökeni), P07 (in-in öz-enerji), P10 (termalizasyon tanımı), P19 (UV/arka plan), P12 (kararlılık penceresi) |
| **Sayısal** | P01 (hacim taraması), P04 (uzaysal merdiven + bias süpürme), P08 (k-zaman yakınsaması), P09 (Boltzmann + geri tepki), P14/P15 (entropi + BBN), P18 (SM alanları), P20 (durum şeması) |
| **Gözlemsel** | P16 (yeniden koşu), P17 (öngörü/ayırt edicilik), P15 (N_eff, ışık elementleri), P13/P14 (BBN/N_eff sınırları) |

Her problem için **kapanma koşulu yanlışlanabilir** yazıldı (ör. P01: "ön-kayıtlı hacim taraması,
eşik-eşleşmiş ölçeklerde boş olmayan bir quartic bölge raporluyor ve üç bağımsız tanı — w, Q, virial —
aynı fikirde"). Yanlışlanamayan bir kapanma koşulu yazılmadı; yazılamayan problem envantere alınmadı.

---

## §L Gerçek mühendislik/nümerik olgunluk

İki eksen **ayrı** raporlanıyor; tek bir yüzde **reddediliyor** (`single_percentage_refused = true`):

**Mühendislik (ölçüldü, yüksek):** 53 test dosyası, **623 toplanan test**, 113 modül, 68 modülün testi
var, 45 modülün yalnızca eser bağlantısı var, 0 orphan, 65 modülde şema dizgesi, 8 kanıt paketi,
sabitlenmiş ve **doğrulanmış** ortam, 6/6 manifest doğrulaması, CI'da tam paket.

**Bilimsel (ölçüldü, düşük):** 10 kapının 2'si `MET` (kendi ilan edilmiş alanlarında), 4'ü `PARTIAL`,
4'ü `NOT MET`; 55 teorik unsurun **26'sı** kanıtlı, **19'u** varsayım, **7'si** çözülmemiş.

Bu iki eksen bağımsız hareket eder: bir faz mühendislik sayılarını yükseltip tek bir kapıyı
oynatmayabilir (v2.6 tam olarak böyleydi: 13 test, 5 kanıt dosyası, sıfır kapı hareketi). Bilimsel
olgunluğu yalnızca **kendi kabul testini bağımsız bir yolda geçen bir kapı** hareket ettirir.

**Mevcut olgunluk kaydı değişmedi:** `%87.5 HOLD, Δ = 0.0` — ve bu envanter onu hareket ettirmez.

---

## §M Bu fazın sınırları, ve sıradaki adım

**Sınırlar:**
1. Kapı durumları kabul matrisinden okunuyor; o matris de **append-only bir log** (3638 satır). Bir
   kapının bugünkü durumunu bulmak için sonuna kadar okumak gerekiyor. Bu bir **sorun** olarak
   kaydedildi (P20) ve bu paket onun ilk adımı: durum artık makine-okunur.
2. Kod kapsama sayıları modülün *denetlenebilir bir şeye bağlı* olduğunu söyler, fiziğinin doğru
   olduğunu değil.
3. 20 problem listesi ve kol kenarları **yargıdır**. Yalnızca iç tutarlılığı, topolojik sırası ve
   işaretçileri mekanik olarak doğrulanır. Bir problemi yanlış sıraya koyduysam, bu bir hata olur ve
   gerekçesi `ptum_v27_analysis.py` içinde ilan edilmiş önceliktedir.
4. Bu faz **hiçbir fiziksel sayı** üretmedi, yeniden türetmedi veya terfi ettirmedi.
5. Kapılar, Stage-5, G6/G8 ve olgunluk **değişmedi** (`INVARIANCE_v2.7.json`,
   `IMMUTABILITY_v2.7.json`: v2.1–v2.6 6/6 dokunulmadı).

**Sıradaki adım (§20 uyarınca):** bağımlılık sırasına göre kol yürütme. Sıra **P01 → P02** ile başlar:
quartic geçişin ön-kayıtlı hacim taraması, ardından eylemden enerji aktarımı. P01'in kapanma koşulu
yazılmış ve yanlışlanabilir; taramanın parametre ızgarası, kabul eşikleri ve negatif kontrolleri
**ölçümden önce** ilan edilecek ve CI'da doğrulanacaktır. P01 tamamlanmadan hiçbir fiziksel sonucu
P02'ye, oradan da yukarıya aktarılmayacaktır.
