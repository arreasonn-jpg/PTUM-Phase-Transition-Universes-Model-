# v2.7.1 — Envanterin Bağımsız Denetimi (PTUM Research Master Program 1.0)

**Tarih:** 2026-12-25 · **Dal:** `arena/df1d29e2-ptum-phase-transition-universe` · **PR #37 (DRAFT)**
**Denetlenen:** `validation/v2.7_master_program_inventory/`, commit `2a23014`, CI `52093064640` (success)
**Üreten:** `ptum_v271_audit.py` · **Yeni konum:** `validation/v2.7.1_inventory_audit/`
**Kapsam:** yalnızca denetim ve P01 ön-kayıt tasarımı. **Kampanya başlatılmadı**, yeni fiziksel sonuç yok,
kapı hareketi yok, olgunluk artışı iddiası yok.

Bu denetim, envanterin **rapor metnini değil**, kaynak dosyaları ve kanıt işaretçilerini okur. Her sayı
ikinci bir yolla yeniden ölçüldü; her düzeltme ayrı bir **errata** dosyasına yazıldı, orijinal rapor ve
kanıt paketi **değiştirilmedi** (v2.7 manifesti denetim sırasında yeniden doğrulandı: `IMMUTABILITY_v2.7.1.json`).

---

## §A Ne yapıldı, nasıl

| Adım | Yöntem | Çıktı |
|---|---|---|
| Sayıların yeniden ölçümü | ikinci bir ayrıştırma/tarama yolu (v2.7 kodunu çağırmadan) | `raw/claims_audit_v271.json`, `raw/code_audit_v271.json`, `raw/edges_audit_v271.json` |
| İşaretçi denetimi | her işaretçi için dosya + birebir metin + **iddiayı destekliyor mu** | `raw/pointer_support_v271.json` |
| Kapı uzlaştırması | dört bağımsız kaynak, çelişki varsa **raporlanır** | `GATE_STATUS_RECONCILIATION_v2.7.1.json` |
| Yanlışlanabilirlik | 20 kapanma koşulunun tek tek denetimi | `raw/falsifiability_v271.json` |
| P17 sayıları | aritmetik tutarlılık + zincir dosyalarının varlığı | `raw/p17_provenance_v271.json` |
| Olgunluk | altı eksen, tek yüzde **yok** | `MATURITY_AXES_v2.7.1.json` |
| P01 ön-kayıt | 16 başlık, eşikler hash ile donduruldu | `P01_PREREGISTRATION_v1.0.json` + `.md`, `P01_PARAMETERS_AND_ACCEPTANCE_SCHEMA.json` |

---

## §B On iddianın denetimi

| # | İddia | Etiket | Bulgu |
|---|---|---|---|
| 1 | 55 teorik unsurun sınıflandırması | **MISSING_EVIDENCE** | kategorik tablo var ve toplamı 55; ama yalnızca **36/55** unsur tek tek listelenmiş. 19 sınıflandırmanın (14 PROVEN + 5 ASSUMED) madde düzeyinde dayanağı yok |
| 2 | 26 / 3 / 19 / 7 dağılımı | **VERIFIED** | 26+3+19+7 = 55; satır toplamları sütun toplamlarına eşit; aritmetik doğru |
| 3 | Sınıflandırma tanımlarının açıklığı ve tutarlılığı | **INCONSISTENT** | **aynı etiket iki farklı anlamda** kullanılıyor: teorik envanterde PROVEN = "Lagrangian'dan türetilmiş + sayısal doğrulanmış"; v2.6'da PROVEN = "cebirsel özdeşlik / temel argüman". v2.7 raporu iki sözlüğü tek bölümde yan yana koyuyor ve farkı işaretlemiyor |
| 4 | 113 modül / 68 testli / 45 eser bağlantılı / 0 orphan | **INCONSISTENT** | **rapor ile kendi eseri çelişiyor**: rapor 68/45 + 53 test dosyası + 623 test diyor; aynı commit'teki `INVENTORY_v2.7.json` 69/44 + 54 dosya + 636 test diyor. Nedeni: eser, test dosyası yazıldıktan sonra yeniden üretilmiş, metin güncellenmemiş. "0 orphan" ve "manifest-only yok" doğru |
| 5 | 65 modülün şema bağlantısı | **VERIFIED_WITH_LIMITATIONS** | 65 modülde `"schema"` dizgesi var; bunlardan yalnızca **45'i JSON üretiyor**. "Şema bağlantısı" ifadesi okuyucu/doğrulayıcı modülleri de kapsıyor |
| 6 | 33/33 işaretçinin çözülmesi **ve iddiayı desteklemesi** | **VERIFIED_WITH_LIMITATIONS** | 33/33 çözülüyor (v2.7 iddiası doğru). Destek denetimi: **27 DIRECT, 4 PARTIAL, 1 CITATION_ONLY, 1 MISMATCH**. MISMATCH: P02'nin `D1.2 The Z₂…` işaretçisi Z₂ bias'ı hakkında, Φ→ψ aktarımı hakkında değil. CITATION_ONLY: B7'nin `D2.1` işaretçisi bir bölüm numarası |
| 7 | 11 kol ve 15 kenar | **INCONSISTENT** | kollar tutarlı; **kenarlar değil**: `feeds` alanları 16 kenar ilan ediyor, yayımlanan liste 15. Eksik kenar **B1 → B7**. Ayrıca B2→B3, B3→B5, B4→B7 yalnızca gerekçe yazılırsa savunulabilir |
| 8 | 20 problemin yanlışlanabilir kapanma koşulları | **VERIFIED_WITH_LIMITATIONS** | 20/20 koşul var; **18 yanlışlanabilir**. **P17 ve P19 yanlışlanamaz** (her iki koşul da "…veya" ile her zaman sağlanabilen bir dala sahip). P07 ("ölçülmüş bir bütçe") ve P14 ("ayarlanmış verim yok") ancak bir sayı ilan edilirse yanlışlanabilir |
| 9 | P17 Δχ² / ΔAIC sayılarının yeniden üretilebilirliği | **NOT_INDEPENDENTLY_VERIFIED** | aritmetik tutarlı: 2.264 − 0.264 = 2.000 = 2·Δk ⇒ tam olarak **bir** ekstra serbest parametre; iki belge 0.26/2.26 ve 0.264/2.264 diyor (tutarlı). Ama **zincir dosyası yok** (Cobaya YAML: 0, chain: 0) ve sınır belgesi farkın "sampled minimum" farkı olduğunu söylüyor |
| 10 | Makine-okunur kabul matrisinin append-only log ile tutarlılığı | **VERIFIED_WITH_LIMITATIONS** | dört kaynak **her kapıda anlaşıyor**. Tehlike çelişki değil, **geçersiz kılınmış metin**: `PTUM_CLAIM_BOUNDARY.md` satır **2066** "Gate 4 remains **PARTIAL**" diyor; güncel durum "MET (homojen alan)". Erken duran bir okuyucu yanlış cevap alır |

**Etiket dağılımı:** `VERIFIED 1 · VERIFIED_WITH_LIMITATIONS 4 · INCONSISTENT 3 ·
NOT_INDEPENDENTLY_VERIFIED 1 · MISSING_EVIDENCE 1`.

### B-ek: bu denetimin kendi bulduğu bir test kusuru (E8)

v2.7'nin `tests/test_ptum_v27_inventory.py::test_code_coverage_is_recomputable_and_orphans_are_named`
testi, **dondurulmuş anlık görüntüyü canlı ağaca** bağlıyor:
`artifact["count"] == len(ROOT.glob("ptum_*.py"))`. Yani **her yeni kök modül bu testi kırar** — testin
docstring'i "sayım dosya sisteminden yeniden hesaplanır" dese de ölçtüğü şey "v2.7'den sonra hiçbir dosya
eklenmedi"dir. Bu, normal geliştirmeyle yaşayamayan bir kurgu.

Bu test v2.7 manifestinde **hash'lenmiş** olduğu için **değiştirilmedi** (değiştirmek, denetlediğim
paketi değiştirmek olurdu). Bu yüzden bu denetimin kodu `validation/v2.7.1_inventory_audit/code/`
altında duruyor: kök modül sayısı 113 kalıyor, dondurulmuş test geçiyor, **ve yeni kod sayımın dışına
saklanmıyor** — sayımı bu paket açıkça kaydediyor. Doğru düzeltme v2.8 envanterinindir: test
**anlık görüntüyü anlık görüntüyle** karşılaştırmalı, canlı ağaçla değil.

---

## §C Sınıflandırma ve kanıt izlenebilirlik tablosu

| İddia | Ölçüm (ham dosya) | Ölçülen | Etiket |
|---|---|---|---|
| Toplam 55 | `raw/claims_audit_v271.json` → `table_totals` | 26/3/19/7, toplam 55 | VERIFIED |
| Madde düzeyi | aynı dosya → `enumerated_total` | 36 listelenmiş, **19 eksik** | MISSING_EVIDENCE |
| Etiket sözlüğü | `raw/claims_audit_v271.json` → `label_legends` | iki farklı PROVEN tanımı | INCONSISTENT |
| Modül sayımı | `raw/code_audit_v271.json` | 113 kök modül; rapor 68/45, eser 69/44, yeniden sayım 69/44 | INCONSISTENT |
| Şema | aynı dosya → `schema_mention` / `schema_producer` | 65 / 45 | VERIFIED_WITH_LIMITATIONS |
| İşaretçiler | `raw/pointer_support_v271.json` | 33 çözüldü; 27 DIRECT, 4 PARTIAL, 1 CITATION_ONLY, 1 MISMATCH | VERIFIED_WITH_LIMITATIONS |
| Kenarlar | `raw/edges_audit_v271.json` | `feeds` 16, yayımlanan 15, eksik B1→B7 | INCONSISTENT |
| Yanlışlanabilirlik | `raw/falsifiability_v271.json` | 18 yanlışlanabilir, 2 değil, 2 zayıf | VERIFIED_WITH_LIMITATIONS |
| P17 | `raw/p17_provenance_v271.json` | Δk = 1, zincir yok | NOT_INDEPENDENTLY_VERIFIED |
| Kapılar | `raw/gate_reconciliation_v271.json` | 10/10 kaynak uyumu; 1 geçersiz kılınmış metin | VERIFIED_WITH_LIMITATIONS |

---

## §D v2.7 sayılarının yeniden üretimi

| v2.7 iddiası | Yeniden ölçüm | Sonuç |
|---|---|---|
| Kapı sayımı 2 MET / 4 PARTIAL / 4 NOT MET | 2 / 4 / 4 | **aynı** |
| Teorik toplamlar 26/3/19/7 | 26/3/19/7 | **aynı** |
| 33/33 işaretçi çözülüyor | 33/33 | **aynı** |
| 113 modül, 0 orphan | 113, manifest-only 0 | **aynı** |
| Modül sınıflandırması 68/45 | 69/44 (eser ve yeniden sayım) | **farklı** (bkz. §B#4) |
| 11 kol / 15 kenar | 16 kenar ilan edilmiş | **farklı** (bkz. §B#7) |

Kısaca: **v2.7'nin bütün *ölçümleri* yeniden üretildi; iki *iç tutarsızlık* bulundu** — biri rapor ile
kendi eseri arasında (modül sayımı), biri kollar ile kenar listesi arasında.

---

## §E Kapı durumu uzlaştırması

Dört kaynak: (i) kabul matrisi, (ii) kabul belgesinin **son** açık durum ifadesi, (iii) sınır belgesinin
son ifadesi, (iv) v2.5/v2.6/v2.7 eserleri. **On kapının onunda da kaynaklar anlaşıyor:**

| Gate | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Durum | MET¹ | PARTIAL | PARTIAL | MET¹ | NOT MET | NOT MET | NOT MET | PARTIAL | NOT MET | PARTIAL |

¹ kendi ilan edilmiş alanında (klasik ağaç seviyesi EFT / homojen deşarj-sonrası arka plan).

**Çelişki yok; fakat bir tehlike var:** `PTUM_CLAIM_BOUNDARY.md` satır 2066 "Gate 4 remains **PARTIAL**"
diyor ve bu ifade açıkça geri alınmamış. Append-only log'un doğası gereği eski metin duruyor; §9'u
("Historical results that must not be reused") okuyucuyu uyarıyor ama bir `grep` bunu görmez. Bu, P20'nin
gerekçesini **somut bir satır numarasıyla** doğruluyor. Düzeltme bu denetimin işi değil (P20); kayıt altına
alındı.

---

## §F Olgunluk: altı eksen, tek yüzde yok

`MATURITY_AXES_v2.7.1.json`. Tarihsel **%87.5 HOLD Δ0.0** kaydı *olduğu gibi korunuyor* ve bir
**mühendislik** rakamı olarak etiketleniyor. Yanına altı ayrı eksen konuyor ve **hiçbiri tek bir yüzdeye
indirgenmiyor** (`single_percentage: null`):

| Eksen | Değer | Dayanak |
|---|---|---|
| 1 Mühendislik/yazılım | **yüksek** | 113 modül, 54 test dosyası, 636 test, sabitlenmiş ortam, 8 kanıt paketi, 7/7 manifest doğrulandı |
| 2 Matematiksel tutarlılık | **kısmi** | v2.6: 2 PROVEN + 4 DERIVED; korunum özdeşliği 8.9e−14 — ama çıkarılan tensörün gerçek artığı lhs'in 1106 katı ve kesme ile ıraksıyor |
| 3 Fiziksel türetim | **düşük** | 26/55 kanıtlı; 19 varsayım; 19 unsur madde düzeyinde listelenmemiş |
| 4 Nümerik doğrulama | **karışık** | 2 kapı MET (alan sınırlı), 4 PARTIAL, 4 NOT MET; 100 satırlık yakınsama kanıtı var |
| 5 Bağımsız yeniden üretilebilirlik | **düşük** | Gate 9 NOT MET; ağaçta 0 Cobaya config, 0 zincir; v2.6'nın ikinci yolu yoğunluğu çözemedi |
| 6 Gözlemsel test edilebilirlik | **modelin kendi sayılarıyla zayıf** | Δχ² +0.26, ΔAIC +2.26 (Δk=1), ΔN_fluid < 0.31 — hepsi yazar-bildirimi, bağımsız yeniden koşu yok |

Ortalama alınmadı, çünkü altı eksen **aynı birimde değil**: biri yükselirken diğeri düşebilir ve tarihsel
%87.5 bir mühendislik rakamıdır. Ortalama, bu programın yasakladığı "ilerleme görüntüsü"nü üretirdi.

---

## §G Düzeltmeler (errata)

Ayrı dosya: **`ERRATUM_v2.7_DENETIM.md`** — 8 kalem (E1–E8). E8 bu denetimin **kendi** bulduğu test
kusurudur ve nasıl ele alındığını (test düzenlenmedi, kod kök sayımın dışına yerleştirildi, karar
gizlenmedi) açıkça yazar. Orijinal rapor ve eser **değiştirilmedi**; errata
yalnızca neyin yanlış olduğunu, doğrusunu ve hangi kanıtla olduğunu yazar.

---

## §H P01 hazırlık durumu

**`DESIGNED_NOT_RUN`.** Ön-kayıt tamamlandı (`P01_PREREGISTRATION_v1.0.json/.md`), eşik bloğu
`fd233d2befde5952…` hash'i ile donduruldu, 190 satırlık ızgara (90 birincil sıfır-tohum + 100 kontrol
kolu) ve 7 eşik ilan edildi. **Hiçbir kampanya başlatılmadı** ve P01'in tasarımı, P01'in bilimsel olarak
doğrulandığı anlamına **gelmez**.

**P01'in en önemli açığı kayda geçti:** analitik pompa sınırı (O4) henüz **türetilmedi**. O olmadan boş bir
tarama sonucu **FALSIFIED değil, NOT_FOUND** sayılır. Bu, ön-kayıt belgesinde eşik listesinde `UNRESOLVED`
olarak duruyor.

---

## §I Bu denetimin sınırları — neyi doğrulayamadı

1. **Fiziği doğrulamadı.** Belgelerin *ne dediğini* ve *sayıların tutarlı olduğunu* denetledi; belgelerin
   *doğru olduğunu* değil. 100 satırlık tarama yeniden koşulmadı (kampanya yasağı).
2. **Teorik envanterin sınıflandırmasını madde düzeyinde doğrulayamadı**, çünkü 19 madde listelenmemiş.
3. **P17'nin sayılarını yeniden üretemedi**, çünkü zincirler ağaçta yok.
4. **İşaretçi "destek" sınıflandırması yargıdır.** Kural (`DIRECT/PARTIAL/CITATION_ONLY/MISMATCH`) ve
   her bir atama `raw/pointer_support_v271.json` içinde görünür; başka bir okuyucu bir-ikisini farklı
   sınıflandırabilir. Mekanik olan tek şey: her işaretçinin çözülmesi.
5. **Kenar gerekçeleri yargıdır.** B2→B3 gibi kenarların gerekliliği tartışmalıdır; yayımlanan her kenar
   `ptum_v27_analysis.py` içinde görünür ve toplu olarak değiştirilebilir.
6. Kapı durumları **ağaçtaki belgelerden** okundu; CI'da koşan bir kabul testi yoktur (P20 kapanana kadar
   olmayacak).

---

## §J Değişmeyen sınırlar

PR #36 OPEN · PR #37 DRAFT · Gate 5 `NOT MET` · Gate 6 `NOT MET` · Gate 8 `PARTIAL` · Stage-5 `CLOSED` ·
G6 relic `NOT_AVAILABLE` · G8 `OPEN` · tarihsel olgunluk `%87.5 HOLD Δ0.0` · v2.1–v2.7 paketleri
dokunulmadı (7/7 doğrulandı) · **kampanya başlatılmadı** · yeni fiziksel sonuç yok.
