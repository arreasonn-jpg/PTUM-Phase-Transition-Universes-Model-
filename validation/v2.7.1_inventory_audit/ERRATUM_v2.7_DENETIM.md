# ERRATA — v2.7 Envanterine Düzeltmeler (v2.7.1 denetimi)

**Kural:** bu dosya **hiçbir şeyi yeniden yazmaz**. `validation/v2.7_master_program_inventory/`
altındaki rapor, JSON'lar ve manifest **olduğu gibi kalır** (v2.7 manifesti denetim sırasında yeniden
doğrulandı: 7/7 paket). Buradaki her kalem: ne yanlış, doğrusu ne, hangi kanıtla, ve ne yapılmalı.

Denetim raporu: `RAPOR_v2.7.1_DENETIM.md`. Makine-okunur karşılıklar: `AUDIT_FINDINGS_v2.7.1.json`,
`raw/claims_audit_v271.json`, `raw/code_audit_v271.json`, `raw/edges_audit_v271.json`,
`raw/pointer_support_v271.json`, `raw/falsifiability_v271.json`.

---

## E1 — Kenar sayısı: 15 değil 16, ve biri eksik

**Yanlış:** v2.7 raporu §H ve `INVENTORY_v2.7.json` → `G_branch_dependencies.edges_between_branches`
"15 bağımlılık kenarı" diyor.

**Doğrusu:** kolların kendi `feeds` alanları **16** kenar ilan ediyor. Yayımlanan listede eksik olan:
**B1 → B7** (homojen arka plan, reheating hattını besler — reheating, deşarj sonrası arka planı girdi
olarak kullanır).

**Kanıt:** `raw/edges_audit_v271.json` → `declared_by_feeds` (16), `published_in_v27` (15),
`missing_from_published` = `[["B1","B7"]]`.

**Ayrıca:** B2→B3, B3→B5, B4→B7 kenarları *yargı* olarak duruyor ve gerekçeleri yazılı değil. Örneğin
kuantum renormalizasyon (B3) teknik olarak yalnızca arka plana (B1) ihtiyaç duyar; B2'ye bağımlılığı
"lineer modlar olmadan waterfall mod denklemi kurulmaz" argümanıyla savunulabilir, ama bu argüman
yazılmamış.

**Ne yapılmalı:** grafiği `feeds` alanlarından **üret** (elle ikizleme yerine). O zaman iki liste
ayrışamaz. Bu bir sonraki envanter sürümünün (v2.8) işi.

---

## E2 — Modül sayımı: rapor ile kendi eseri çelişiyor

**Yanlış (rapor):** "113 modül, 53 test dosyası, **623 test**; **68** modülün testi var, **45** modülün
yalnızca eser bağlantısı var" (`RAPOR_v2.7_ENVANTER.md` §F, §L ve "Sayılarla" paragrafı).

**Doğru (aynı commit'teki eser):** `INVENTORY_v2.7.json` → **54** test dosyası, **636** toplanan test,
**69** test+eser, **44** yalnızca eser.

**Neden:** eser, v2.7'nin kendi test dosyası (`tests/test_ptum_v27_inventory.py`, 13 test) yazıldıktan
**sonra** yeniden üretildi; rapor metni bir önceki anlık görüntüde kaldı. İki sayı da "doğru" ama farklı
ağaç durumlarına ait ve rapor bunu söylemiyor.

**Kanıt:** `raw/code_audit_v271.json` → `v27_reported` vs `INVENTORY_v2.7.json`'ın kendi değerleri;
`AUDIT_FINDINGS_v2.7.1.json` → `reproduction_of_v27.code_census_report_says / _artifact_says`.

**Ne yapılmalı:** **eserin** sayıları alıntılanmalı (69/44, 54 dosya, 636 test) ve **hangi commit'te**
ölçüldüğü yazılmalı. Genel kural: bir eser yeniden üretildiğinde ya metin de güncellenir ya da metin
anlık görüntü commit'ini açıkça taşır.

---

## E3 — "65 modülün şema bağlantısı" ifadesi fazla geniş

**Yanlış:** §F tablosu "65 modülde şema dizgesi var" diyor; §L bunu "65 şema dizgeli" diye tekrar ediyor.

**Doğrusu:** 65 modül `"schema"` **dizgesini içeriyor**; bunlardan **45'i** ayrıca JSON **üretiyor**
(`json.dump` veya `write_text`). Yani 20 modül şemayı okuyor/doğruluyor/anıyor, üretmiyor.

**Kanıt:** `raw/code_audit_v271.json` → `schema_mention: 65`, `schema_producer: 45`.

**Ne yapılmalı:** ifade "65 modül bir şema anahtarına **atıfta bulunuyor**, 45'i şemalı eser üretiyor"
şeklinde düzeltilmeli.

---

## E4 — Sınıflandırma tanımları: aynı etiket, iki anlam

**Yanlış:** v2.7 §C, "26 PROVEN" (teorik envanter) ile "PROVEN 2 · DERIVED 4 · …" (v2.6) yan yana
kullanıyor; okuyucu aynı para birimini saydığını sanıyor.

**Doğrusu:** iki farklı tanım var:

- `PTUM_THEORETICAL_INVENTORY_REPORT.md`: **PROVEN** = "Lagrangian'dan türetilmiş **+ sayısal olarak
  doğrulanmış**".
- `validation/v2.6_.../MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json` → `label_legend`: **PROVEN** =
  "cebirsel özdeşlik / temel argüman, sayısal olarak kontrol edilmiş".

**Kanıt:** `raw/claims_audit_v271.json` → `label_legends` (iki dizi birebir alıntı).

**Ne yapılmalı:** tek bir sözlük (glossary) dosyası ve her belgenin hangi sözlüğü kullandığını ilan
etmesi. O1 açık kararı (bkz. `RISKS_AND_OPEN_DECISIONS_v2.7.1.json`).

---

## E5 — İki işaretçi iddiasını desteklemiyor

**Yanlış:** v2.7 "33/33 işaretçi" derken **çözülmeyi** kastediyor; metin bunu "her iddia kaynağına
çözülebilir bir işaretçi taşır" diye sunuyor ve destek olduğu izlenimini veriyor.

**Doğrusu:** 33 işaretçinin 27'si iddiayı doğrudan destekliyor, 4'ü kısmen, 1'i yalnızca bir bölüm
numarası, **1'i konu dışı**:

- **P02 / `D1.2 The Z₂…`** — bu bölüm Z₂ bias'ının türetilmesiyle ilgilidir, Φ→ψ enerji aktarımıyla değil.
  P02'nin "elle tohum olmadan aktarım" iddiası bu işaretçiyle desteklenmiyor.
- **B7 / `D2.1`** — bir bölüm numarası; "D2.1" dizgesi geçen herhangi bir yere işaret eder.

**Kanıt:** `raw/pointer_support_v271.json` (33 kayıt, her biri tek tek sınıflandırılmış).

**Ne yapılmalı:** P02 ve B7 için gerçek metin işaretçileri konmalı (P02: enerji aktarımı integralinin
tanımı; B7: "Γ_ψ must be derived from PTUM operators" cümlesinin kendisi).

---

## E6 — İki kapanma koşulu yanlışlanamaz

**Yanlış:** v2.7 §K "her problem için kapanma koşulu yanlışlanabilir yazıldı; yanlışlanamayan problem
envantere alınmadı" diyor.

**Doğrusu:** P17 ve P19 yanlışlanamaz; P07 ve P14 ancak bir sayı ilan edilirse yanlışlanabilir:

- **P17**: "…veya envanter hiçbir şey bulunmadığını kaydeder" — ikinci dal her zaman sağlanabilir.
- **P19**: "…veya çerçeve fenomenolojik olarak etiketlenir" — aynı sorun.
- **P07**: "ölçülmüş bir bütçe" — sayı ilan edilmemiş.
- **P14**: "ayarlanmış termalizasyon verimi yok" — süreç iddiası, ölçülemez haliyle.

**Kanıt:** `raw/falsifiability_v271.json` (20 kayıt + sınıf + not).

**Ne yapılmalı:** P17 ve P19 ya yeniden yazılmalı ya da "problem" değil "program beyanı" olarak
sınıflandırılmalı. P07/P14 için eşik sayıları ön-kayıtla ilan edilmeli.

---

## E7 — §H şemasındaki yazım hatası

**Yanlış:** `RAPOR_v2.7_ENVANTER.md` §H ASCII şemasında "B4 lattice/deфект (G5)" — "defekt" sözcüğünde
Kiril harfleri karışmış (`де`).

**Doğrusu:** "B4 lattice/defekt (G5)".

**Kanıt:** doğrudan dosya; denetim betiği bunu kontrol etmiyor (metin düzeyi kusur).

**Ne yapılmalı:** bir sonraki belge sürümünde düzeltilmeli. İşlevsel etkisi yok.

---

## E8 — Bir v2.7 testi dondurulmuş sayımı canlı ağaca bağlıyor (bu denetim kendi kendini buldu)

**Kusur:** `tests/test_ptum_v27_inventory.py::test_code_coverage_is_recomputable_and_orphans_are_named`
şu üçlü eşitliği istiyor: `artifact["count"] == len(modules) == len(ROOT.glob("ptum_*.py"))`. Üçüncü
terim **o anki ağacı** ölçer; ilk ikisi **2a23014'teki anlık görüntüyü**. Dolayısıyla v2.7'den sonra kök
dizine eklenen **her** `ptum_*.py` dosyası testi kırar — bu denetimin ilk koşusunda tam olarak kırdı
(`assert 113 == 115`).

**Neden düzeltilmedi:** test dosyası `SHA256_MANIFEST_v2.7.json` içinde hash'li. Onu düzenlemek,
denetlediğim paketi değiştirmek olurdu; testi "geçsin diye" gevşetmek ise programın yasakladığı şeydir.
İkisi de yapılmadı.

**Bunun yerine:** bu denetimin iki yeni modülü kök dizine değil
`validation/v2.7.1_inventory_audit/code/` altına kondu (`ptum_v271_audit.py`, `ptum_p01_prereg.py`).
Böylece kök modül sayısı 113'te kalıyor, dondurulmuş test geçiyor, immutability korunuyor. **Gizleme
yok:** bu paketin kendi sayımı (`raw/code_audit_v271.json`) hem kök sayımı hem de yeni kodun nerede
durduğunu kaydediyor; bu errata ve rapor §B-ek kararı açıkça yazıyor.

**Ne yapılmalı (v2.8):** test, ölçtüğünü iddia ettiği şeyi ölçmeli — **anlık görüntüyü anlık görüntüyle**
karşılaştırmalı (eserin modül listesi ↔ eserin `count`) ve **anlık görüntü sonrası eklenen modülleri ayrı
bir "delta" listesinde** adlandırmalı. O zaman yeni modül eklemek testi kırmaz ama sessizce sayım dışına
da çıkamaz.

---

## Bu errata'nın kapsamadığı şeyler

Denetim raporunun §I bölümünde listelenen sınırlar burada da geçerlidir: fizik doğrulanmadı, 100 satırlık
tarama yeniden koşulmadı, zincirler olmadığı için P17 sayıları yeniden üretilemedi, işaretçi-destek ve
kenar-gerekçe sınıflandırmaları yargıdır.
