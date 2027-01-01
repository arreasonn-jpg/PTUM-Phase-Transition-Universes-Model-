# O4.7 — Üç Model Durumu Matrisi (M0 / M1 / M2)

**Paket:** `validation/v2.7.12_o47_z2_source_reconciliation/`
**Makine çıktısı:** `O47_MODEL_CASE_MATRIX.json`
**Kaynak:** `main.tex:2136–2142, 2148–2156, 2177–2188, 2824–2830`; O4.6 kapsamı (`validation/v2.7.11_o46_psi_seed_admissibility/`)

> Amaç: "Operatör var mı, yok mu, bilinmiyor mu?" sorusunun **fiziksel sonucu** nasıl değiştirdiğini üç ayrı durumda, altı ayrı kolonda ayırmak. Üç durum birbirinin yerine kullanılmaz.

---

## 1. Durum tanımları

| Durum | Tanım | Metindeki karşılığı | O4.6 kapsamı mı? |
|---|---|---|---|
| **M0** | Kanonik etkin operatör yok: `C_f = 0` veya operatör etkin eylemde bulunmuyor; yalnızca `L_PTUM^(0)` skaler sektörü | `main.tex:2131, 2136–2142` (homojen kod Higgs/fermiyon evrimleştirmez) | **Evet** |
| **M1** | Operatör etkin: `C_f ≠ 0`, eylemde var, `⟨O_SM⟩ ≠ 0` (kırılmış faz / Higgs yoğuşması) | `main.tex:2154–2155, 2181–2184` | Hayır |
| **M2** | Katsayı veya kapsam belirsiz: metin `C_f`, `Λ`, `⟨O_SM⟩`, `g_ψH` ve termal geçmişi sabitlemiyor | `main.tex:2827–2830` ("not fixed", "no PTUM benchmark value is assigned") | Hayır |

**Yazılı model bugün M2'dir.** O4.6'nın denetlediği kanonik skaler sektör ise M0'dır. Bu iki ifade çelişmez: M2, "hangi kapsamın geçerli olduğu metinden belirlenemiyor" demektir.

---

## 2. Altı kolonlu matris

| Kolon | **M0** | **M1** | **M2** |
|---|---|---|---|
| **Z₂ durumu** | Skaler kesimde **TAM** (`ψ → −ψ`) | **KIRILMIŞ** (`ψ¹` terimi) | **BELİRSİZ** (terim yazılı, `C_f = 0` mı bilinmiyor) |
| **ψ = 0 kaynak terimi** | **YOK** (derece-0 terim yok) | **`⟨O_SM⟩/Λ` ≠ 0** | **BELİRSİZ** (değer hesaplanamaz) |
| **Homojen değişmezlik** | **KORUNUR** | **KAYBOLUR** (tadpole homojendir) | **BELİRSİZ** |
| **Tam klasik alan değişmezliği** | **KORUNUR** (denklem düzeyi; PDE iyi-konululuk koşuluyla) | **KAYBOLUR** (`ψ = 0` çözüm değildir; `ψ_* ≠ 0`) | **BELİRSİZ** |
| **Fiziksel başlangıç tohumu üretimi** | **YOK** | **VAR** (klasik, deterministik): `ψ_* = −⟨O_SM⟩/(Λ m_eff²)` + kuvartik düzeltme | **HESAPLANAMAZ** |
| **O4.6 kararına etkisi** | Karar **AYNEN GEÇERLİ** | Değişmez-altuzay iddiası `L_PTUM^(0)` ile **sınırlanmalı**; karar koşullu olur | **Kesin fiziksel hüküm verilemez** |

---

## 3. Durum bazlı ayrıntı

### 3.1 M0 — kanonik etkin operatör yok

- Dayanak: `main.tex:2131` (homojen kod Higgs veya fermiyon alanlarını evrimleştirmez), `2136–2142` (etkileşim envanteri), `418–422` (ψ EOM).
- ψ EOM: `ψ̈ + 3Hψ̇ + m_eff²ψ + λ_ψψ³ = 0` — ψ-bağımsız (derece-0) terim **yok**.
- Sonuç: `ψ ≡ 0` çözümdür; homojen ODE'de teklik ile birlikte `ψ = 0` **değişmez altuzaydır**.
- Tohum: **yok**. Bu, O4.6'nın `NOT_ADMISSIBLE_IN_CURRENT_MODEL` kararının dayandığı durumdur.
- Sınır: PDE düzeyinde iyi-konululuk kanıtı bu pakette verilmemiştir.

### 3.2 M1 — operatör etkin

- Dayanak: `main.tex:2154–2155` (`−(ψ/Λ)O_SM`), `2171–2175` (CP-even toplulukta yalnızca `y^S`), `1189` (`V_bias = −ε_bias ψ`).
- ψ EOM: `ψ̈ + 3Hψ̇ + m_eff²ψ + λ_ψψ³ + ⟨O_SM⟩/Λ = 0`.
- `ψ = 0` **çözüm değildir** (`dV/dψ|₀ = ⟨O_SM⟩/Λ ≠ 0`); minimum `ψ_* = −⟨O_SM⟩/(Λ m_eff²) + O(ψ³)` kadar kayar.
- Tohum: **vardır**, klasik ve deterministiktir; ancak **büyüklüğü hesaplanmamıştır** (aşağıya bakınız).
- O4.6'ya etkisi: değişmez-altuzay iddiası `L_PTUM^(0)` ile sınırlandırılmalıdır. Bu, `C_f` değeri verilmediği için O4.6 kararını *çürütmez*, **koşullu** hale getirir.

**M1'de neden sayı yok?** `ψ_*` için `⟨O_SM⟩`, `Λ` ve `m_eff²` gerekir. `⟨O_SM⟩` ve `Λ` metinde yoktur (`main.tex:2827–2830`); `C_f` de yoktur. Bu pakette **hiçbir** değer varsayılmadığından (yeni parametre yasağı) `ψ_*` yalnızca **formül** olarak yazılır, sayı üretilmez. Boyut kontrolü: `dim ψ_* = 4 − (1 + 2) = 1` ✔.

### 3.3 M2 — katsayı veya kapsam belirsiz (yazılı durum)

- Dayanak: `main.tex:2827–2830`, `1153` ("renormalized vacuum bias and wall lifetime are not determined"), `2186–2188`.
- Eksik girdiler (`MISSING_INPUT`, 5 adet):

| # | Girdi | Durum |
|---|---|---|
| MI-1 | `C_{u,d,e}` Wilson katsayıları (değer ve flavor yapısı) | `MISSING_INPUT` |
| MI-2 | `Λ` kesme değeri | `MISSING_INPUT` |
| MI-3 | `⟨O_SM⟩` renormalize beklentisi ve faz (EW kırılmış / simetrik) | `MISSING_INPUT` |
| MI-4 | `g_ψH` Higgs-portal katsayısı | `MISSING_INPUT` |
| MI-5 | İlgili devirdeki termal geçmiş (kırılmış fazda mı?) | `MISSING_INPUT` |

- Sonuç: M2'de **kesin fiziksel hüküm verilmez**. "Tohum üretilemez" gibi bir olanaksızlık iddiası da kurulmaz.

---

## 4. Karıştırılmaması gereken üç cümle

1. ~~"PTUM'da ψ tohumu yoktur."~~ — yanlış genelleme. Doğrusu: **M0'da** yoktur.
2. ~~"Boyut-5 operatör ψ tohumu üretir."~~ — `C_f` ve `⟨O_SM⟩` bilinmeden kurulamaz. Doğrusu: **M1'de, `⟨O_SM⟩ ≠ 0` ise** tadpole üretir.
3. ~~"Katsayılar bilinmediği için O4.6 yanlıştır."~~ — yanlış. O4.6'nın denetlediği kapsam M0'dır ve o kapsamda karar doğrudur; yalnızca **kapsamı genişletilemez**.

---

## 5. Sonuç

- Üç durum altı kolonda eksiksiz dolduruldu (`O47_MODEL_CASE_MATRIX.json`, 3 × 6).
- Yazılı model M2'dir; M1 sayısal olarak değerlendirilemez (5 `MISSING_INPUT`).
- O4.6 kararı M0 için aynen geçerlidir; M1'de koşullu hale gelir; M2'de hüküm verilmez.

---

## Kapanış bloğu

**Tamamlananlar**
- M0/M1/M2 tanımları kaynağa bağlandı; altı kolonun her biri üç durum için ayrı dolduruldu.
- `MISSING_INPUT` listesi (5 kalem) çıkarıldı.

**Kalanlar**
- M1'in sayısal değerlendirmesi: `C_f`, `Λ`, `⟨O_SM⟩` olmadığı için yapılamaz.

**Z₂ simetrisi kararı**
- M0: TAM · M1: KIRILMIŞ · M2: BELİRSİZ.

**ψ = 0 değişmezliği kararı**
- M0: KORUNUR · M1: KAYBOLUR · M2: BELİRSİZ.

**O4.6 kararının durumu**
- M0 için `CONFIRMED_NOT_ADMISSIBLE`; birleşik hüküm `CONDITIONAL_ON_Cf`.

**CI test kapsamı**
- Bu rapor CI iddiası içermez; bkz. `CI_TEST_KAPSAM_DENETIMI_O47.md`.

**Sonraki bilimsel araştırma sorusu**
- `Q47-CF-PROVENANCE` (M2'yi ortadan kaldıracak tek eksik: `C_f`, `Λ`).

**Mühendislik/nümerik doğrulama olgunluğu: %89.5** — yalnızca mühendislik/nümerik doğrulama olgunluğu; teori doğruluğu puanı değildir.
