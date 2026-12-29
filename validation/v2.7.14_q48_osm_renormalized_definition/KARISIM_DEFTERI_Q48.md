# `𝒪_SM` Operatör Karışım Defteri (Q48)

Amaç: `𝒪_SM`'in renormalizasyonunda hangi operatörlerle **karışabileceğini** yapısal olarak kaydetmek
ve karışımın **hesaplanmadığını** açıkça belgelemek.

> **Uyarı (tekrar):** Bu defterde hiçbir karışım katsayısı **varsayılmamış veya hesaplanmamıştır**.
> Karışım bir *sonuç* değildir; yalnızca baz ve karışım *imkânı* listelenmiştir.

Kaynak: `Q48_OPERATOR_MIXING_LEDGER.json`.

---

## 1. Baz tablosu (M01–M09)

| ID | Operatör | Boyut | Singlet | `𝒪_SM` ile aynı kuantum sayıları | Karışım türü | Hesaplandı mı? |
|---|---|---|---|---|---|---|
| M01 | `Q̄_L C_d H d_R` | 4 | ✓ | ✓ | `𝒪_SM`'in kendi bileşeni (`Z_O`) | hayır |
| M02 | `Q̄_L C_u H̃ u_R` | 4 | ✓ | ✓ | `𝒪_SM`'in kendi bileşeni (`Z_O`) | hayır |
| M03 | `L̄_L C_e H e_R` | 4 | ✓ | ✓ | `𝒪_SM`'in kendi bileşeni (`Z_O`) | hayır |
| M04 | `U_{SM,Y}` | 4 | ✓ | ✓ | **zorunlu** karışım | hayır |
| M05 | toplam türevler `∂_μ J^μ` | 4 | ✓ | kısmen | bazdan düşülebilir | hayır |
| M06 | EOM-vanishing kombinasyonlar | 4 | ✓ | kısmen | redundant | hayır |
| M07 | `ψ f̄ f` (ψ'li Yukawa) | 4 | ✓ | ✗ (ek ψ) | ψ-sayısı/simetri analizi gerekir | hayır |
| M08 | dört-fermiyon | 6 | ✓ | ✗ | **karışmaz** (boyut) | — |
| M09 | `(H†H)𝒪_SM` | 6 | ✓ | ✗ | **karışmaz** (boyut) | — |

---

## 2. Zorunlu karışım: M04

`𝒪_SM` (`main.tex:2149`) ile `U_{SM,Y}` (`main.tex:2255`) aynı alan içeriğine ve aynı monom yapısına
sahiptir:

```
U_{SM,Y} + U_Y = Q̄_L (Y_d + C_d ψ/Λ) H d_R
                + Q̄_L (Y_u + C_u ψ/Λ) H̃ u_R
                + L̄_L (Y_e + C_e ψ/Λ) H e_R + h.c.
```

**Sonuç (yapısal):** renormalizasyon grubu altında fiziksel olarak yalnızca toplam katsayı görünür;
`𝒪_SM` tek başına "ayrı" bir operatör değildir. Bu, `C_f ≠ Y_f` iddiasıyla **çelişmez** — metin
böyle bir eşitlik/farklılık iddiası içermez; yalnızca iki ayrı sembol kullanır (`main.tex:2157`,
`2255`).

**Sonuç (hesaplanmış):** yok. `Z_Oi` katsayıları, koşma ve şema bağımlılığı verilmemiştir.

---

## 3. Flavour karışımı belirtilmemiştir

Metin, flavour matrislerinin ve **karışım kısıtlarının** belirtilmediğini iki yerde açıkça söyler:

- `main.tex:2186`: "A generation-dependent assignment has not been demonstrated because the flavour
  matrices and their **mixing constraints are unspecified**."
- `main.tex:1097`: "… require explicit `(Y_f, C_f)` textures and compatibility with flavour mixing,
  **none of which is specified here**."

Metinde geçen "mixing" kelimesinin tamamı (4 kez: `1097`, `1152`, `2186`, `5750`) flavour mixing
veya Hessian off-diagonal karışımı bağlamındadır; **kuantum operatör karışımı** bağlamında hiçbir
ifade yoktur.

**Baz için sonuç:** 27 karmaşık operatörlük flavour-düzeyi sayım (`Q48_OPERATOR_MIXING_LEDGER.json`
→ `operator_basis_counting`) yalnızca **yapısal** bir sayımdır. Gerçek doku (texture)
belirtilmediği için katsayı düzeyinde bir baz kurulamaz. Bu paket hiçbir doku **varsaymaz**.

Sayımın varsayımları (açıkça yazılmıştır): üç fermiyon nesli (`main.tex:2196`), sağ-elli nötrino yok,
flavour-düzeyi sayım → `C` matris boyutu **varsayılmamıştır**.

---

## 4. Karışım için gereken girdiler (beşi de eksik)

1. uygun operatör bazısı (boyut 4, gauge-singlet, flavour-düzeyi),
2. SM simetri kısıtları (SU(3)×SU(2)×U(1), CP),
3. hesaplama düzeni (en az tek ilmek),
4. şema ve μ seçimi,
5. EOM-redundant operatörlerin bazdan çıkarılması.

---

## 5. EOM-redundant operatörler hakkında metinde ne var?

`main.tex:2443–2446` yalnızca bir örnek verir: "The ordinary Yukawa potential is already accounted for
in the off-shell trace and its EOM reduction, so no separate `−g^{μν}U_{SM,Y}` term is added a second
time." Bu, enerji-momentum tensörü bağlamında bir *çift sayım* uyarısıdır; sistematik bir
redundant-operatör analizi değildir (`Q48-L15`).

---

## 6. Hermitiklik ve gauge kısıtları

- `𝒪_SM` Hermitik (h.c. dahil; N1 ile doğrulandı, sapma `1.8e-15`).
- Her monom gauge-singlet; `ψ` singlet (`main.tex:2145`).
- Hermitik bazda `Z` matrisi Hermitik kisitle bağlıdır; karışım yalnızca gauge-singlet operatörlerle
  mümkündür.

Bunlar karışımı **kısıtlar**, hesaplamaz.

---

## 7. Sonuç

Karışım defteri **kurulmuştur** (9 eleman, zorunlu M04 işaretli, flavour belirsizliği kayıtlı), ancak
**hiçbir karışım katsayısı hesaplanmamıştır**. Karışımın bir sonuç olarak sunulması Q48 kapsamı
dışındadır ve kaynakta dayanağı yoktur.

---

## Tamamlananlar

- 9 elemanlı baz defteri boyut/singlet/kuantum-sayısı sütunlarıyla kuruldu.
- Zorunlu `𝒪_SM` ↔ `U_{SM,Y}` karışımı (M04) yapısal olarak gerekçelendirildi.
- Flavour karışımının metinde **belirtilmediği** üç satır numarasıyla kaydedildi (`1097`, `1152`, `2186`).
- "mixing" kelimesinin metindeki 4 geçişinin hiçbirinin kuantum operatör karışımı olmadığı doğrulandı.
- Boyut-6 operatörlerin karışmadığı (M08, M09) ve toplam türev/EOM sınıflarının bazdan düşülebilir
  olduğu kaydedildi.

## Kalanlar

- `Z_O`, `Z_Oi` katsayıları: **hesaplanmadı**.
- Flavour dokuları ve karışım kısıtları: **belirtilmemiş** (varsayılmayacak).
- Sistematik EOM-redundant baz analizi: **yok**.
- Tek-ilmek karışım matrisi ve `γ_O`: **yok**.

## Formal operatör tanımı

Level A tamam (`KANONIK_OSM_OPERATOR_TANIMI_Q48.md`); karışım defteri bu tanımın üzerine kuruludur.

## Renormalize operatör durumu

**EKSİK.** Karışım defteri `RENORMALIZED_OPERATOR_DEFINED` etiketini kazandırmaz: baz ve karışım
*yapısı* listelenmiş, katsayılar verilmemiştir.

## Fiziksel beklenti değeri durumu

**TANIMSIZ.** Karışım hesaplanmadığı için `⟨𝒪_SM⟩_R`'nin flavour yapısı da belirlenemez; ayrıca
kuantum durumu ve termal geçmiş yoktur.

## Q47 kararının güncel durumu

`OPERATOR_NOT_PHYSICALLY_SPECIFIED` — değişmedi. Flavour karışım kısıtlarının belirtilmemiş olması
(`main.tex:2186`) Q47'nin "fiziksel olarak belirtilmemiş" hükmünü **destekler**.

## Sonraki araştırma sorusu

`Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION`: belirlenmiş şemada tek-ilmek karışım matrisi ve `γ_O`.

## Mühendislik/nümerik doğrulama olgunluğu (%)

Karışım defteri bileşeni: **%100** (9 eleman + zorunlu karışım + flavour belirsizliği belgelendi).
Karışım katsayısı hesabı: **%0**. Paket geneli: **%90.0** (mühendislik/nümerik).
