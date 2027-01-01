# Provenans ve Değişmezler (Q49) — Bilimsel Hesaplamadan Ayrı Rapor

Kaynak: `Q49_PROVENANCE.json`, `Q49_INVARIANTS.json`.

> Bu belge **yalnızca depo düzeyi doğrulama** içerir. Hiçbir fiziksel iddia bu belgeye dayandırılmaz;
> bilimsel hesaplama `RAPOR_Q49_ONE_LOOP_RENORMALIZATION.md` ve altı teknik belgededir.

---

## 1. Q48 kanıtının doğrulanması

| Kontrol | Gözlenen | Beklenen | Sonuç |
|---|---|---|---|
| Q48 commit | `cecf650` (mevcut, ayrıştırılabilir) | `cecf650` | ✓ |
| Q48 ebeveyn | `1b52630` | `1b52630` | ✓ |
| Q48 değişiklik kapsamı | A=26, M=0, D=0 | salt-ekleme (26 dosya) | ✓ |
| Q48 kararı (kayıtta) | `RENORMALIZATION_INCOMPLETE` | aynı | ✓ |
| Q48 → Q47 kararı dokunulmamış | `q47_verdict_changed = false` | `false` | ✓ |
| Q48 JSON sayısı | 15 | 15 | ✓ |
| Q48 manifest | 24 girdi, 0 uyuşmazlık, disk kümesi = manifest kümesi | 24 | ✓ |

---

## 2. Önceki paketlerin manifestleri (salt-okunur kanıtı)

| Paket | Girdi | Uyuşmazlık |
|---|---|---|
| O4.5 (`v2.7.10_o45_scientific_closure`) | **34** | 0 |
| O4.6 (`v2.7.11_o46_psi_seed_admissibility`) | **19** | 0 |
| O4.7 (`v2.7.12_o47_z2_source_reconciliation`) | **26** | 0 |
| Q47 (`v2.7.13_q47_cf_provenance`) | **19** | 0 |
| Q48 (`v2.7.14_q48_osm_renormalized_definition`) | **24** | 0 |

Ek olarak `git status --porcelain -- <beş paket>` **boş**: hiçbir önceki paket dosyası değişmedi.

---

## 3. Donmuş hash'ler

| Dosya | sha256 | Durum |
|---|---|---|
| `main.tex` | `0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa` | değişmedi |
| `ptum_task1_simulation.py` | `c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9` | değişmedi |
| `P01_PREREGISTRATION_v1.0.json` | `e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d` | değişmedi |

---

## 4. Değişmezler (Q49 boyunca)

```
PR #36            OPEN        (değişmedi)
PR #37            DRAFT       (değişmedi)
Gate 5            NOT MET     (değişmedi)
Gate 6            NOT MET     (değişmedi)
Gate 8            PARTIAL     (değişmedi)
Gate 9            NOT MET     (değişmedi)
Stage-5           CLOSED      (değişmedi)
P01 v1.0          NOT STARTED (dondurulmuş; v1.1 AÇILMADI)
S1                SUSPENDED_PENDING_PREREQUISITE (değişmedi)
Q47 kararı        OPERATOR_NOT_PHYSICALLY_SPECIFIED (değişmedi)
Q48 kararı        RENORMALIZATION_INCOMPLETE (güncellenmedi)
```

**İddia sayıları:** O4.5 = 45, O4.6 = 25, O4.7 = 23, Q47 = 24, Q48 = 26 — **hiçbiri değiştirilmedi**.
Q49 kendi defterinde **28** iddia üretir (ayrı dosya).

---

## 5. Sayısal atama yasağının denetimi

`Q49_INVARIANTS.json` → `numeric_assignments: 0`. Sembol sembol denetim:

| Sembol | Atandı mı? | Gerekçe |
|---|---|---|
| `C_f`, `C_u`, `C_d`, `C_e` | **hayır** | metinde değer yok |
| `Λ` | **hayır** | metinde değer yok |
| `g_s`, `g`, `g'` | **hayır** | yalnızca boyut tablosu (`[g_s]=0`, `2356`) |
| `Y_f` (Yukawa) | **hayır** | 3×3 sembol; değer yok |
| `Z_O`, `Z_Oi` | **hayır** | hesap yapılamadı |
| `γ_O`, `β(C_f)` | **hayır** | hesap yapılamadı |
| `g_ψH` | **hayır** | metinde değer yok |

Ek bayraklar: `no_simulation`, `no_ode_solution`, `no_parameter_scan`, `no_new_physics`,
`no_new_parameter_added`, `no_new_source_term_added`, `no_invented_coefficient` — **hepsi `true`**.

---

## 6. Paket bütünlüğü

- `Q49_SHA256_MANIFEST.txt`: paket içindeki tüm dosyalar (kendisi hariç), sha256 ile.
- `--manifest-only` modu: yalnızca manifesti yeniden üretir (deterministik; zaman damgası içermez).
- Modül **yalnızca standart kütüphane** kullanır (`cmath, datetime, hashlib, json, math, pathlib,
  random, subprocess, sys`); hiçbir önceki paket modülü **import edilmez**.
- Üretim süresi ≈ **0.07 s** (tek-ilmek hesabı yok; olmaması da beklenen sonuçtur).

---

## Tamamlananlar

- Q48 `cecf650` (ebeveyn, kapsam, karar, JSON sayısı, manifest) doğrulandı.
- Beş önceki manifest (34/19/26/19/24) 0 uyuşmazlıkla doğrulandı.
- Üç donmuş hash doğrulandı; önceki paketlerde değişiklik yok.
- 11 değişmez ve 5 iddia sayısı kayda geçirildi.
- Sayısal atama yasağı 14 sembol için ayrı ayrı denetlendi: **0 atama**.

## Kalanlar

- Q49'un kendi manifesti, MD'ler eklendikçe yeniden üretilmelidir (girdi sayısı değişir).
- CI iş düzeyi kanıtı (bu paket için) ayrıca toplanacaktır.

## Operatör bazının durumu

Bu belge baz hakkında iddia içermez (bkz. `OPERATOR_BAZI_VE_KARISIM_Q49.md`).

## Tek-ilmek hesabının durumu

Bu belge hesap hakkında iddia içermez (bkz. `TEK_ILMEK_KARSITERIMLERI_Q49.md`).

## Anormal boyut matrisi

Bu belge `γ` hakkında iddia içermez (bkz. `ANORMAL_BOYUT_MATRISI_Q49.md`).

## Wilson katsayısı RG akışı

Bu belge akış hakkında iddia içermez (bkz. `WILSON_KATSAYISI_RG_AKISI_Q49.md`).

## Q48 kararının güncel durumu

`RENORMALIZATION_INCOMPLETE` — **değişmedi**; bu belge yalnızca kararın *kayıtta* doğrulandığını gösterir.

## Sonraki araştırma sorusu

`Q50-PSI-DIM5-BOSONIC-BASIS`.

## Mühendislik/nümerik doğrulama olgunluğu (%)

Provenans bileşeni: **%100** (11/11 kontrol). Paket geneli: **%88.0** (mühendislik/nümerik;
fizik tamamlanması %0.0).
