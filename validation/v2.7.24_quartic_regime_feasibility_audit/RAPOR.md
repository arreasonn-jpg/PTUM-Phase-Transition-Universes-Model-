# PTUM — Quartic Rejim Fizibilite Denetimi (QFA v1.0)

**Paket:** `validation/v2.7.24_quartic_regime_feasibility_audit/`
**Araştırma sorusu:** PTUM'un kanonik yüksek ölçekli eşik eşleşmeli parametre bölgesinde,
fiziksel olarak tanımlı başlangıç koşulları ve mevcut model parametreleri altında
**sürdürülebilir quartic rejime** ulaşılabilen bir parametre penceresi var mı?

**Kısa cevap:** **Hayır** (taranan kanonik bölgede). Sonuç iki bağımsız **analitik** nedene
dayanır ve nümerik tarama bunları doğrular. Model denklemleri mekanizmayı **destekler**;
sorun denklemde değil, parametre bölgesindedir.

---

## 1. Yöntem (özet)

1. **Provenans:** 10 önceki paket manifesti, `main.tex` hash'i, 10 quartic ham kanıt dosyası
   SHA-256 ile kaydedildi (hepsi doğrulandı, 0 uyuşmazlık).
2. **Kanonik tanım:** hareket denklemi, potansiyel, quartik kriter, geçerlilik koşulları ve
   eşik ilişkisi main.tex'ten **20 birebir çapa** ile yeniden çıkarıldı.
3. **Analitik fizibilite:** enerji integrali, genlik formülü, kick gereksinimi, sönüm eşiği
   ve kritik `V₀` türetildi.
4. **Boyutsuzlaştırma:** `x = ψ/ψ₀`, `τ = μt`, `h = H/μ` ⇒ `x'' + 3hx' − x + x³ = 0`;
   denklem `λ_ψ`'den **bağımsızdır**.
5. **Tarama:** 7 `V₀` × 7 `x₀` × 6 `v₀` = **294 satır** (+42 Minkowski, +9 azalan-`H`,
   +3 `λ_ψ` ölçekleme), her satırda solver ayarları kayıtlı, başarısız çözüm yok.
6. **Yakınsama:** 3 integratör (DOP853/RK45/Radau) × 3 tolerans × 3 ızgara × IC
   pertürbasyonu; hepsi aynı sınıflandırmayı verdi.
7. **Negatif sonuç analizi:** 6 mekanizma ayrı ayrı sınıflandırıldı.
8. **Karar:** çok etiketli (kanonik + benchmark ayrı).

## 2. Tamamlananlar

### 2.1 Analitik sonuçlar

| sonuç | ifade |
|---|---|
| quartik baskınlık eşiği | `R₄ = Q/(Q+2) > 1/2 ⟺ Q > 2 ⟺ |x| > √2` |
| enerji integrali | `x_max² = 1 + √((x₀²−1)² + 2v₀²)` |
| doğal IC (eşik sonrası) | `x₀ = v₀ = 0 ⇒ x_max = √2`, `R₄ = 1/2` **tam sınır** |
| kick gereksinimi | `x_max = k√2 ⇒ v₀ = √((e−1)/2)`, `e = (2k²−1)²`; `k = 1.5 ⇒ v₀ = 2.372` |
| sönüm eşiği | `3H_c/(2μ) > 1 ⇒` eşikte salınım yok; kritik `V₀ = 5.444×10^62 GeV⁴` |
| enerji bütçesi | Φ'nin kinetik enerjisi gerekenden `~10^12` kat büyük ⇒ **enerji bağlayıcı değil** |

### 2.2 Bağımsız yeniden üretilen (kayıtlı) sonuçlar

| nicelik | yeniden hesap | kayıtlı | fark |
|---|---|---|---|
| `3H_c/(2μ)` | **4.2858** | 4.29 | −0.10% |
| `3H_{c,V}/(2μ)` | **3.4994** | 3.50 | −0.02% |
| `3H_*/(2μ)` | **25.21** | ~25 | +0.8% |
| yüksek ölçek quartik satır | **0/42** | 0/50 | uyumlu |
| düşük ölçek quartik satır | **13/42** | 5/50 | aynı karakter |
| `w_ψ` (düşük ölçek) | **0.346–0.378** | 0.372–0.374 | tepe değer birebir |
| `H/ω` (düşük ölçek) | **6.7×10⁻⁵–1.1×10⁻⁴** | 6.9×10⁻⁵–7.0×10⁻⁵ | aynı mertebe |

Eski kayıtlardaki `μ = 1e13` varsayımı nedeniyle "kritik `V₀ = 1.58×10^63`" değeri kanonik
`μ = 1.4107×10^12` ile **`5.444×10^62`** olur; bu bir çelişki değil, farklı parametre
noktasıdır.

### 2.3 Sayısal tarama ve yakınsama

| `V₀` | QUARTIC | OVERDAMPED | INSUFFICIENT | NON_QUARTIC |
|---|---|---|---|---|
| `1e56` | **13** | 0 | 9 | 18 |
| `1e58` | **8** | 0 | 15 | 17 |
| `1e59` | **6** | 0 | 14 | 20 |
| `1e60` | **0** | 0 | 20 | 20 |
| `1e62` | **0** | 0 | 4 | 36 |
| `1e63` | **0** | 0 | 40 | 0 |
| `1e64` | **0** | **40** | 0 | 0 |

(Her `V₀` için kalan 2 satır `NO_OSCILLATION_FIXED_POINT` ve `TRIVIAL_ZERO_SEED_INVARIANT`'tır;
ikisi de salınım üretmez.)

Yakınsama: 3 solver aynı sınıf (`max ΔQ/Q ≤ 1.4×10⁻⁸`), tolerans/ızgara/IC kararlı,
`h = 0`'da enerji korunumu `9.5×10⁻⁹`, analitik genlik formülüyle uyum `1.0×10⁻⁸`.

## 3. Kalanlar

1. **Eksik fiziksel parametreler:** `E_th` sayısal değeri main.tex'te **yok**;
   `λ_ψ` ve `m_ψ` yalnızca mertebe düzeyinde veriliyor.
2. **İncelenmemiş parametre bölgeleri:** `x₀ > 5ψ₀`, `v₀ > 8μψ₀`, `τ > 40μ⁻¹`,
   `λ_ψ ≠ 0.1`, inhomojen modlar, kuantum vakum seed'i.
3. **Çözülemeyen mekanizma sorunları:** `Φ → ψ` enerji aktarım kanalı modellenmedi;
   `Φ`'nin gerçek (donmamış) evrimi ve backreaction yok. Bu nedenle "kanal yok" da
   "kanal var" da iddia edilmiyor.

## 4. Karar

* **Quartic rejim kanonik yüksek ölçekte aktive oluyor mu?** **Hayır.**
  `V₀ = 10^64 GeV⁴` noktasında 42/42 satır quartik değil ve **hiçbiri salınmıyor**
(40 `OVERDAMPED_NO_OSCILLATION` + 1 sabit nokta + 1 invariant).
* **Aktivasyon için gerekli fiziksel koşullar:** (i) `|ψ| > √2ψ₀` (yani `R₄ > 1/2`),
  (ii) `ω > H`, (iii) `h = H/μ ≲ 2.8×10⁻²` (tarama sonucu), (iv) modellenmemiş bir
  `Φ→ψ` enerji aktarım kanalı.
* **Threshold matching ile uyumlu pencere var mı?** **Yok.** Eşik sonrası doğal durum
  `(ψ, ψ̇) = (0, 0)` tam olarak sınırda (`R₄ = 1/2`) kalır; ek enerji threshold matching'den
  gelmez.
* **Sonuç kanonik mi, benchmark mı?** Kanonik **benchmark noktasına** aittir
  (`CANONICAL_BENCHMARK_HIGH_SCALE`) ama PTUM'un fiziksel kanıtı **değildir**; pencere
  iddiaları (`V₀ ≲ 1e59`) **koşullu benchmark**'tır.
* **Nümerik güvenilirlik:** **Yüksek** (3 solver, 3 tolerans, 3 ızgara, IC pertürbasyonu).
* **Negatif sonuç hangi mekanizmaya bağlanıyor?** İki bağımsız analitik nedene:
  **M1 Hubble damping** (`3H_c/(2μ) = 4.286`) ve **M2 doğal IC'nin `R₄ = 1/2` sınırında
  kalması**. M3 (yetersiz kick) katkıda bulunur, M4 (threshold uyumsuzluğu) yapısaldır,
  M5 (kanonik girdi eksikliği) iddianın kapsamını sınırlar, **M6 (denklemler desteklemiyor)
  reddedilir**.

## 5. Proje etkisi

| kalem | durum |
|---|---|
| Gate 5 / 6 / 9 | **NOT MET** (değişmedi) |
| Gate 8 | **PARTIAL** (değişmedi) |
| Stage-5 | **CLOSED** (değişmedi) |
| P01 | **NOT STARTED** (değişmedi) |
| PR #36 / #37 | **OPEN / DRAFT** (merge yok) |
| yeni Stage-5 kampanyası | **başlatılmadı** |
| Q56 | **başlatılmadı — ertelenmeli** |

* **Q56 için sağlanan ön koşullar:** quartik rejimin kanonik yüksek ölçekte **olmadığı**
  taranan aralıkta gösterildi; Q56'nın varsayacağı `w_ψ = 1/3` arka planı bu bölgede
  **desteklenmiyor**.
* **Q56 bağımsız sürdürülebilir mi?** Hayır — önce kanonik sayısal parametreler, enerji
  aktarım kanalı ve kuantum seed hesabı gerekir.
* **Sonraki tek araştırma görevi:** **`Q57-PHI_TO_PSI_ENERGY_TRANSFER_CHANNEL`**.

## 6. Olgunluk (tek yüzdeye indirgenmedi)

| eksen | skor | dayanak |
|---|---|---|
| Yazılım / provenance | **%100** | 10 manifest, 20 çapa, ASCII modül, manifest + test |
| Nümerik doğrulama | **%90** | 3 solver × 3 tolerans × 3 ızgara; eksik: kuantum seed, inhomojen mod |
| Teorik kapanış | **%70** | kriter + enerji integrali + sönüm eşiği türetildi; eksik: aktarım kanalı |
| Fiziksel geçerleme | **%0** | kanonik yüksek ölçekte quartik rejim **kanıtlanmadı** |

## 7. Testler (yerel ve CI AYRI)

* **Yerel (`/tmp/q56venv`):** `tests/test_ptum_qfa_quartic_regime_feasibility.py` →
  **133 passed**; tam `tests/` suite → **2188 passed, 1 skipped, 1 failed**. Tek hata
  `test_manifest_verifies` idi: MD'ler manifest üretildikten **sonra** düzenlendiği için
  hash bayatlamıştı; manifest yenilendi ve hata giderildi (yenileme sonrası QFA dosyası
  **133 passed**). `v2.7.4_energy_transfer_audit/` mutasyonu `git checkout --` ile geri alındı.
* **CI (ayrı):** run **52799926532** (sha `0db2cca`) 82 dk `queued` kaldıktan sonra yeni commit
  tarafından **supersede edilip `cancelled`** oldu; run **52814491756** (sha `b1add26`) 50+ dk
  **`queued`** kaldı ve hiçbir iş başlamadı. `python-regression` **çalışmadı**. Bu bir
  **altyapı/runner kuyruğu gecikmesidir**, bilimsel başarısızlık **değildir** — ancak CI
  **doğrulanmamıştır** ve paket "CI-yeşil" ilan **edilmemiştir**; yerel sonuçlar CI sonucu
  yerine geçmez. (Önceki dal run'ları `52746298916` ve `52748461628` success idi; onlar Q55
  commit'lerine aittir ve bu paketi kapsamaz.)

## 8. İlke

Bu araştırmanın amacı quartic rejimi **mutlaka bulmak** değildi; PTUM'un yüksek ölçekli
mekanizmasının mevcut denklemler ve kanonik parametreler altında çalışıp çalışmadığını en
yüksek bilimsel kesinlikle belirlemekti. Sonuç **negatiftir** ve negatif sonuç burada
**başarısızlık değil**, mekanizma atfı olarak raporlanmıştır (`NEGATIVE_RESULT_ANALYSIS.md`).
