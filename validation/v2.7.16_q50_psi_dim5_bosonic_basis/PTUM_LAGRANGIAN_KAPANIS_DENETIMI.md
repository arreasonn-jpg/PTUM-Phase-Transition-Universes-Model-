# PTUM Lagrangian'ı Kapanış Denetimi (Q50)

Kaynak: `Q50_CLOSURE_AUDIT.json`, `Q50_SOURCE_MAP.json`, `Q50_OPERATOR_SPACE.json`.

---

## 1. Araştırma sorusu

Mevcut `main.tex` etkileşimleri, 11 üyeli bağımsız bazın tamamını mı, bir kısmını mı, yoksa yalnızca
sınırlı bir alt kümesini mi temsil ediyor?

## 2. Kullanılan kaynaklar

| Çapa | Satır | Ne kanıtlıyor |
|---|---|---|
| `L_rh` | 2140–2141 | `−ψ𝒪_SM/Λ − ½g_ψHψ²H†H` |
| ψ Lagrangian'ı | 356–358 | `−½∂ψ∂ψ − ½m_ψ²ψ²(αΦ²/E_th²−1) − ¼λ_ψψ⁴` |
| Gauge şiddetleri | 2264–2266 | `−¼G²−¼W²−¼B²` (yalnızca kinetik) |
| `V_H` | 2250 | `−μ_H²H†H + λ_H(H†H)²` |
| Boyut tablosu | 2350–2357 | `[ψ]=[H]=[Λ]=1`, `[C_f]=0` |
| Eğrilik | 5802–5809 | `R, ξ_ψRψ², α_ER², β_ERic², γ_EE₄` (hepsi boyut ≤ 4) |
| Yokluk taraması | 15 kalem | `ψG/ψW/ψB/ψ(H…/ψ⁵/G̃/W̃/B̃/ε^{μνρσ}/λ_{ψH}/g_{ψG}/ψ□/D_ψ/J^μ` → **hepsi 0** |

## 3. Matematiksel yöntem

Yedi statü: `EXPLICITLY_PRESENT`, `IMPLICITLY_PRESENT`, `ALLOWED_BUT_ABSENT`,
`FORBIDDEN_BY_SYMMETRY`, `EOM_REDUNDANT`, `TOTAL_DERIVATIVE`,
`NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT`. Her satır için beş soru yanıtlanır:
(1) metinde var mı? (2) açıkça mı yazılmış, ima mı? (3) katsayısı tanımlı mı? (4) katsayı fiziksel
olarak belirlenmiş mi? (5) aktif olduğu kanıtlanmış mı?

## 4. Operatör bazının sonucu

### 4.1 Kapsam içi 11 operatör

| Statü | Sayı |
|---|---|
| `EXPLICITLY_PRESENT` | **0** |
| `IMPLICITLY_PRESENT` | 0 |
| `ALLOWED_BUT_ABSENT` | **11** |
| `FORBIDDEN_BY_SYMMETRY` | 0 (C_f ≠ 0 dalında) |

> Z₂ dalı: `main.tex:2181` ve `1086–1093`, `ψ→−ψ` simetrisinin `C_f ≠ 0` iken **açıkça kırıldığını**
> yazar. Dolayısıyla `C_f ≠ 0` dalında 11 operatörün tamamı izinlidir; **`C_f = 0` dalında ise hepsi
> `FORBIDDEN_BY_SYMMETRY` olur**. İki dal ayrı kaydedilir.

### 4.2 Kapsam dışı satırlar

| Sektör | Statü | Adet |
|---|---|---|
| Eğrilik | `NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT` | 5 (`ψR²`, `ψRic²`, `ψRiem²`, `ψRR̃`, `ψ□R`) |
| Diğer PTUM skalerleri | `ALLOWED_BUT_ABSENT` | 6 (`ψS_iS_jH†H`) |

### 4.3 Metinde **gerçekten bulunan** ψ operatörleri

| Operatör | Boyut | Yer | Katsayı |
|---|---|---|---|
| `ψ²H†H` | 4 | 2141 | `g_ψH` (sembolik, değer yok) |
| `ψ𝒪_SM/Λ` | 5 | 2140 | `C_f/Λ` (sembolik, değer yok) |
| `λ_ψψ⁴` | 4 | 358 | `λ_ψ` (sembolik) |
| `½m_ψ²ψ²(αΦ²/E_th²−1)` | 4 | 357 | `m_ψ, α` (sembolik) |

**Sonuç:** PTUM etkileşim seti bosonik boyut-5 sektörünün **hiçbir** üyesini içermez. Yapı, bazın
yalnızca **sınırlı bir alt kümesini** temsil eder: fermiyonik boyut-5 kaynak + boyut-4 skaler portal +
ψ potansiyeli.

### 4.4 Q49'un MOC listesi ile karşılaştırma

Q49 `MOC-1…MOC-6` listesi **eksikti**: dual zayıf/hiperyük ve karışık-dual operatörleri
(`ψWW̃`, `ψBB̃`, `ψWB̃`) ve çoklu-ψ sınıfını (`ψ³H†H`, `ψ⁵`) saymamıştı. Q50 bunları
`MOC-7…MOC-11` olarak ekler: **6 → 11**.

## 5. Sayısal/cebirsel doğrulama

- Yokluk taraması: **15 kalem, hepsi 0** (`absence_all_zero: true`).
- 21 çapa, hepsi tek eşleşme, token'lar doğrulandı (`all_tokens_ok: true`).
- Kapsam ici satır sayısı 15 (11 bağımsız + 4 indirgenmiş); statü sayımı `{ALLOWED_BUT_ABSENT: 15}`.
- Bu denetim **metin tabanlı** bir yokluk kanıtıdır; fiziksel aktivasyon kanıtı değildir.

## 6. Fiziksel yorum

- `ψ𝒪_SM/Λ` fermiyonik sektörde tek kanal; bozonik sektörde karşılığı **yoktur**.
- `g_ψH ψ²H†H` boyut-4'tür ve tek-ψ süreçlere **açık değildir** (metnin kendi ifadesi: "by itself, an
  exact ψ→−ψ symmetry forbids a single-ψ decay", `2180–2181`). Dolayısıyla ψ'nin bozonik tek-ψ
  kanalları (Higgs çifti, gauge bozon çifti) bu Lagrangian'da **kapalıdır** — bu bir
  *Lagrangian içeriği* ifadesidir, doğa ifadesi değildir.
- Bozonik boyut-5 operatörlerin izinli olması, katsayılarının sıfırdan farklı olduğunu **göstermez**.

## 7. Sınırlamalar

1. Yokluk taraması metin tabanlıdır; eşdeğer ama farklı yazımlar (`\tilde G` yerine `\widetilde{G}`
   gibi) sınırlı sayıda kalıpla aranmıştır (15 kalıp).
2. Q47/Q48/Q49 paketleri salt-okunur kullanıldı; kendi sonuçları yeniden türetilmedi.
3. Eğrilik sektörü statüsü bir **kapsam kararıdır**, metnin açık bir yasağı değildir.
4. Katsayıların fiziksel değerleri hakkında **hiçbir** iddia yoktur.

## 8. Karar

PTUM Lagrangian'ı bosonik boyut-5 bazının **hiçbir** üyesini içermez (0/11). Etkileşim yapısı bazın
sınırlı bir alt kümesini temsil eder; kapanış denetimi `RESTRICTED_SUBSET` olarak kaydedilir.

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — eksik 11 operatörün eklenmesinin bir-ilmek karışımına etkisi.

---

## Tamamlananlar

- 7 statülü denetim tablosu kuruldu: 11 kapsam içi + 5 eğrilik + 6 diğer skaler satırı.
- İki Z₂ dalı (`C_f ≠ 0` / `C_f = 0`) ayrı ayrı kaydedildi.
- Metinde gerçekten bulunan dört ψ terimi envanteri çıkarıldı.
- Q49 MOC listesi düzeltildi (6 → 11).

## Kalanlar

- Katsayı değerleri: yok.
- Eğrilik ve diğer-skaler sektörlerinin statüleri: kapsam kararına bağlı.
- Eşdeğer yazımların daha geniş taranması: yapılmadı.

## Bilimsel karar

PTUM etkileşimleri bazın sınırlı bir alt kümesidir; bozonik boyut-5 sektörü **tamamen eksiktir**.

## Mühendislik/nümerik olgunluk (%)

%95.0 (paket geneli).

## Fiziksel tamamlanma (%)

%0.0.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`.
