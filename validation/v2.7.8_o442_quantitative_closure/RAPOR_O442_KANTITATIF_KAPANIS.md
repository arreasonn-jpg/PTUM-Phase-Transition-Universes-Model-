# O4.4.2 — Nicel Kapanış ve İddia Kararlılığı Denetimi

**Sürüm:** v2.7.8 · **Tarih:** 2026-12-25 · **Dal:** `arena/df1d29e2-ptum-phase-transition-universe`
**Denetlenen kayıt:** O4.4.1 = commit `2625240` · **Önceki:** O4.4 = `9c00136`
**Paket:** `validation/v2.7.8_o442_quantitative_closure/` · **Modül:** `code/ptum_o442_quantitative.py` (tek başına, ~172 s)
**Etiketler:** `MATHEMATICALLY_PROVEN` / `ANALYTICALLY_DERIVED` / `NUMERICALLY_REPRODUCED` / `CONDITIONALLY_SUPPORTED` / `UNRESOLVED` / `RETRACTED`

---

## 0. Ne yapıldı, ne yapılmadı

Bu paket **yeni fizik üretmez**, yeni kampanya açmaz, tarama/optimizasyon yapmaz, hiçbir kapıyı
değiştirmez. Yaptığı tek şey: O4.4.1'in üç kritik bölümünün **geçerlilik alanını** bağımsız olarak
sabitlemek.

| Bölüm | Soru | Sonuç |
|---|---|---|
| §2 | Grönwall/log-norm infimumu **hangi kümede** sıfırdır? | Dört küme ayrıldı; `0` yalnızca tek parametreli diyagonal ailede (Set A); Set B'de tam değer `α(A)` |
| §3 | 2525.19 **hangi iki büyüklüğün** oranıdır? | `|V_min|max / |V_min(Φ_ref)| = (1−ρ²)⁻²` — gerçek bir **derinlik oranı**, geri tepme oranı değil |
| §4 | `−0.394` / `+0.0485` / `≤0.015` nereden gelir? | Üçü de aynı veriden değil: **ilk hız** (Φ̇₀) ve **pencere** farkından. `−0.394` yeniden üretildi (%0.78) |

**Kapsam dışı (dokunulmadı):** PR #36 OPEN, PR #37 DRAFT, Gate 5 NOT MET, Gate 6 NOT MET,
Gate 8 PARTIAL, Gate 9 NOT MET, Stage-5 CLOSED, P01 NOT STARTED, P01 v1.0 hash korunmuş,
O4–O4.4.1 salt-okunur. Hiçbir fiziksel doğrulama ilan edilmedi.

---

## 1. Bağımsızlık beyanı

* O4, O4.1–O4.4.1 modüllerinden **hiçbir import yoktur**. `ptum_task1_simulation.py` ve
  `ptum_inflation_background.py` de import edilmez; potansiyel, `m_eff²`, `ψ_min`, arka plan
  denklemleri ve tohum konvansiyonu bu modülde **yeniden yazılmıştır**.
* Önceki paketlerin JSON'ları yalnızca `raw/readonly_input/` altındaki **bit-bit kopyalar**
  üzerinden, **karşılaştırma girdisi** olarak kullanılır (10 dosya; SHA256'lar
  `O442_FROZEN_INPUTS.json` içinde).
* Aynı formülün iki kez kodlanması bağımsız doğrulama sayılmadı. Her kritik sonuç için
  **farklı yöntem** kullanıldı:
  * §2: sembolik türetim → özdeğer/özvektör kanıtı → koni optimizasyonu → izgara taraması.
  * §3: sembolik sadeleştirme → yörünge enerjisi → kriter karşılaştırması.
  * §4: trapezoid → **ODE içinde birikimli integral** → analitik virial formülü (sentetik osilatör).
* Donmuş kaynaklar ve hash'ler: `ptum_task1_simulation.py` = `c957bbe5…a9974a9`,
  `P01_PREREGISTRATION_v1.0.json` = `e384e6f1…f5f375d`. Koşu sonunda yeniden doğrulanır
  (`O442_INVARIANCE.json`: `sim_unchanged=true`, `prereg_unchanged=true`).

---

## 2. Yedi sorunun doğrudan yanıtı

### (1) Grönwall infimumu hangi optimizasyon kümesinde sıfırdır?
**Yalnızca Set A'da** — tek parametreli diyagonal aile `W = diag(κ₀², 1)`.
Tüm sabit pozitif-belirli ağırlıklar (Set B) üzerinde noktasal infimum `α(A) = max Re λ(A)`'dır
ve `m² > 0` için **negatiftir** (örn. `H=0.25, m²=0.25` için `α = −0.375`, Set A'da `0`).
`MATHEMATICALLY_PROVEN`

### (2) `−3H/2` neden geçersiz?
Çünkü Set A'da alınmıştır ve orada `m²<0` için `γ`, `m²>0` için `0`'dır. **Ama** Set B'de
osilatris rejimde (`m² ≥ 9H²/4`) `−3H/2` **tam olarak doğrudur**: karmaşık eşlenik özdeğer
çiftinde gerçek Jordan tabanı `[[α, ω], [−ω, α]]` biçimindedir ve simetrik parçası `α·I = −(3H/2)I`'dir.
Yani doğru ifade "`−3H/2` yanlış" değil, "**yanlış kümeye atıf**"tır. `MATHEMATICALLY_PROVEN`

### (3) 2525.19 gerçek geri tepme oranını mı değiştirir, yoksa yalnızca derinlik oranını mı?
**Yalnızca derinlik oranını.** Fiziksel geri tepme oranı `β = ρ_ψ/ρ_Φ`'dır ve 2525.19 ile
**çarpılmaz**. Faktör, iki ayrı alan noktasındaki potansiyel derinliklerinin oranıdır:
`|V_min(Φ→0)| / |V_min(Φ_ref)|`. `MATHEMATICALLY_PROVEN`

### (4) Satır 20 gerçekten geçersiz bir arka plan mı?
**Evet — ve O4.4.1'in öne sürdüğü sebeple değil.** Geçersizlik daha `t=0`'da görülür:
tohumun **kendi enerjisi** `ρ_ψ(0) = 2.529 ρ_Φ(0)` (kinetik `½ψ̇₀² = 2D_ref` + potansiyel).
2525.19 bu karar için gerekli değildir. `NUMERICALLY_REPRODUCED`

### (5) `−0.394` ile `+0.0485` farkının kaynağı?
**Arka planın ilk hızı.** O4.4 `Φ̇₀ = 0` (kod: `solve_ivp(..., [Phi0, 0.0])`), O4.4.1
`Φ̇₀ = −V'/(3H)`. Aynı pencere, tohum, normalizasyon ve örneklemeyle:

| tohum | R_Q(T_c) | referans |
|---|---|---|
| `Φ̇₀ = 0` | **−0.391370** | O4.4: −0.394461 (fark %0.783) |
| `Φ̇₀ = −V'/(3H)` | **+0.048510** | O4.4.1: +0.0485100 (fark 1.4·10⁻⁶) |
| P01 kanonik (attractor) | **+0.006184** | — |

O4.4.1'in kendi notu ("O4.4 `state_at_field_value` kullandı") **yanlıştır**: O4.4'ün kodu
durağan başlangıç kullanır. `NUMERICALLY_REPRODUCED`

### (6) Aynı fiziksel pencerede net enerji aktarımı?
Pencere `T_c = 6/γ_ref = 7.0093e-13`:
`I_Q = −2.286e53` (rest), `+5.553e53` (slowroll), `+5.685e52` (P01). **İşaret tohuma bağlıdır.**
Bu nedenle tek sayı olarak raporlanamaz; ayrıca her üç koşuda da lineer çözüm pencerenin
sonunda kuadratik rejimin dışına çıkar (kuvartik/kuadratik oranı 70–2400). `CONDITIONALLY_SUPPORTED`

### (7) Hangi iddialar korunur, koşullu hale gelir, geri çekilir?
Ayrıntı `KARAR_TABLOSU_O442.md`. Özet:
* **Korunur:** O4.4.1'in 21 satır kararı (13 INVALID / 8 RESOLVED_GROWTH) **birebir** yeniden
  üretildi — ama sebep ayrıştırması düzeltildi (7 tohum-tabanı + 6 tohum-enerjisi).
* **Kapsam düzeltmesi:** O441-6 (infimum = 0) → "yalnızca Set A"; O441-7 (`−3H/2` geri çekildi)
  → "yanlış atıf".
* **İfade düzeltmesi:** "2525.3 derinlik oranı" → 2525.19 = `(1−ρ²)⁻²` **doğru**, ama *hangi*
  derinliklerin oranı olduğu ve *ne işe yaradığı* düzeltildi.
* **Geri çekilir:** "net enerji aktarımı küçüktür" ifadesi fiziksel sonuç olarak **RETRACTED**.

---

## 3. Bölüm bölüm özet

### §2 — Grönwall/log-norm (`GRONWALL_OPTIMIZASYON_O442.md`, `O442_GRONWALL_SETS.json`)

Dört küme ayrıldı ve her biri için değer kanıtlandı:

| Küme | Tanım | Değer (sabit katsayı) | Nitelik |
|---|---|---|---|
| **A** | `W = diag(κ₀²,1)`, `κ₀>0` | `m²<0`: `γ`; `m²>0`: `0` | keskin **değil** (`m²>0`) |
| **B** | tüm sabit `W>0` (3 parametre) | `α(A)` — tam | tam/keskin |
| **C** | `W(t)>0` türevlenebilir | `0` (`D = Φ⁻¹`) | **döngüsel**, bilgi taşımaz |
| **D** | PTUM yörüngesi, sabit `W` | 136.7922 vs taban 136.7830 | sabit `W` tabana inemez |

Kanıt iki adım: (i) `μ_W ≥ α` (spektral yarıçap + log-norm eşitsizliği), (ii) erişilebilirlik
(özvektör/Jordan tabanı). Üç rejimde sayısal doğrulama: özvektör tabanı `μ = α`'yı makine
hassasiyetinde verir; 300 rastgele ağırlığın **hiçbiri** `α`'nın altına inmez.

### §3 — Geri tepki ve 2525.19 (`GERI_TEPKI_2525_O442.md`, `SATIR20_GERI_TEPKI_O442.md`)

`|V_min(Φ)| = m_eff⁴/(4λ)`, `ψ_min = √(|m_eff²|/λ)`, `m_eff²(Φ_c) = 0` **tam olarak**. Bu yüzden
tohum referans noktası `Φ_ref = ρ_norm Φ_c`'dir; orada `|m_eff| = μ = m_ψ√(1−ρ²)` ve
`D_ref = μ⁴/(4λ)`. En derin nokta `D_full = m_ψ⁴/(4λ)`.

`D_full / D_ref = (m_ψ/μ)⁴ = (1−ρ²)⁻² = 2525.18875785965` — sembolik olarak **tam**.
Gerçek geri tepme oranı ise `β = ρ_ψ/ρ_Φ`'dır; satır 20 için `β(0) = 2.529 > 1`.

### §4 — Enerji aktarımı (`ENERJI_AKTARIMI_RAW_O442.md`, `UYUSMAZLIK_ANALIZI_O442.md`)

Üç sayı da **yeniden üretildi**, kaynakları ayrıştırıldı:

| sayı | üreten koşul | bu pakette |
|---|---|---|
| `−0.394461` | `Φ̇₀=0`, pencere `T_c` | `−0.391370` (%0.78) |
| `+0.048510` | `Φ̇₀=−V'/(3H)`, pencere `T_c` | `+0.048510` (1.4e-6) |
| `≤0.015` | `Φ̇₀=−V'/(3H)`, pencere `T_full = 20.2·T_c` | `+0.014995` (2.4e-4) |

Yakınsama: `T_c`'de `R_Q` altı ayar arasında 2.5e-6 içinde; `T_full`'de 1.4e-5 içinde.
Bağımsız ikinci yol (ODE içi birikim) trapezoid ile 4.1e-7 bağıl farkta anlaşır.

---

## 4. Bu denetimin kendi sınırları (dürüstlük bölümü)

1. **Ψ denklemi lineerdir.** Tohum `ψ₀ = ψ_min(Φ_ref)` olduğu için tam tavanda başlar; pencere
   sonunda kuvartik/kuadratik oranı 70–2400'e çıkar. Yani `R_Q` **lineer tanı**dır, fiziksel
   aktarım kesri değildir. Sağlam kalan: (i) `Q`'nun işaret yapısı, (ii)
   `dE_ψ/dt = −3Hψ̇² + Q` özdeşliği, (iii) `ω²>0` ve çok periyotlu pencerede virial formülü.
2. **`T_full` penceresinde `Φ` sıfırı geçer** (satır 0 için `Φ_end = −1.1e16`), yani "eşik
   sonrası" rejim tam olarak bu pencerede modellenmez.
3. **Satır kararları** için `§3` yalnızca geri tepme kriterini değerlendirir; tohum-tabanı
   kriteri ayrıca hesaplanıp birleştirilmiştir (13/8 birebir uyuşma).
4. Kanonik P01 tohumu (`state_at_field_value`) **bu pakette ilk kez** sayısal olarak kuruldu;
   `N = 59.993`, `ε_H = 0.988`, `½Φ̇²/V = 0.49`. Bu, ön-kayıt metninin koduyla tutarlı olduğunu
   gösterir; ancak `create_initial_conditions` fonksiyonu `Φ_c − offset` (eşiğin **altı**) ve
   `ε_V` tabanlı yedek kullanır — metin/kod ayrışması bu paketin kapsamı dışındadır
   (`UNRESOLVED` olarak işaretlenmedi, not edildi).

---

## 5. Dosya listesi

| Dosya | İçerik |
|---|---|
| `RAPOR_O442_KANTITATIF_KAPANIS.md` | bu rapor |
| `GRONWALL_OPTIMIZASYON_O442.md` | §2 dört küme, türetim, sayısal |
| `GERI_TEPKI_2525_O442.md` | §3 derinlikler, 2525.19 cebiri, yörünge β(t) |
| `SATIR20_GERI_TEPKI_O442.md` | satır 20 beş kalem + sınıflandırma |
| `ENERJI_AKTARIMI_RAW_O442.md` | §4 ham integral tablosu ve tanımlar |
| `UYUSMAZLIK_ANALIZI_O442.md` | üç oranın ayrıştırılması |
| `VARSAYIMLAR_VE_GECERLILIK_O442.md` | varsayımlar, geçerlilik alanları, hassasiyet |
| `KARAR_TABLOSU_O442.md` | 16 iddia + 7 yanıt + etiket dağılımı |
| `O442_*.json` ×9 | makine-okunur çıktılar |
| `SHA256_MANIFEST_O442.json` | paket manifestosu |
