# Q54 Provenansı, Değişmezler ve Olgunluk

## 1. Kaynak ve bütünlük

| Öğe | Değer |
|---|---|
| `main.tex` SHA-256 | S1'de kaydedildi |
| Metin çapaları | **16** doğrulandı (satır + birebir ifade) |
| Doğrulanan önceki paket | **8** manifest |
| Hash uyuşmazlığı | **0** |
| Q53 kullanımı | **yalnızca S11 karşılaştırmasında**, salt okunur |
| Yeniden kullanılan Q53 kodu | **yok** |
| Flavour matrisleri | küçük tam sayılı 3×3, Q53'ten **alınmadı** |

Sayılan çapalar (örnek): `main.tex:2096` `\Box\psi`; `2141` `-\frac{1}{2}g_{\psi H}\psi^2 H^\dagger H`;
`2149` `\mathcal{O}_{\rm SM}={}`; `2150` `C_d H d_R`; `2154` `\mathcal{L}_{\psi{\rm SM}}^{(5)}`;
`2157` `C_{u,d,e}`; `2181` odd in ψ; `2193` gauge group; `2255` `U_{{\rm SM},Y}`;
`2345` dimensions; `2358` dim-5 EFT; `2360` free parameters; `5532` `d=4-\epsilon`;
`5543` no MS̄ scale; `5853` MS̄ β oracle.

## 2. Belirleyici denetimler (35/35)

| Grup | Örnek kontroller |
|---|---|
| Kimlik/bütünlük | manifest öz-tutarlılığı, `main.tex` hash, 16 çapa, yokluk taraması |
| Bağımsızlık | Q53 kod/JSON ithalinin **yokluğu** (kaynak taraması) |
| Fizik | 16 desen, `P_R k̸ P_R = 0`, 3 motor uyumu, polinom formu, 48 flavour kontrolü, SU(2) sınıflandırması, `24 → 12`, `\|γ\| = 24` |
| Karar | kanonik `NOT_COMPUTABLE…`, benchmark `CONDITIONAL…`, ayrım alanları |
| Kütle | `m_Q ≠ m_d` dahil 5 noktada kütle bağımsızlığı |

## 3. Değişmezler

* **16** kiralite deseni; **6** A1 uyumlu; **2** log-diverjan; **14** UV-sonlu.
* Kutup katsayısı **12**; `|γ| = 24 = 2 × 12`.
* Kanonik: **1/16** tam belirtilmiş; karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`.
* Benchmark: **10** varsayım (2 evet / 3 kısmi / 5 yok); `numeric_coefficients_for_ptum = 0`.
* Q53 karşılaştırması: **12 uyum / 2 fark / 2 karşılaştırılamaz**; **2** çözülmemiş bulgu (D1, D2).
* Q53 paketi: **değiştirilmedi** (hash doğrulandı).

## 4. Olgunluk

| Kalem | Değer |
|---|---|
| Mühendislik/nümerik olgunluk | **%96.0** |
| Fiziksel tamamlanma (kanonik) | **%0.0** |
| Ağırlık: kanonik `Z/γ/β` | %3 → **0 puan** (hesaplanmadı) |
| Ağırlık: iki-ilmek | %1 → **0 puan** (kapsam dışı) |

## 5. Kapılar (değişmedi)

| Kapı | Durum |
|---|---|
| Gate 5 / 6 / 9 | **NOT MET** |
| Gate 8 | **PARTIAL** |
| Stage-5 | **CLOSED** |
| P01 | **NOT STARTED** |
| PR #36 | **OPEN** (birleştirilmedi) |
| PR #37 | **DRAFT** |

## 6. Sınırlar ve bilimsel dürüstlük

* Sonlu kısım, `μ` koşusu, eşik eşleşmesi **hesaplanmadı**; `null` olarak kaydedildi, **0 yazılmadı**.
* `Z_ψ`, `Z_H`, `Z_f` ve diyagonal `Z` girdileri **hesaplanmadı**.
* `β` fonksiyonu **türetilmedi**.
* Q53 ile farklar **sessizce düzeltilmedi** (D1, D2).
* Benchmark sayıları PTUM sonucu **değildir**.

## 7. Yerel testler vs CI

Yerel test sonuçları ve CI sonuçları **ayrı** raporlanır; CI tamamlanmadan paket **başarılı ilan
edilmez**.
