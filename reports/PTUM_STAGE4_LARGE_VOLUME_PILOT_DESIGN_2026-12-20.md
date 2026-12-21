# PTUM Stage-4 — Adım-5: Büyük Hacimli bias=0 Pilot + Doku Tanısal Ölçümleri

**Tarih:** 2026-12-20 · **Durum:** donmuş (bu belge çalıştırmadan ÖNCE yazıldı; eşik/tanım
değişikliği bundan sonra yalnızca tarihli ek belgeyle yapılabilir — tasarım §8)
**Önceki belgeler:** `PTUM_STAGE4_GEOMETRIC_CALIBRATION_DESIGN_2026-12-19.md` (§4/§5/§6/§8),
Adım-3 pilot raporu, Adım-4 `ESTIMATOR_RECONCILIATION_2026-12-19.md` (E1–E5).

##0. Kapsam ve bağlayıcı kararlar

- **L=8 kolu ölçeklenme kanıtı olarak kullanılmaz** (kullanıcı kararı,2026-12-20):
  Adım-3'te box-lock1.00 + ağ-sürdürülebilirliği misfire'ları nedeniyle.
- Eşikler DEĞİŞMEZ: ardışık/uç ≤%15 (G-A1/G-A2/G-X1), estimator bandı ≤%10 (G-D1),
  G-T12×, G-S1 t, G-B1 depolama. **Sonuç gördükten sonra eşik bükülmez.**
- G-D1 korunur; buna ek olarak coarea ve link **ayrı ayrı** raporlanır (kullanıcı tablosu,
  "Estimator: dokunun etkisi → coarea ve link ayrı raporlanır"). E5 sonucu bağlam olarak
  rapora girer: band dokudan etkilenir, estimator'ler değiştirilmez.
- Yeni matris sonuçları Adım-3 ile **birleştirilmez**; ayrı dosyalar
  (`largevol_records.json`, `LARGE_VOLUME_PILOT_REPORT_*.md`).
- **Doku ölçümleri (duvar desteği, spektrum, gradyan dağılımı) tanısal yan ölçümdür —
  KABUL KAPISI DEĞİLDİR** (kullanıcı talimatı,2026-12-20). Tanımı, normalizasyonu ve
  sentetik testleri bu belgede önceden belirlenmiştir.

##1. Matris (3 seed ×5 kademe =15 koşu; mevcut arşivler yeniden kullanılır)

Seed'ler {11,12,13} — Adım-3 ile **aynı kaynak-tohumlar** (eşleştirilmiş, comparable).
bias=0, τ∈(0,20],81 çıktı, float32 psi_history, aynı donmuş koşucu protokolü.

| Kademe | Kol | L | N | dx | Maliyet |
|---|---|---|---|---|---|
| vol_L12N24 | hacim (Adım-3'ten yeniden kullanım) | 12 | 24 | 0.5 | arşiv var |
| vol_L16N32 | hacim + çözünürlük ortak kademesi (yeniden kullanım) | 16 | 32 | 0.5 | arşiv var |
| res_L16N48 | çözünürlük | 16 | 48 | 0.333 | ~160 s/koşu |
| res_L16N64 | çözünürlük | 16 | 64 | 0.25 | ~510 s/koşu |
| vol_L24N48 | hacim ucu — büyük kutu | 24 | 48 | 0.5 | ~160 s/koşu |

- **Hacim kolu:** sabit fiziksel dx=0.5, L∈{12,16,24}. Uç L=24 → beklenen ξ/L≈0.33
  (Adım-3'te L=8'de1.00 idi): box-lock azaltma hedefi doğrudan test edilir (G-B1
  pencere-başına, her zamanki gibi).
- **Çözünürlük kolu:** sabit L=16, N∈{32,48,64} (dx0.5→0.25). N≥24 kuralı korunur.
  Bu kolda ξ/L ≈0.4–0.5 kalabilir — G-B1 bayrakları depolanır, asla ölçek kanıtı değil;
  G-A1/G-X1 sabit-L yakınsaması bayraktan bağımsız ölçülür.
- Yeniden kullanılan arşivler Adım-3 kayıt SHA-256'larıyla **bit-birebir** doğrulanır
  (yeniden üretim değil, kanıt-zinciri devri).

##2. Kapı uygulaması (donmuş eşikler, yeniden ilan edilmiş merdiven uçları)

- **G-A1** (çözünürlük, ≤%15 + azalan adım): merdiven [L16N32, L16N48, L16N64],
  pencere-başına, en-ince iki kademe; G-D1 bağlantısı aynen korunur.
- **G-A2** (hacim, ≤%15 uç): merdiven [L12N24, L16N32, L24N48] @dx=0.5;
  **uç = L12→L24** (L16 ara kademe, raporlanır, uç-olan kapıyı geçer).
  (Adım-3'ün L8→L16 ucu bu matrise taşınmaz — L=8 dışarıda.)
- **G-X1** (ξ_geom, ≤%15, en-ince iki kademe): yalnız W_coarse/W_late (tasarım §5 kapsamı).
- **G-D1** (≤%10): tüm geçerli pencere-kısımları; ayrıca §4 doku profiliyle birlikte
  yorumlanır (band >%10 tek başına estimator-geçersizliği kanıtı değildir — E5).
- **G-T1/G-S1/G-B1/G-R1:** değişmez. `window_value`/`seed_means` complete-case; faz
  geçerlilik kuralları (`formation_rule_misfire`, `window_precedes_quench`) aynen uygulanır
  ve **çift-sınıflandırma** (`validity_first` + `*_first`) korunur.
- Hüküm kuralları aynı: çözünürlük = tüm-değerlendirilebilir-pencere G-A1+G-D1;
  hacim = tüm-değerlendirilebilir-pencere G-A2; başarısızlık kaydedilir, bükülmez.

##3. Doku tanısal ölçümleri — KAPI DEĞİL (önceden belirlenmiş tanım)

Üç ölçüm, üçü de **bağımsız tanısal yan ölçüm**: tanım bu belgede donmuş, sentetik
testleri `tests/test_ptum_texture_diag.py`, uygulaması `ptum_stage4_texture_diag.py`.

###3.1 Duvar desteği oranı R_wall(ℓ, κ)

```
ψ_ℓ        = periyodik Gaussian bulanıklık(ψ, σ_blur = ℓ hücre; ℓ=1 için
             bulanıklık YOK — ham ölçek, kullanıcının ham önerisinin karşılığı)
E_ℓ(x)     = |∇ψ_ℓ(x)|²            (merkezî fark — estimator'lerle aynı ayrışım)
s_ℓ(x)     = |ψ_ℓ(x)| / (ℓ·dx·|∇ψ_ℓ(x)|)     (coarea'nın ölçeklenmiş değişkeni, ölçek ℓ'de)
R_wall(ℓ,κ)= Σ_x E_ℓ(x)·1[s_ℓ(x) ≤ κ] / Σ_x E_ℓ(x)
```

- **Normalizasyon:** bölünmüş enerji → boyutsuz ∈[0,1]; genlik-değişmez (ψ→aψ iptal
  eder), işaret-değişmez (|ψ|). Payda=0 (tek-faz) → `null`.
- **Önceden ilan edilen ana değer:** ℓ=2 hücre, κ=2. Duyarlılık süpürmesi: ℓ∈{1,2,3},
  κ∈{1,2,3} (yalnızca tanısal, kapı yok). ℓ=1 ham-ölçek sürümüdür (kullanıcının ham
  önerisi) — saf-gürültüde yüksek çıkabilir; ayrıştırma gücü ℓ≥2'dedir ve rapor bunu
  açıkça gösterir.
- **Yorum (tanısal):** yüksek R_wall(ℓ≥2) → düzenli duvar manifoldları gradyan
  enerjisini taşır; düşük R_wall + yüksek k-yüksek kesim payı → dağınık alt-grid doku.

###3.2 Güç spektrumu payı f_high

```
ψ̂(k) = FFT(ψ) (periyodik) · E_grad(k) = k²·|ψ̂(k)|²
f_high = Σ_{k ≥ k_Nyq/2} E_grad(k) / Σ_k E_grad(k)     (k_Nyq = π/dx)
```
- Boyutsuz ∈[0,1]; yüksek f_high = enerji yarı-Nyquist üstü kabuklarda (alt-grid doku).
- Ayrıca k_peak/k_min kaydı (box-lock, G-B1 ile aynı bayrak dili).

###3.3 Gradyan dağılımı (kontrast)

- |∇ψ| yüzdeleri: median, p90, **kontrast oranı p90/p50**.
- Dokulu alan → p90/p50 ≈1.5–2 (yarım-Gauss benzeri); organize duvar → belirgin yüksek
  (enerji duvarlarda toplanır). Eşik KAPIDIR; rapor sayıları ve sentetik çapaları verir.

###3.4 Formation hipotezi (H1) testi — gerçek veride, önceden ilan edilen sıralama

Adım-3 arşivleri (18/18 geri yüklenmiş) üzerinde pencere-başına profiller:
- **H1 (gürültü-baskın Formation) öngörüsü:** Formation → R_wall(ℓ=2) **düşük**,
  f_high **yüksek**, p90/p50 **düşük**; Late/Final → tersi. Sentetik çapalar:
  saf-gürültü, temiz düzlem/küre, slab+gürültü (Adım-4 süpürmeleri).
- Hüküm sıralama-temelli: `Formation R_wall < Late/Final R_wall` VE `Formation f_high >
  Late/Final f_high` VE `Formation kontrast < Late/Final kontrast` → **desteklendi**;
  kısmi/çelişki → raporda olduğu gibi. Sayısal eşik sonradan uydurulmaz; çapalar
  kendi sentetik deneylerimizden gelir.
- Bu test **fiziksel doğrulama girişimidir** (kullanıcı sınırı: saf-Gaussian yakınlık
  tek başına kanıt değildir) — sonucu ne olursa ols raporlanır.

##4. Rapor içeriği (large-volume)

§0 protokol+çifte-sınıflandırma+yeniden-kullanım-SHA · §1 matris · §2 Q1 G-A1 ·
§3 Q2 G-A2 · §4 G-D1 **coarea ve link ayrı sütunlar** + doku profili (yan ölçüm,
açık "gate değil" etiketiyle) · §5 G-X1 · §6 G-T1/G-B1 (ξ/L, k_peak/k_min pencere-başına) ·
§7 G-S1 · §8 hükümler · §9 Adım-3'le KARŞILAŞTIRMA YOK (ayrı dosya ilkesi) ·
§10 kurulmayanlar (bias yok, xi_eff yok, kapı 5 MET DEĞİL).

##5. Reddedilenler

- L=8'in ölçek kanıtı olarak kullanımı (reddedildi, §0).
- Doku ölçümlerinin hemen kapı olması (reddedildi — önce tanı-sentetik-test, kullanıcı).
- Estimator değişikliği (reddedildi — Adım-4 bağlayıcı kuralı).
- Eşiklerin sonradan bükülmesi, sonuçları birleştirme, xi_eff.
