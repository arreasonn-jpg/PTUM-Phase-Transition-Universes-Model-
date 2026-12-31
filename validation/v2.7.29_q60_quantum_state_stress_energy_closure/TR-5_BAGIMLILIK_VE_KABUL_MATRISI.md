# TR-5 - Bağımlılık ve Kabul Matrisi

Kanıt: `evidence/Q60_PROVENANCE.json`, `Q60_Q59_CONTROL_AUDIT.json`,
`Q60_SUMMARY.json`, `Q60_DECISIONS.json`.

## 1. Motor bağımsızlığı

- Q60 motoru hiçbir önceki motoru **import etmez** (kontrol N3, kaynak taraması).
- Önceki paketler yalnızca **salt-okunur** kanıt olarak okunur (manifest
  hash doğrulaması + hüküm dosyaları). Hiçbir dosya yazılmaz/değiştirilmez.
- Kanonik kaynak `main.tex` sha256'sı `0d326d5e...b887daa` **değişmedi** (N2, C14).
- `SHA256SUMS` kendisini ve `Q60_MANIFEST.json`'u içermez; en son üretilir.

## 2. Önceki 14 paket manifesti

`v2.7.13` … `v2.7.28` (Q47-Q59 + QFA/Q57/Q57.1/Q58/Q59) manifestleri
makineyle doğrulandı: **15 kayıt / 365 dosya / 0 kırık** (N1).
Manifest biçimi paket içi göreli yol ile depo kökü göreli yolu birlikte
kabul eder (Q58/Q59 `tests/…` satırları depo kökü görelidir).

## 3. Önceki Hadamard / renormalizasyon denetimleri (salt-okunur)

| Paket | Dosya | Hüküm |
|---|---|---|
| v2.2 | `INITIAL_STATE_SENSITIVITY_v2.2.json` | (hüküm alanı yok; sayısal duyarlılık) |
| v2.4 | `INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json` | maturity **HOLD** |
| v2.5 | `RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json` | **DEFINED_NOT_CERTIFIED** |
| v2.5 | `BACKREACTION_VALIDITY_AUDIT_v2.5.json` | test alanı bu pencerede birkaç % geçerli; ekstrapolasyon değil |
| v2.6 | `SCHEME_DEPENDENCE_TABLE_v2.6.json` | **DEFINED_NOT_CERTIFIED** (11 ölçütten 5'i) |
| v2.6 | `MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json` | `G_counterterms_and_scheme_dependence = DERIVED` |
| v2.6 | `CONSERVATION_AUDIT_v2.6.json` | korunum denetimi (v2.6 kapsamı) |

Q60 bu hükümleri **değiştirmez ve yükseltmez**; bağımsız sayısal tanı ekler.

## 4. Q59 kontrol envanteri mutabakatı

| Nicelik | Değer |
|---|---|
| `Q59_CONTROLS.json` satırı | 12 |
| `Q59_DIAGNOSTICS.json` satırı | 49 |
| bunlardan `C_C*` ayna satırı | 12 |
| tekil N satırı | 37 |
| naif toplam (12+49) | 61 |
| motorda `add(...)` çağrı noktası | 40 (39 statik + 1 dinamik `C_` şablonu ×12) |
| motorun kaydettiği kontrol | 51 |
| `Q59_DIAGNOSTICS.json`'da bulunmayan geç kayıt | `N35`, `N40` |

Mutabakat: `61 - 12 (ayna) + 2 (geç kayıt) = 51` ✓ (`gap_explained = true`).
**Hiçbir kontrol kaybolmuş değildir**; yalnızca raporlama kopyası naif toplama
iki kez girmiştir. Bu denetim Q59 dosyalarını **değiştirmez**.

## 5. Kabul ölçütleri

| Ölçüt | Beklenen | Ölçülen | Durum |
|---|---|---|---|
| İki türetme yolu aynı denklem | < 1e-6 | 4.0e-8 | ✅ C1 |
| `W_X = i` | < 1e-8 | 8.1e-11 | ✅ C2 |
| `m_eff²` iki ifade | < 1e-12 | 1.6e-16 | ✅ C3 |
| Arka plan `h_i` (Q59'a karşı) | < 1e-3 | 1.9e-4 | ✅ C4 |
| Tek eşik geçişi + `τ_c` | < 1e-2 | 4.3e-3, 1 geçiş | ✅ C5 |
| `m_eff²` başlangıç | < 1e-5 | 1.6e-7 | ✅ C6 |
| Quench `|β|²` | < 1e-6 | 4.8e-15 | ✅ C7 |
| `|W|=1`, `|α|²-|β|²=1` | < 1e-6 | < 1e-9 | ✅ C8 |
| UV'de `|β|²` azalması | üs < -0.5 | -1.20 | ✅ C9 |
| `N_c`, `h_c` (Q59'a karşı) | < 1e-2 | 5.5e-3, 1.2e-3 | ✅ C10 |
| Korunum özdeşliği | < 1e-3 | 1.8e-4 | ✅ C11 |
| `Λ⁴` katsayısı = `1/16π²` | < %5 | %1.0 | ✅ C12 |
| 1/2 konvansiyonu özdeşliği bozar | oran > 10 | 630 | ✅ C13 |
| `main.tex` sha + bayat sayı taraması | temiz | temiz | ✅ C14 |

**14/14 kontrol geçti** (C1-C14). Tanısal N1-N20 de geçti → toplam **31/31**.

## 6. Tanısal (N) listesi

N1 manifest doğrulama · N2 `main.tex` sha · N3 motor bağımsızlığı ·
N4/N19 Q59 + önceki denetim okunabilirliği · N5 durum envanteri büyüklüğü ·
N6 `uv_hadamard = NOT_SPECIFIED` · N7 ortak hiperyüzey · N10 çıplak UV yapısı ·
N11 çıkarma bastırması · N12 `Λ⁴` durum bağımlılığı · N13 durum farkı üsleri ·
N14 aktarım işareti · N16 kapanış matrisi · N17/N18 reheating + adiyabatiklik ·
N20 sayı defteri bütünlüğü.

## 7. Kabul edilmeyen (fail-fast) durumlar

- Herhangi bir C kontrolü başarısız → motor `exit 1` ve paket yayınlanmaz.
- `main.tex` sha değişmiş → C14 ve N2 birlikte düşer.
- Manifest kırığı → N1 düşer.
- Bayat sayı kalıbı (örn. eski `μ`, `ψ_0`, `V_0` kritik değerleri) → C14 düşer.
