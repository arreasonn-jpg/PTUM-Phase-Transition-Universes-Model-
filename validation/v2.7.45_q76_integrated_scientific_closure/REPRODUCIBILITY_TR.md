# Q76 — Yeniden Üretilebilirlik

## 1. Ortam

```
python          3.11 (.venv_q73/bin/python)
numpy           2.4.6
scipy           1.17.1
sympy           1.14.0
mpmath          1.3.0
pytest          9.2.0
```
Yardımcı araç gerekmez: `pdfinfo`, `pdftotext` veya harici servis
kullanılmamıştır. GitHub erişimi yalnızca salt-okunur `gh api`'dir ve Q76'nın
sayısal sonuçlarının hiçbiri ona bağlı değildir.

## 2. Çalıştırma sırası

```bash
cd validation/v2.7.45_q76_integrated_scientific_closure

# 0) ön-uçuş provenans kaydı (yalnız okur, hiçbir şeyi değiştirmez)
.venv_q73/bin/python engines/ptum_q76_preflight.py

# A) renormalizasyon (sembolik, ~2 s)
.venv_q73/bin/python engines/ptum_q76_renormalization.py

# B/C/D) arka plan + geri tepme + UV/IR + enerji aktarımı  (~30-45 dakika)
.venv_q73/bin/python engines/ptum_q76_workstreams.py

# E) kanıt zinciri / bağımsızlık / provenans
.venv_q73/bin/python engines/ptum_q76_provenance.py

# F) birleşik bilimsel karar
.venv_q73/bin/python engines/ptum_q76_decision.py

# bağımsız testler
.venv_q73/bin/python -m pytest tests/ -q
```

Yol bağıl verilmiştir; her motor `cwd`'yi kendi konumundan hesaplar ve depo
kökünü üç seviye yukarı bulur.

## 3. Çalışma süresi (ölçülen)

| motor | süre |
|---|---|
| `ptum_q76_preflight.py` | ~2 s |
| `ptum_q76_renormalization.py` | ~2 s |
| `ptum_q76_workstreams.py` | **991 s (ölçülen, son koşu)** — en pahalı adım: 4 farklı k ızgarasında 3 + 3 + 61 + 61 + 200 mod ODE çözümü |
| `ptum_q76_provenance.py` | < 1 s |
| `ptum_q76_decision.py` | < 1 s |
| pytest | 169 s (29 test) |

**Not:** `ptum_q76_workstreams.py` içindeki C2 yakınsama bloğu pahalıdır çünkü
her ızgarada tam mod ODE'sini yeniden çözer. Bu, "aynı kodu tekrar koşmak"
değildir: her ızgara farklı momentum düğümleri içerir, dolayısıyla farklı
uygulama noktaları test edilir.

## 4. Determinizm

* **RNG yok.** Q76 motorlarının hiçbirinde `np.random` veya `random` yoktur.
  Sabitlenecek bir seed yoktur (`test_no_random_number_generator_is_used`).
* **Bayt-eşit tekrar.** `ptum_q76_renormalization.py` iki kez koşulduğunda
  `Q76_A1_OPERATORS.json` bayt-eşit olur
  (`test_renormalization_engine_is_deterministic`).
* Yüzen nokta toplamı sıraya duyarlıdır; bu yüzden determinizm *aynı*
  scipy/numpy sürümüyle koşulur. Sürüm değişirse son anlamlı basamaklar
  değişebilir; büyüklük sırası değişmez.

## 5. Kanıt dosyaları ve hash'leri

Her Q76 kanıt dosyasının SHA256'sı otomatik olarak
`evidence/Q76_E5_REPRODUCIBILITY.json` içine yazılır (33 kanıt dosyası).
Paket manifesti `SHA256SUMS` bu JSON'ları da kapsar: **52 dosya, 52 OK**.

Doğrulama:

```bash
cd validation/v2.7.45_q76_integrated_scientific_closure
sha256sum -c SHA256SUMS          # 52/52 OK
```

`manifests/Q76_MANIFEST.json` aynı 52 dosyayı yol + SHA256 + bayt olarak
makine okunur biçimde listeler ve `SHA256SUMS` ile tutarlıdır. Manifestin
kendisi ve `SHA256SUMS` kendi listelerine dahil edilmemiştir.

## 5b. Doğrulama durumu (ayrı ayrı raporlanır)

| ne | sonuç |
|---|---|
| motor kontrol kayıtları | A **14/14** · BCD **23/23** · E **7/7** · F **5/5** = **49** kontrol, 0 FAIL |
| bağımsız testler | `pytest tests/ -q` → **29 passed** |
| paket bütünlüğü | `sha256sum -c SHA256SUMS` → **52/52 OK** |
| CI | Q76 için **koşulmadı**; hiçbir CI sonucu iddia edilmiyor |
| yeniden üretim | son iki düzeltmeden (D3 ayrıştırması, B4 metni) etkilenen JSON'lar aynı motor koşusunda yeniden üretildi — ayrı bir "eski kanıt" değildir |

**Kapanış durumu: `PARTIAL`.** On iki kapanış ölçütünün hepsi raporlandı ve
makine okunur kanıtla desteklendi; ancak iki ölçüt hesaplamayla karşılanamaz:
(i) `c_ψ` uyuşmazlığı **kesin olarak teşhis edildi ama fiziksel olarak
çözülmedi** (PTUM'da fiziksel çıpa yoktur), (ii) fiziksel öngörü **elde
edilmedi**.

## 6. Kanıt şeması

* Bütün JSON'lar UTF-8, `indent=1`, `sort_keys=True` ile yazılır.
* Hiçbir JSON'da `NaN` veya `Infinity` bulunmaz
  (`test_evidence_json_schema`).
* Her `*_CHECKS.json` şu alanları taşır: `checks`, `pass`, `fail`, `rows`;
  `rows` her biri `{id, pass, message}` olan satırlardan oluşur.
* Her kontrol kaydı için: **test ID, test edilen iddia, girdi, beklenen
  davranış, gerçek sonuç, tolerans, PASS/FAIL, bilimsel anlam** (son ikisi
  `message` içinde açıkça yazılıdır).

## 7. Bilinen yavaşlık ve nasıl kısaltılır

C2'yi hızlandırmak için mod ODE'si ızgaralar arasında paylaşılabilir **ancak bu
yakınsama testinin anlamını bozar**: ızgara yakınsaması ancak düğümler
değiştiğinde ölçülür. Q76 bu yüzden yavaş yolu bilinçli olarak seçti.
Yalnızca hızlı bir doğrulama gerekiyorsa:

Q76'da böyle bir kısayol **yoktur** ve eklenmemiştir. `ptum_q76_workstreams.py`
içinde `Q76_FAST` benzeri hiçbir ortam değişkeni okunmaz.
