# Q47 — Eşleşme, Operatör ve Kaynak Kökeni Denetimi (Ana Rapor)

**Paket:** `validation/v2.7.13_q47_cf_provenance/`
**Dal:** `arena/df1d29e2-ptum-phase-transition-universe` · **HEAD (denetim anı):** `2011a29` (O4.7 kapanışı)
**Kaynak:** `main.tex` (sha256 `0d326d5e…7daa`, 6318 satır), 31 satır-çapası
**Kapsam:** **yeni fizik yok, simülasyon yok, ODE çözümü yok, parametre taraması yok, hiçbir katsayıya sayısal değer atanmadı, kaynak büyüklüğü tahmin edilmedi.**
**Çalışma süresi (modül):** ~0.04 s (saf Python standart kütüphanesi)

---

## 0. Yönetici özeti

**Araştırma sorusu:** PTUM'un boyut-5 etkileşimi `L_int = −(ψ/Λ)O_SM`, kanonik ψ=0 başlangıç kolunda fiziksel olarak sıfır olmayan bir kaynak üretebilir mi?

**Yanıt:** Mekanizma **tanımlıdır** ve metinde zaten yazılıdır (`main.tex:2100–2101`); türetme bunu bağımsız doğrular:

```
J_ψ(t) = ⟨O_SM⟩/Λ      (boyut 3, EOM'e eklenen işaret: +)
```

Ancak kaynak **hesaplanabilir değildir**: `C_f` ve `Λ` değerleri yok, `⟨O_SM⟩`'nin renormalize tanımı yok, operator karışımı tartışılmamış, termal geçmiş sabit değil. Bu nedenle yazılı model **F4** durumundadır (etkinlik bile bilinmiyor) ve nihai etiket:

> **`OPERATOR_NOT_PHYSICALLY_SPECIFIED`**

O4.6'nın M0 hükmü ve O4.7'nin `CONDITIONAL_ON_Cf` etiketi **değişmedi**; S1 hâlâ `SUSPENDED_PENDING_PREREQUISITE`.

---

## 1. Güvenli başlangıç: doğrulama

| Kontrol | Beklenen | Gözlenen | Sonuç |
|---|---|---|---|
| O4.7 commit | `2011a29` | `2011a29` | ✔ |
| Ebeveyn | `cf8186d` | `cf8186d` | ✔ |
| O4.7 değişiklik kapsamı | 2 A / 18 M / 0 D | 2 / 18 / 0 | ✔ |
| O4.7 manifest | 26 girdi, 0 uyuşmazlık | 26 / 0 | ✔ |
| O4.6 manifest | 19 girdi, 0 uyuşmazlık | 19 / 0 | ✔ |
| O4.5 manifest | 34 girdi, 0 uyuşmazlık | 34 / 0 | ✔ |
| Önceki paketlerde beklenmeyen değişiklik | 0 | 0 | ✔ |
| `main.tex` / `ptum_task1_simulation.py` / P01 v1.0 sha256 | donmuş | aynı | ✔ |

**Karar: TAM DOĞRULANDI** (10/10 kontrol, `Q47_PROVENANCE.json`). Bu dosya hiçbir fiziksel iddia içermez.

### 1.1 Değişmeyen invariantlar

PR #36 **OPEN** (birleştirilmedi) · PR #37 **DRAFT** · Gate 5/6/9 **NOT MET** · Gate 8 **PARTIAL** · Stage-5 **CLOSED** · P01 **NOT STARTED** (v1.0 donmuş, v1.1 **açılmadı**) · O4–O4.7 paketleri **salt-okunur** (45 / 25 / 23 iddia sabit) · yeni fiziksel parametre, kaynak terimi veya katsayı **eklenmedi**.

---

## 2. Katsayı zinciri (13 kalem)

Tam tablo: `OPERATOR_KATSAYI_ZINCIRI_Q47.md`, makine: `Q47_COUPLING_LEDGER.json`.

- **Normalizasyon:** `S_matter = ∫√(−g)[L_PTUM^(0)+L_SM^(0)−U_Y−U_ψH]`, `U_Y = ψO_SM/Λ` (`main.tex:2294`) ⇒ `L_int = −ψO_SM/Λ`, `L_rh` (`2140`) ile aynı. Ek `½`, `1/Λ²` veya çarpan **yok**.
- **Fiziksel katsayı:** `C_f/Λ`, boyut **−1** (`main.tex:2358`); `C_f` boyutsuz (`2356`), `Λ` boyut 1 (`2353`).
- **`C_f` ile `1/Λ` aynı katsayı mı?** **HAYIR** — dört kanıtla (boyut tablosu, "coefficient C_f/Λ" ifadesi, `C_f`'nin boyutsuz tanımı, metinde hiçbir `C_f = 1/Λ` eşitliği olmaması).
- **Sayısal değer:** 0 / 13. On iki kalem `UNSPECIFIED`; `Y_f` "SM değerleri (metinde sayı verilmemiş)".
- **Dürüstlük notu:** `C_{u,d,e}` için metin "flavour matrices" der, **"3×3" demez** (bu ifade yalnızca `Y` için geçer). Bu paket `C`'nin şeklini varsaymaz.

---

## 3. O_SM'in fiziksel anlamı ve beklenti değerleri

Tam rapor: `STANDARD_MODEL_BEKLENTI_DEGERI_Q47.md`, makine: `Q47_OPERATOR_MAP.json`.

```
O_SM = Q̄_L C_d H d_R + Q̄_L C_u H̃ u_R + L̄_L C_e H e_R + h.c.     (main.tex:2149–2156)
```

Boyut 4, gauge-invariant (`ψ` gerçek singlet), renormalize edilemez (`2175`); `U_{SM,Y}` ile **aynı operatör ailesi**, fakat `C = Y` eşitliği **iddia edilmez**.

| # | Beklenti kavramı | Modelde |
|---|---|---|
| E1 | Vakum `⟨O_SM⟩₀` | **TANIMSIZ** (1285–1286) |
| E2 | Sonlu sıcaklık termal `⟨O_SM⟩_T` | **KISMEN (koşullu)**: ideal-gaz tek-ilmek (1299–1327) |
| E3 | Zamanla değişen `⟨O_SM⟩(t)` | **TANIMSIZ** (2449–2450, 2827–2830) |
| E4 | Reormalize bileşik operatör `[O_SM]_R` | **TANIMSIZ** (1288, 1337); karışım hiç tartışılmamış |
| E5 | Klasik alan karşılığı | **SIFIR KABULÜ** (719–720) |

Dağılım: 3 `NOT_DEFINED`, 1 `PARTIALLY_DEFINED`, 1 `DEFINED_AS_ZERO_BY_ASSUMPTION`, 0 tam tanımlı. **`⟨O_SM⟩ = 0` veya `≠ 0` varsayılmamıştır.**

---

## 4. Kaynak teriminin türetimi ve denetimleri

Tam rapor: `KAYNAK_TERIMI_TURETIMI_Q47.md`, makine: `Q47_SOURCE_TERM.json`.

| Denetim | Sonuç |
|---|---|
| **İşaret** | `V_eff ⊃ +(ψ/Λ)⟨O_SM⟩` ⇒ EOM'e **`+⟨O_SM⟩/Λ`**; `ε_bias = −⟨O_SM⟩/Λ` (`1189`) ile tutarlı |
| **Boyut** | `4 − 1 = 3`; metnin `[ε_bias] = 3` ifadesiyle (`1190`) uyumlu |
| **Normalizasyon** | tek `1/Λ`; üç bağımsız yazım (2140, 2294, 2100) aynı katsayı |
| **Zaman bağımlılığı** | `J_ψ(t) = ⟨O_SM⟩(t)/Λ`; model `⟨O_SM⟩(t)`'yi **vermez** → `MISSING_INPUT` |
| **ψ = 0 etkisi** | `dV_eff/dψ|₀ = ⟨O_SM⟩/Λ`; `⟨O_SM⟩ ≠ 0` ise ψ=0 **çözüm değil**, `ψ_* = −⟨O_SM⟩/(Λm_eff²)` |

**Bağımsız doğrulama (önemli):** metin **tam ψ EOM'sini** kaynakla birlikte yazar (`main.tex:2100–2101`, `eq:psi_full_reheating_eom`):

```
□ψ − m_ψ²(αΦ²/E_th² − 1)ψ − λ_ψψ³ − g_ψH ψ H†H − O_SM/Λ = 0
```

`−1` ile çarpım ve FRW homojen limitinde türetmemizle **birebir** aynıdır. Ayrıca metnin termal bias formülü (`1325–1327`) ile `−J_ψ` arasındaki cebirsel kimlik üç keyfi sonda ile **fark 0.0** olarak doğrulandı.

**İşaret yasası (sayı değil):** `Δ_T⟨f̄f⟩` integrali `m_f > 0` için pozitiftir (üç keyfi `m_f/T` sondasında doğrulandı) ⇒ `sign(ε^(T)) = −sign(Σ Re[(C_f)_ii])`, `sign(J_ψ^(T)) = +sign(Σ Re[(C_f)_ii])`.

**Reormalizasyon / karışım:** `[O_SM]_R` şeması yok (1288, 1337); boyut-5 operator karışımı **hiç tartışılmamış** (metinde `mixing` araması: 0 sonuç); anormal boyut/ölçek koşması yok → hepsi `MISSING_INPUT`.

---

## 5. Fiziksel durum matrisi (4 × 6)

Tam rapor: `FIZIKSEL_DURUM_MATRISI_Q47.md`, makine: `Q47_PHYSICAL_CASE_MATRIX.json`.

| Kolon | F1 (`C_f=0`) | F2 (`⟨O_SM⟩=0`) | F3 (`⟨O_SM⟩≠0`) | **F4 (yazılı)** |
|---|---|---|---|---|
| ψ kaynak terimi | 0 | 0 | `⟨O_SM⟩/Λ` | **bilinmiyor** |
| ψ=0 değişmezliği | korunur | korunur | **kaybolur** | bilinmiyor |
| Klasik homojen tohum | yok | yok | **var** (`ψ_*`) | bilinmiyor |
| Kuantum beklenti değeri | ilgisiz | ortalama 0 (varyans ≠ tohum) | renormalize tanım gerekir | tanımsız |
| Fiziksel öngörülebilirlik | kanonik kol geçerli | o durumda geçerli | girdilerle mümkün | **yok** |
| Etiket | `SOURCE_ABSENT` | `SOURCE_ABSENT` | `SOURCE_PRESENT_BUT_UNQUANTIFIED` | `OPERATOR_NOT_PHYSICALLY_SPECIFIED` |

---

## 6. Karar uzlaştırması

Tam rapor: `O46_O47_KARAR_UZLASTIRMASI_Q47.md`, makine: `Q47_RECONCILIATION.json`.

| Katman | Karar | Değişti mi? |
|---|---|---|
| M0 — kanonik skaler sektör | `NOT_ADMISSIBLE_IN_CURRENT_MODEL` | **Hayır** |
| M1 — boyut-5 dahil genişletilmiş sektör | `CONDITIONAL_ON_Cf` | **Hayır** (yeni katsayı kanıtı yok) |
| M2 — parametreleri eksik yazılı etkileşim | hüküm yok | **Hayır** |
| **Q47 nihai etiketi** | **`OPERATOR_NOT_PHYSICALLY_SPECIFIED`** | yeni |

Reddedilen etiketler: `SOURCE_ABSENT` (C_f=0 kanıtlanmadı), `SOURCE_PRESENT_BUT_UNQUANTIFIED` (F3'te geçerli; yazılı durum F4), `SOURCE_QUANTIFIABLE` (girdi yok).

---

## 7. Araştırma kararı ve eksik girdiler

Makine: `Q47_RESEARCH_DECISION.json`.

**Cevap:** Hesaplanabilir kaynak **yok**; yalnızca **koşullu kaynak mekanizması** var. Büyüklük tahmini **yapılmadı**.

| Sıra | Girdi | Sınıf |
|---|---|---|
| 1 | `C_{u,d,e}` değerleri + flavor yapısı | `MODEL_EXTENSION` |
| 2 | `Λ` kesme değeri | `MODEL_EXTENSION` |
| 3 | `O_SM` renormalize tanımı (şema, subtraction, karışım) | `CANONICAL_COMPLETION` |
| 4 | `⟨O_SM⟩`'nin durum içinde hesabı | `CANONICAL_COMPLETION` |
| 5 | termal geçmiş, `T(t)`, `v_H(T)` | `CANONICAL_COMPLETION` |
| 6 | `g_ψH` (kaynağı değiştirmez; ψ'de çift) | `MODEL_EXTENSION` |

Dağılım: **3 model uzantısı + 3 kanonik tamamlama**. Kaynağın *varlığı* UV uzantısına, *tanımı ve zaman profili* kanonik tamamlamaya bağlıdır.

---

## 8. Kanıt defteri ve olgunluk

- `Q47_CLAIM_LEDGER.json`: **24 iddia** — 14 `MATHEMATICALLY_PROVEN`, 7 `ANALYTICALLY_DERIVED`, 2 `NUMERICALLY_REPRODUCED`, 1 `CONDITIONALLY_SUPPORTED`, 0 `RETRACTED`. O4.5 (45), O4.6 (25), O4.7 (23) iddiaları **değiştirilmedi**.
- `Q47_COMPLETION.json`: ağırlıklı bileşenler → provenance 1.00 (0.14), katsayı zinciri 1.00 (0.18), beklenti haritası 1.00 (0.14), kaynak türetimi 1.00 (0.18), durum matrisi 1.00 (0.10), karar tekilliği 1.00 (0.10), eksik-girdi sıralaması 1.00 (0.06), **kaynak büyüklüğünün sayısal hesaplanabilirliği 0.00 (0.05)**, **CI log kanıtı 0.60 (0.05)**.
- **Mühendislik/nümerik doğrulama olgunluğu: %93.0.** Bu yüzde yalnızca mühendislik ve nümerik doğrulama olgunluğudur; **teori doğruluğu veya fiziksel gerçeklik puanı değildir**. Tam puan verilmemesinin nedeni: kaynak için hiçbir sayı üretilememesi ve yeni testler için CI pytest özet satırının indirilememesi.

---

## 9. Paket içeriği

| Dosya | İçerik |
|---|---|
| `RAPOR_Q47_CF_PROVENANCE.md` | bu rapor |
| `OPERATOR_KATSAYI_ZINCIRI_Q47.md` | 13 kalemlik katsayı zinciri + `C_f` vs `1/Λ` kontrolü |
| `STANDARD_MODEL_BEKLENTI_DEGERI_Q47.md` | `O_SM` içeriği + beş beklenti kavramı |
| `KAYNAK_TERIMI_TURETIMI_Q47.md` | 10 adım, beş denetim, cebirsel kimlik, işaret yasası |
| `FIZIKSEL_DURUM_MATRISI_Q47.md` | F1–F4 × 6 kolon |
| `O46_O47_KARAR_UZLASTIRMASI_Q47.md` | üç katman, nihai etiket, girdi sıralaması |
| `Q47_COUPLING_LEDGER.json`, `Q47_OPERATOR_MAP.json`, `Q47_SOURCE_TERM.json`, `Q47_PHYSICAL_CASE_MATRIX.json`, `Q47_SHA256_MANIFEST.txt` | **zorunlu** dosyalar |
| `Q47_SOURCE_MAP.json`, `Q47_PROVENANCE.json`, `Q47_RECONCILIATION.json`, `Q47_RESEARCH_DECISION.json`, `Q47_INVARIANTS.json`, `Q47_CLAIM_LEDGER.json`, `Q47_COMPLETION.json`, `Q47_MAIN.json` | destek dosyaları |
| `code/ptum_q47_provenance.py` | üretici modül (stdlib, ~0.04 s) |
| `tests/test_ptum_q47_provenance.py` (repo `tests/`) | salt-okunur testler |

---

## Kapanış bloğu

### Tamamlananlar
- Provenance doğrulandı: HEAD `2011a29`, ebeveyn `cf8186d`, O4.7 26/0, O4.6 19/0, O4.5 34/0, hash'ler donmuş (10/10 kontrol).
- 31 satır-çapası ve 13 kalemlik katsayı zinciri (tanım, boyut, değer, kaynak, bağımsız tanım yerleri, ilişki) çıkarıldı; `C_f` ile `1/Λ`'nın **ayrı** büyüklükler olduğu dört kanıtla gösterildi.
- `O_SM`'in üç monomiali, boyutu ve gauge yapısı belgelendi; **beş beklenti-değeri kavramı** ayrı ayrı sınıflandırıldı.
- ψ kaynağı 10 adımda bağımsız türetildi; **metnin yazılı tam EOM'siyle birebir** eşleşti; işaret/boyut/normalizasyon denetlendi; metnin termal formülüyle cebirsel kimlik fark `0.0`.
- Termal parçanın **işaret yasası** türetildi (sayı üretilmedi).
- Dört fiziksel durum altı kolonda raporlandı; yazılı durumun **F4** olduğu kaynağa bağlandı.
- O4.6/O4.7 kararları uzlaştırıldı; **değişmedikleri** kanıtlandı; nihai etiket tek olarak seçildi ve diğer üç etiketin red gerekçesi yazıldı.
- Altı eksik girdi önem sırasına göre dizildi ve **3 model uzantısı + 3 kanonik tamamlama** olarak sınıflandırıldı.
- 24 iddialık defter, 12 JSON, 6 MD, manifest ve test dosyası üretildi.

### Kalanlar
- `C_{u,d,e}`, `Λ`, renormalize `⟨O_SM⟩` (şema + karışım), `⟨O_SM⟩(t)`/termal geçmiş, `v_H(T)`, `g_ψH` — **altı girdi** yok.
- Kaynak büyüklüğü ve işareti bu nedenle **sayıya çevrilemedi**.
- Yeni testler için CI pytest özet satırı indirilemiyor (iş düzeyi sonuç alınabilir).

### Kaynak teriminin durumu
- **Tanım:** `J_ψ(t) = ⟨O_SM⟩/Λ`; EOM'e eklenen işaret `+`; boyut 3; tek `1/Λ` normalizasyonu. Metinde `−O_SM/Λ` olarak **zaten yazılı** (2100–2101) ve türetmeyle birebir aynı.
- **Durum:** **koşullu mekanizma, nicelleştirilmemiş**. Yazılı model F4 olduğu için ne "kaynak var" ne "kaynak yok" denebilir; kaynak **hesaplanabilir değildir**.

### M0/M1/M2 kararları
- **M0:** `NOT_ADMISSIBLE_IN_CURRENT_MODEL` — **değişmedi** (O4.6 paketi salt-okunur).
- **M1:** `CONDITIONAL_ON_Cf` — **değişmedi** (Q47'de yeni katsayı kanıtı yok).
- **M2:** hüküm yok (yazılı durum).
- **Q47 nihai etiketi:** `OPERATOR_NOT_PHYSICALLY_SPECIFIED`.

### Eksik fiziksel girdiler
1. `C_{u,d,e}` değerleri + flavor yapısı — `MODEL_EXTENSION`
2. `Λ` kesme değeri — `MODEL_EXTENSION`
3. `O_SM` renormalize tanımı (şema/subtraction/karışım) — `CANONICAL_COMPLETION`
4. `⟨O_SM⟩`'nin durum içinde hesabı — `CANONICAL_COMPLETION`
5. termal geçmiş, `T(t)`, `v_H(T)` — `CANONICAL_COMPLETION`
6. `g_ψH` — `MODEL_EXTENSION` (kaynağı değiştirmez)

### Bir sonraki araştırma sorusu
**`Q48-OSM-RENORMALIZED-DEFINITION`** — *`O_SM` bileşik operatörünün renormalize tanımı (şema, subtraction, boyut-5 karışım matrisi) kanonik EFT içinde tamamlanabilir mi; tamamlanırsa `⟨O_SM⟩`'nin işareti ve büyüklüğü hangi termal geçmişte hesaplanabilir hale gelir?*
(Üç aday değerlendirildi; UV modeli ve termal geçmiş simülasyonu gerektiren diğer ikisi ertelendi.)

### Mühendislik/nümerik doğrulama olgunluğu
**%93.0** — yalnızca mühendislik ve nümerik doğrulama olgunluğudur; PTUM teorisinin doğruluğu, geçerliliği veya fiziksel gerçekliği için bir puan **değildir**.
