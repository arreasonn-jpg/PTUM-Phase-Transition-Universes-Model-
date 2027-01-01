# O4.5 — Değişmezler, Varsayımlar ve Sınırlar

**Paket:** `validation/v2.7.10_o45_scientific_closure`

---

## 1. Değişmezler (bu paket hiçbirini değiştirmez)

| Değişmez | Değer | Bu pakette değişti mi? |
|---|---|---|
| PR #36 | OPEN | hayır |
| PR #37 | OPEN, DRAFT | hayır |
| Gate 5 | **NOT MET** | hayır |
| Gate 6 | **NOT MET** | hayır |
| Gate 8 | **PARTIAL** | hayır |
| Gate 9 | **NOT MET** | hayır |
| Aşama-5 | **KAPALI** | hayır |
| P01 | **BAŞLAMADI** | hayır |
| P01 v1.0 hash | `e384e6f1a3ab015d…` | **değişmedi** |
| P01 v1.1 | açılmadı | hayır |
| O4–O4.4.3 paketleri | salt-okunur | evet, yalnızca **okundu** |
| Önceki kanıtlar | üzerine yazılmadı | hayır |
| Yeni fiziksel doğrulama | ilan edilmedi | hayır |
| Yeni simülasyon / geniş tarama | yapılmadı | hayır |

## 2. Donmuş girdi kapısı

| Dosya | SHA256 | Durum |
|---|---|---|
| `ptum_task1_simulation.py` | `c957bbe5aa51eb380247a960e57f3588…` | **True** |
| `P01_PREREGISTRATION_v1.0.json` | `e384e6f1a3ab015db298aff2267b68a6…` | **True** |

Salt-okunur kopya: **12** dosya (`raw/readonly_input/`).

## 3. Bu paketin yöntemsel varsayımları

| # | Varsayım | Sonucu |
|---|---|---|
| W1 | O4.4.3 ve önceki paketlerin çıktıları **doğru ve donmuş** kabul edilir | paket yeni hesap yapmaz |
| W2 | Hash manifestleri kanıt bütünlüğünün yeterli kanıtıdır | 226/226 eşleşme |
| W3 | Sayısal değerler yeniden üretilmez, **kaynağından** devralınır | `O443_*` kopyaları |
| W4 | Etiketler devralınır, yeniden değerlendirilmez | 45 iddia birebir |
| W5 | Sınıflandırma kuralları O4.4.3'teki ile aynıdır | A/B/C karşılaştırılabilir |

## 4. Bu paketin YAPMADIĞI şeyler

1. Yeni fiziksel mekanizma önermedi.
2. Simülasyon çalıştırmadı (modül `scipy`/`numpy` **içermez**), parametre taraması yapmadı.
3. Önceki paketlerin modüllerini **import etmedi**; yalnızca JSON çıktılarını okudu.
4. Hiçbir gate statüsünü değiştirmedi.
5. P01 v1.0'ı değiştirmedi, v1.1'i açmadı.
6. Doğrusal olmayan rejimde hiçbir fiziksel son durum iddiası üretmedi.
7. Geri çekilmiş 8 iddiayı yeniden etkinleştirmedi.

## 5. Dürüstlük kuralları

1. **Provenance denetimi bilimsel sonuçlardan ayrıdır** (`PROVENANCE_DENETIMI_O45.md`).
2. **Etiket taşınmaz**: bir iddianın durumu komşusunu bağlamaz.
3. **Sayı tek başına sunulmaz**: `R_Q` pencere ve tohum duyarlılığıyla birlikte verilir.
4. **INVALID arka plandan fiziksel çıkarım yapılmaz** (7 satır).
5. **Doğrusal büyüme ≠ fiziksel büyüme** (6 NO_GROWTH satırı bunun karşı örneğidir).
6. **Açık olan açık kalır**: 3 `UNRESOLVED` iddia + 6 açık soru.

## 6. Kapı durumu (değişmedi)

| Kapı | Durum |
|---|---|
| Gate 5 | **NOT MET** |
| Gate 6 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Gate 9 | **NOT MET** |

Aşama-5 **KAPALI** · P01 **BAŞLAMADI** · P01 v1.0 **korundu** · P01 v1.1 **açılmadı**
