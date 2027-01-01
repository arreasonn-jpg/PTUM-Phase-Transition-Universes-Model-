# Eksik Girdiler ve Sonraki Araştırma Sorusu (Q48)

**Araştırma sorusu (Q48 §8):** Renormalize edilmiş `𝒪_SM` operatörünün **vakum ve termal beklenti
değerlerini** PTUM'un kozmolojik arka planında hesaplamak için hangi kesin **fiziksel** ve
**kuantum alan kuramı** girdileri eksiktir?

Kaynak: `Q48_MISSING_INPUTS.json` (14 kalem, 6 sınıf).

---

## 1. Altı sınıf, on dört girdi

### A. Kanonik teori tamamlanması (2)

| ID | Eksik girdi | Neden gerekli | Belirleyicilik |
|---|---|---|---|
| MI-01 | `Z_ψ` (ψ dalga fonksiyonu) ve ψ kütle/portal koşması | Kaynak katsayısı `Z_ψ^{1/2}` ile çarpılır | yüksek |
| MI-02 | `Z_f`, `Z_H` (fermiyon, Higgs dalga fonksiyonu) | Bileşik operatörün `Z_O`'su bu faktörlerle karışır | yüksek |

### B. Kuantum durumu belirlenmesi (2)

| ID | Eksik girdi | Neden gerekli | Belirleyicilik |
|---|---|---|---|
| MI-06 | Hangi kuantum durumu (vakum / termal denge / denge-dışı) ve ilk koşullar | Beklenti değeri duruma bağlıdır | **kritik** |
| MI-07 | in-in (CTP) formalizmi ve vakum çıkarma kuralı | Gerçek-zamanlı beklenti değeri için gerekli; metin dışlıyor (`main.tex:2448`, `2299`) | yüksek |

### C. Şema ve operatör bazısı seçimi (3)

| ID | Eksik girdi | Neden gerekli | Belirleyicilik |
|---|---|---|---|
| MI-03 | `𝒪_SM` için şema ve μ | Renormalize tanım şemaya bağlı | yüksek |
| MI-04 | Operatör bazısı + EOM-redundant operatörlerin çıkarılması | Karışım matrisinin boyutu baza bağlı | yüksek |
| MI-05 | `Z_O`, `Z_Oi` (tek-ilmek en az) + `γ_O` | Renormalize operatörün kendisi | **kritik** |

### D. Termal kozmolojik geçmiş (2)

| ID | Eksik girdi | Neden gerekli | Belirleyicilik |
|---|---|---|---|
| MI-08 | `T(t)`, `g_*(T)` ve denge varsayımının geçerlilik aralığı | `Δ_T⟨f̄f⟩` sıcaklığa bağlı (`main.tex:1299`) | yüksek |
| MI-09 | `v_H(T)` ve elektrozayıf crossover işlemi | Kırılmış-faz varsayımı `v_H` gerektirir; crossover dışlanmış (`main.tex:1329`) | yüksek |

### E. Wilson katsayılarının fiziksel sabitlenmesi (3)

| ID | Eksik girdi | Neden gerekli | Belirleyicilik |
|---|---|---|---|
| MI-10 | `C_{u,d,e}` değerleri ve flavour yapısı | Kaynak katsayısının büyüklüğü ve işareti (`main.tex:2827`) | **kritik** |
| MI-11 | `Λ` değeri ve UV kökeni | `C_f/Λ` ölçeği (`main.tex:2827`) | **kritik** |
| MI-12 | `Y_f` ve `C_f`'nin birlikte koşması | Zorunlu karışım: fiziksel olarak yalnızca toplam katsayı görünür | orta |

### F. Gelecek model uzantıları (2)

| ID | Eksik girdi | Neden gerekli | Belirleyicilik |
|---|---|---|---|
| MI-13 | UV tamamlanma (`C_f` ve `Λ`'yı sabitleyen model) | Katsayıların fiziksel kökeni | orta |
| MI-14 | ψ sektörünün tamamlanması (ψ'nin kendi şeması, olası Z₂ restorasyonu) | ψ renormalizasyonu ve simetri yapısı | orta |

**Sınıf sayıları:** 2 + 2 + 3 + 2 + 3 + 2 = **14**.

---

## 2. İlk yapılacaklar (kritik dörtlü)

1. **MI-05** — `Z_O`, `Z_Oi`, `γ_O` (tek-ilmek): renormalize operatörün tanımı.
2. **MI-06** — kuantum durumu: beklenti değerinin hangi durumda alınacağı.
3. **MI-10** — `C_{u,d,e}`: kaynak katsayısının büyüklüğü/işareti.
4. **MI-11** — `Λ`: ölçek.

MI-05 kanonik teori içinde **hesaplanabilir** (yeni UV fiziği veya simülasyon gerekmez); bu nedenle
sonraki soru olarak seçilmiştir. MI-06/MI-10/MI-11 ise model/UV kararları gerektirir.

---

## 3. Sonraki araştırma sorusu

### Seçilen: `Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION`

> `𝒪_SM` bileşik operatörünün **tek-ilmek `Z_O`/`Z_Oi` karışım matrisi** ve **anormal boyutu**,
> belirlenmiş bir şemada (örn. MS-bar) ve **EOM-redundant operatörler bazdan çıkarılarak**
> hesaplanabilir mi; ψ'ye bağlı fermiyon kütle kayması **şema-bağımsız** mı?

**Neden bu soru:** Q48, Level B'nin tamamlanması için gereken ilk somut adımın `Z_O`/`Z_Oi`/`γ_O`
olduğunu gösterdi. Bu adım (i) mevcut kanonik içerikle yapılabilir, (ii) yeni UV fiziği
gerektirmez, (iii) simülasyon/ODE gerektirmez, (iv) Q48'in karışım defterine (M01–M07) doğrudan
bağlanır.

### Değerlendirilen diğer iki aday (ertelendi)

| Aday | Erteleme gerekçesi |
|---|---|
| `Q49X-THERMAL-SCHEME-INDEPENDENCE` | Termal alan teorisi + termal geçmiş girdisi (MI-06, MI-08, MI-09) gerektirir |
| `Q49X-CF-UV-COMPLETION` | Model uzantısı / UV tamamlanma (MI-13) gerektirir |

---

## 4. Bu belgenin değiştirmediği şeyler

Gate 5/6/9 **NOT MET**, Gate 8 **PARTIAL**, Stage-5 **CLOSED**, P01 v1.0 **NOT STARTED**,
PR #36 **OPEN**, PR #37 **DRAFT**; O4.5/O4.6/O4.7/Q47 iddia sayıları (45/25/23/24) değişmedi.
Hiçbir önceki paket, defter veya hash değiştirilmedi.

---

## Tamamlananlar

- 14 eksik girdi altı sınıfa ayrıldı ve her biri için "neden gerekli" + belirleyicilik yazıldı.
- Kritik dörtlü (MI-05, MI-06, MI-10, MI-11) belirlendi.
- Üç aday arasından sonraki soru seçildi; iki aday gerekçesiyle ertelendi.
- Seçilen sorunun neden kanonik içerikle yapılabilir olduğu (UV fiziği/simülasyon gerektirmediği)
  gerekçelendirildi.

## Kalanlar

- MI-01 … MI-14: **hiçbiri** bu pakette kapatılmadı.
- `Z_O`/`Z_Oi`/`γ_O`, `Z_ψ`, `C_f`, `Λ`, `v_H(T)`: hâlâ yok.

## Formal operatör tanımı

**TAMAM (Level A).** `KANONIK_OSM_OPERATOR_TANIMI_Q48.md`.

## Renormalize operatör durumu

**EKSİK (Level B).** Eksiklerin çoğu C sınıfındadır (MI-03, MI-04, MI-05) ve MI-01/MI-02.
Q49 bu sınıfı hedefler.

## Fiziksel beklenti değeri durumu

**TANIMSIZ (Level C).** MI-06, MI-08, MI-09, MI-10, MI-11 eksik olduğu sürece hesaplanamaz.

## Q47 kararının güncel durumu

`OPERATOR_NOT_PHYSICALLY_SPECIFIED` — değişmedi (`Q47_KARAR_UZLASTIRMASI_Q48.md`).

## Sonraki araştırma sorusu

**`Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION`** (yukarıda §3).

## Mühendislik/nümerik doğrulama olgunluğu (%)

Eksik girdi sınıflandırması bileşeni: **%100** (14 kalem / 6 sınıf).
Paket geneli: **%90.0** — mühendislik/nümerik doğrulama olgunluğu; fiziksel tamamlanma yüzdesi
değildir.
