# O4.5 — Provenance ve Depo Bütünlüğü Denetimi

**Bu dosya bilimsel sonuç içermez.** Yalnızca `a47c499` commit'inin `deae053` devamı olduğunu
ve O4–O4.4.3 kanıtının bozulmadığını denetler. Bilimsel sonuçlar `RAPOR_O45_BILIMSEL_KAPANIS.md`
ve diğer raporlardadır.

**Karar:** `TAM DOGRULANDI` · git erişimi: True

---

## 1. Parent ilişkisi

| Kontrol | Beklenen | Gözlenen | Sonuç |
|---|---|---|---|
| HEAD | `a47c49994781…` | `a47c49994781…` | True |
| Ebeveyn | `deae05331302…` | `deae05331302…` | True |

Yöntem: `git cat-file -p <head>` çıktısındaki `parent` satırı okunur. Bu yöntem **ebeveyn
nesnesi olmadan** da çalışır (sığ klonda güvenlidir).

**Sonuç:** `a47c499`, `deae053`'ün doğrudan çocuğudur — araya başka commit girmez.

## 2. Değişiklik kapsamı

Karşılaştırma: `deae053..a47c499`

| Tür | Sayı | Beklenen |
|---|---|---|
| Eklenen (A) | **34** | 34 |
| Değişen (M) | 0 | 0 |
| Silinen (D) | 0 | 0 |
| Diğer | 0 | 0 |

Beklenen dizinlerin dışında kalan dosya: **0**.

Dağılım: 33 dosya `validation/v2.7.9_o443_canonical_seed_closure/` altında, 1 dosya
`tests/test_ptum_o443_canonical.py`. Başka hiçbir yola dokunulmadı.

## 3. "372 tracked dosya" neden göründü?

Bu bir O4.4.3 etkisi **değildir**; sandbox klonunun sığ olmasının sonucudur.

| Ağaç | Dosya sayısı |
|---|---|
| `55668f0` (taban commit) | **208** |
| `deae053` (O4.4.2 ucu) | **580** |
| `a47c499` (O4.4.3 ucu) | **614** |

- Sandbox deposu `55668f0`'da `depth=1` sığ klondu. Dalın O4–O4.4.2 commit'lerinin dosyaları
  **diskte vardı** (anlık görüntüden geri yüklendi) ama **git index'inde yoktu**.
- Dal gerçek ucuna fast-forward edilince bu dosyalar "yeni tracked" gibi göründü.
- Fark tam olarak `580 − 208 = 372` dosyadır ve
  bunların tamamı **O4.4.3 öncesi** commit'lerde eklenmiştir:
  `2a23014, a6397b2, 2a47c64, 55eecba, c9d5ba4, 903a4f9, 9c00136, 2625240, deae053`.
- `a47c499` bunlara yalnızca **34** dosya ekledi.

Yani "372" sayısı dalın O4.4.3 öncesi katkısıdır; O4.4.3'ün katkısı 34'tür.

## 4. Kanıt paketlerinin hash bütünlüğü

Her paketin kendi `SHA256_MANIFEST_*.json` dosyası bağımsız olarak yeniden hesaplandı:

| Paket | Manifest | Kayıt | Uyuşmazlık |
|---|---|---|---|
| `v2.7.1_inventory_audit` | `SHA256_MANIFEST_v2.7.1.json` | 22 | **0** |
| `v2.7.2_analytic_pump_bound` | `SHA256_MANIFEST_O4.json` | 24 | **0** |
| `v2.7.3_mathieu_floquet_audit` | `SHA256_MANIFEST_O41.json` | 20 | **0** |
| `v2.7.4_energy_transfer_audit` | `SHA256_MANIFEST_O42.json` | 24 | **0** |
| `v2.7.5_o43_independent_falsification` | `SHA256_MANIFEST_O43.json` | 20 | **0** |
| `v2.7.6_o44_damped_nonautonomous_audit` | `SHA256_MANIFEST_O44.json` | 19 | **0** |
| `v2.7.7_o441_background_consistency` | `SHA256_MANIFEST_O441.json` | 26 | **0** |
| `v2.7.8_o442_quantitative_closure` | `SHA256_MANIFEST_O442.json` | 28 | **0** |
| `v2.7.9_o443_canonical_seed_closure` | `SHA256_MANIFEST_O443.json` | 32 | **0** |
| `v2.7_master_program_inventory` | `SHA256_MANIFEST_v2.7.json` | 11 | **0** |

**Toplam:** 10 paket, 226 dosya kaydı,
**0 uyuşmazlık**. Sonuç: `all_match = True`.

Bu, O4 (v2.7.2) → O4.4.3 (v2.7.9) zincirindeki hiçbir kanıt dosyasının sonradan
değiştirilmediğini gösterir. v2.7.4'ün ayrıca O4.4.3 tarafından **hiç** değiştirilmediği
doğrulandı: 0 dosya.

## 5. Çalışma ağacı

| Ölçüm | Değer |
|---|---|
| Ham `git status` satırı | 1 |
| Bu paketin kendi dosyaları dışında beklenmeyen satır | **0** |

## 6. CI ve PR başlıkları

| Öğe | Değer |
|---|---|
| CI (a47c499) | koşu **52495641570**, sonuç **success** |
| CI (deae053) | koşu **52475774265**, sonuç **success** |
| İş akışı | `PTUM scientific regression tests` |
| PR #36 | OPEN (draft değil) |
| PR #37 | OPEN, **DRAFT** |

> Not (kitap tutma): PR #37 başlığı v2.1'den kalmadır ve bu hattın içeriğini yansıtmaz.
> PR gövdesi güncel tutulmuştur; başlık yeniden adlandırması bu paketin kapsamı dışındadır
> ve **dokunulmamıştır**.

## 7. Beklenmeyen dosya değişikliği var mı?

**Hayır.**
- `a47c499` yalnızca 34 yeni dosya ekler, hiçbir dosyayı değiştirmez veya silmez.
- `validation/v2.7.4_energy_transfer_audit/` değişmemiştir.
- 10 paketin 226 kaydı birebir eşleşir.
- Donmuş girdiler değişmemiştir: `ptum_task1_simulation.py` ve
  `P01_PREREGISTRATION_v1.0.json` SHA256 kapısı **geçti**
  (True / True).

## 8. Denetim kararı

| Alan | Sonuç |
|---|---|
| Parent ilişkisi | **DOĞRULANDI** |
| Değişiklik kapsamı | **34 ekleme, 0 değişiklik, 0 silme** |
| 372 dosyanın açıklaması | **sığ klon artefaktı, O4.4.3 ile ilgisiz** |
| Kanıt bütünlüğü | **226/226 eşleşti** |
| Beklenmeyen değişiklik | **yok** |
| Genel | **TAM DOGRULANDI** |

Bu denetim **bilimsel bir sonuç değildir**; bilimsel kararlar ayrı raporlardadır.
