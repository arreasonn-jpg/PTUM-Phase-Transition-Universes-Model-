# O4.4.3 — Kanonik Tohum ve Fiziksel Yorum Kapanışı · RAPOR

**Paket:** `validation/v2.7.9_o443_canonical_seed_closure`
**Önceki paket:** O4.4.2 (`deae053`, CI yeşil) · **Bu paket yeni fizik üretmez.**
**Kapılar:** Gate 5 NOT MET · Gate 6 NOT MET · Gate 8 PARTIAL · Gate 9 NOT MET
**Aşama-5 KAPALI** · **P01 BAŞLAMADI** · P01 v1.0 korundu · P01 v1.1 açılmadı

---

## 1. Yönetici özeti — 8 bulgu

1. **Kanonik tohum tanımlandı ve ölçüldü.** P01 v1.0 `state_at_field_value((1+0,01)Φ_c)` yolu
   kullanılarak `Φ̇₀ = -4.394028e+30 GeV²`, `H₀ = 1.283481e+12 GeV`,
   `ε_H,0 = 0.988368` (temsilci geometri).
2. **Φ_c'nin kimliği kapandı (O4.3-E1).** `Φ_c`, tek-alan yörüngesinin **ε_H = 1 uç noktasıdır**;
   `ε_V = 1` kriteri (1,387 M_Pl) dışlanır. Sapma 7×10⁻¹¹.
3. **O4.4.x tohumu kanonik değildir.** Üç paket de **kontrol kolunun g = 1** noktasını kullandı
   (`ψ₀/ψ_min = 0.141067`). O4.4'ün "rest" ve O4.4.1'in "slow-roll"
   tohumları P01 tanımına uymaz: `½Φ̇²/V` sırasıyla 0 ve 0.4913
   (slow-roll formülü kendi geçerlilik alanı dışında kullanılmış).
4. **Birincil kolda enerji aktarımı yoktur.** `ψ = 0` ⇒ `Q ≡ 0`, `D ≡ 0`, `R_Q = 0/0` **tanımsız**.
   Enerji aktarımı sorusunun kendisi yalnızca kontrol kolunda (g > 0) tanımlıdır.
5. **O4.4.2'nin sayısı makine duyarlığında yeniden üretildi.** `R_Q(T_c) = +0.006184314893`
   karşısında O4.4.2 `+0.006184314893`; fark `0e+00`.
6. **`R_Q` yakınsamış bir büyüklük değildir.** Pencere %3,6 uzatılınca `+0.006184` →
   `+0.035418` (5,7 kat). Üstelik pencere sonunda kuvartik/kuadratik oranı
   `70`; doğrusal rejim pencerenin yalnızca **ilk
   %3.2'inde** geçerlidir (kalan
   %96.8'i doğrusal değildir). Sonuç: `R_Q`
   **lineer tanı**dır; "fiziksel enerji aktarımı"
   olarak okunamaz. O4.4.2'nin bu konudaki geri çekmesi (`O442-16`) **doğrulanmıştır**.
7. **`G_nl` kanonik tohumda değişmez.** `G_nl = 1.9585177736` (yalnızca ψ
   normalizasyonuna bağlı). Ancak **üç ayrı sınır tanımı** ayrıştırıldı: global derinlik (D1,
   `G_nl` bütçesi), yerel eşik (D2, dejenere: tohum t=0'da yerel eşiğin %99,5'inde), kuvartik=kuadratik
   (D3, derin bölgede `t/T ≈ 0.0326`).
8. **Virial yaklaşımı PTUM'da kullanılamaz.** `ω²/H²(t=0) = -1.030`,
   `T_full` içinde `0.00` periyot.
   %1–4 uyum **yalnızca sentetik** osilatörde (40/80/160 periyot) elde edildi; hiçbir PTUM
   satırında değil.

## 2. Yöntem (yedi bölüm, tek modül)

| Bölüm | İçerik | Çıktı |
|---|---|---|
| §1 | donmuş girdi kapısı (SHA256, AST aralıkları, ön-kayıt çapraz kontrolü) | `O443_FROZEN_INPUTS.json` |
| §2 | kanonik tohum, üç tohum karşılaştırması, ε_H ucu | `O443_SEED.json` |
| §3 | 21 satır × 3 eksen (yeni hesap yok) | `O443_AXES.json` |
| §4 | kanonik tohum için enerji aktarımı | `O443_ENERGY.json` |
| §5 | virial geçerlilik koşulları + sentetik test | `O443_VIRIAL.json` |
| §6 | doğrusal olmayan sınır (D1/D2/D3) | `O443_NONLINEAR.json` |
| §7 | birleşik iddia defteri (45 iddia) | `O443_LEDGER.json` |
| §9 | kapanış yanıtları (7 soru) | `O443_ANSWERS.json` |

Yazılım: Python 3.11.2, NumPy 2.4.6, SciPy 1.17.1, SymPy 1.14.0;
toplam çalışma süresi **29.5 s**. Önceki paketlerin modülleri import edilmedi.

## 3. Üç eksenli tablo (özet)

| Eksen | Sonuç |
|---|---|
| A — arka plan | VALID **8** / INVALID **13** |
| B — doğrusal büyüme | GROWTH **15** / NO_GROWTH **6** |
| C — enerji aktarımı | SIGN_CHANGING **8** / UNRESOLVED **13** |
| A=VALID ∩ B=GROWTH | **[0, 1, 6, 7, 8, 12, 13, 14]** |

Ayrıntı: `UC_EKSEN_TABLOSU_O443.md`.

## 4. Ne değişti (O4.4.2 → O4.4.3)

| Konu | O4.4.2 | O4.4.3 |
|---|---|---|
| Tohum | "attractor" adı altında kullanıldı | **tanımlandı**; rest/slow-roll/kanonik ayrımı kanıtlandı |
| Birincil kol | ele alınmadı | `R_Q` **tanımsız** (0/0) olarak kayıt altına alındı |
| `R_Q` yorumu | "net aktarım tohum konvansiyonuna bağlı" | **pencereye bağlı + lineer tanı**; fiziksel okunamaz |
| `G_nl` | tek tanım | **D1/D2/D3** ayrımı; D2 dejenereliği belgelendi |
| Virial | "%1–4 uyum" bağlamı belirsizdi | kaynağı **sentetik osilatör** olarak sabitlendi; PTUM'da tanımsız |
| Defter | paket başına | **45 iddia tek defterde**, bağımsızlık dereceleriyle |
| Φ_c | açık (O4.3-E1) | **kapandı**: ε_H = 1 ucu |

## 5. Açık kalanlar

| # | Açık konu | Tip | Etiket |
|---|---|---|---|
| 1 | kuvartik doyum ve `ψ_min` sonrası evrim | matematik | `UNRESOLVED` |
| 2 | A dalının iki-alan entegrasyonu (ψ → H geri tepmesi) | matematik | `UNRESOLVED` |
| 3 | ön-kayıt metni ile kodun `V_eff` satır satır karşılaştırması | defter | `UNRESOLVED` |
| 4 | kuantum-tohumlu büyüme (birincil kol) | fizik | `UNRESOLVED` |
| 5 | enerji aktarımının fiziksel büyüklüğü | fizik | fiziksel doğrulamaya bağlı |

## 6. Dosyalar

| Dosya | İçerik |
|---|---|
| `KANONIK_TOHUM_O443.md` | kanonik tohum, üç tohum, ε_H ucu |
| `UC_EKSEN_TABLOSU_O443.md` | 21 satır × 3 eksen |
| `ENERJI_AKTARIMI_KANONIK_O443.md` | enerji aktarımı + pencere duyarlılığı + çapraz kontrol |
| `VIRIAL_GECERLILIK_O443.md` | virial formülünün sınırı |
| `DOGRUSAL_OLMAYAN_SINIR_O443.md` | D1/D2/D3, üç ayrı ifade |
| `BIRLESIK_DEFTER_O443.md` | 45 iddia |
| `SORULAR_VE_YANITLAR_O443.md` | 7 kapanış sorusu |
| `VARSAYIMLAR_VE_GECERLILIK_O443.md` | varsayımlar, dürüstlük kuralları |
| `RAPOR_O443_KANONIK_TOHUM_KAPANISI.md` | bu rapor |
| `O443_*.json` (10) | makine-okunur çıktılar |
| `SHA256_MANIFEST_O443.json` | paket manifesti |
| `code/ptum_o443_canonical.py` | tek modül (yeniden üretim) |

## 7. Doğrulama

- `tests/test_ptum_o443_canonical.py` — paket iddialarının regresyon testleri.
- Manifest: bütün paket dosyalarının SHA256'sı.
- Donmuş girdiler: `ptum_task1_simulation.py` ve `P01_PREREGISTRATION_v1.0.json` **değişmedi**.
- Önceki paketler (`v2.7.4`–`v2.7.8`) **salt-okunur**; 12 JSON kopyası hash ile denetlendi.

**Bu rapor bir fiziksel doğrulama değildir.** Gate 5, 6, 9 NOT MET; Gate 8 PARTIAL; Aşama-5
KAPALI; P01 BAŞLAMADI.
