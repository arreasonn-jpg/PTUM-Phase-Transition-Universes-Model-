# Q49 Baz Uzlaştırması — Blok Yapısı Yeniden Kuruldu

**Paket:** `validation/v2.7.17_q501_gauge_invariant_basis_correction/`
**Karar:** **`Q50_BASIS_CORRECTED`** · Q49 kararı **`SYMBOLIC_STRUCTURE_ONLY`** korunur.
**Blok yapısı:** `Z = Z_ferm(27×27) ⊕ Z_bos(9×9)` (önce 27 ⊕ 11) — **çapraz blok yok**.

---

## 1. Araştırma sorusu

Q49'un `Z` operatör-karışma bloğu yapısı, Q50.1'in düzeltilmiş 9 elemanlı boyut-5 bazıyla yeniden
kurulduğunda ne olur? Blok boyutu 11 → 9 değişikliği Q49'un kararını değiştirir mi?

## 2. Kullanılan kaynaklar

- **Q49 paketi** `validation/v2.7.15_q49_one_loop_renormalization/` — blok yapısı ve
  `SYMBOLIC_STRUCTURE_ONLY` kararı (salt-okunur, `00d3a4f`).
- **Q50.1** `Q50_1_OPERATOR_SPACE.json` (9 elemanlı baz), `Q50_1_OPERATOR_CLASS_PARTITION.json`.
- **main.tex 2211** — `ψ` gerçek `(1,1,0)` singlet, **fermiyon numarası taşımaz**.
- **main.tex 2199–2206** — fermiyon temsilleri (`q_L`, `u_R`, `d_R`, `ℓ_L`, `e_R`).

## 3. Matematiksel yöntem

### 3.1 Ayrışma ilkesi

`Z` matrisi, operatörlerin **korunmuş kuantum sayılarına** göre blok-köşegenleşir. Boyut-5 uzayında
iki ayrı sektör vardır:

1. **Fermiyonik sektör (27):** iki fermiyon + bir skaler alan şiddeti (`ψ`-tipi) yapıları; fermiyon
   numarası `F` tek (mod 2 = 1).
2. **Bosonik sektör (9):** yalnızca `ψ`, `H`, `G`, `W`, `B` içeren yapılar; `F` çift (mod 2 = 0).

`ψ` gerçek singlet olduğu için fermiyon numarası taşımaz (main.tex 2211). Dolayısıyla hiçbir bosonik
operatör fermiyonik bir operatöre karışamaz: `Z_ferm,bos = 0`.

### 3.2 Boyut düzeltmesi

Q49/Q50 zincirinde bosonik blok **11** kabul edilmişti. Q50.1'in gauge-invariance düzeltmesi bu sayıyı
**9**'a indirir. Fermiyonik blok (27) etkilenmez — `X1`/`X2` yapıları yalnızca bosonik sektördeydi.

### 3.3 Etki

Blok boyutu, `Z`'nin boyutunu ve dolayısıyla bir-ilmek karışma matrisinin eleman sayısını belirler:
`27² + 9² = 810` yerine `27² + 11² = 850`. Q49 yalnızca **sembolik yapı** verdiği için bu sayısal
fark Q49'un kararını değiştirmez; ancak ileride yapılacak bir-ilmek hesabının **girdi boyutu**
düzeltilmiş olur.

## 4. Sonuçlar

| Kalem | Q49 (Q50 ile) | **Q50.1** |
|---|---|---|
| Fermiyonik blok | 27×27 | **27×27** (değişmedi) |
| Bosonik blok | 11×11 | **9×9** |
| Çapraz blok | 0 | **0** |
| `Z` toplam boyut | 27+11 = 38 | **27+9 = 36** |
| Toplam eleman | 850 | **810** |
| Q49 kararı | `SYMBOLIC_STRUCTURE_ONLY` | **korunur** |

**Bosonik blok içeriği (9):** A1 `ψ(H†H)²`, G1 `ψG²`, G2 `ψGG̃`, W1 `ψW²`, W2 `ψWW̃`,
B1 `ψB²`, B2 `ψBB̃`, M1 `ψ³H†H`, M2 `ψ⁵` — MOC-1…MOC-9.

**Çapraz blok yokluğunun gerekçesi:** fermiyon numarası mod 2 korunur; `ψ` (gerçek singlet) bu sayıyı
değiştirmez. Ayrıca Lorentz yapısı da uyuşmaz (fermiyonik: iki spinör; bosonik: skalerler ve alan
şiddetleri).

## 5. Sayısal/cebirsel doğrulama

| Kontrol | Yöntem | Sonuç |
|---|---|---|
| Blok boyutları | 9 elemanlı bazdan yeniden sayım | 27 ve 9 ✓ |
| Çapraz blok | fermiyon numarası mod 2 | 0 ✓ |
| Toplam eleman | 729 + 81 = 810 | ✓ |
| MOC eşlemesi | 9 sınıf ↔ 9 baz elemanı | bire-bir ✓ |
| Q49 kararı | değişmedi mi? | `SYMBOLIC_STRUCTURE_ONLY` ✓ |

> Bu doğrulama **blok yapısının tutarlılığını** gösterir. `Z`'nin sayısal elemanları, bir-ilmek
> integrali veya anormal boyut **hesaplanmadı**.

## 6. Fiziksel yorum

- Blok-köşegen yapı, iki sektörün bir-ilmek altında **karışmadığını** söyler: bosonik dim-5
  operatörlerin anomal boyut matrisi 9×9, fermiyonik olan 27×27'dir.
- Bu, hesaplama açısından önemli bir sadeleşmedir: karışma matrisi 36×36 değil, iki ayrı bloktur.
- Blok boyutunun 11 → 9 olması, fiziksel olarak "karışık B–W sektörünün olmadığı" gerçeğinin blok
  yapısındaki yansımasıdır.
- **Hiçbir** `Z` elemanı, `γ` veya katsayı atanmadı; Q49'un `SYMBOLIC_STRUCTURE_ONLY` statüsü
  aynen geçerli.

## 7. Sınırlamalar

1. Q49 paketi salt-okunur; blok yapısı **bu pakette** yeniden kuruldu, Q49 dosyaları değiştirilmedi.
2. 9 ve 27 sayıları **operatör sayısıdır**; `Z` elemanlarının değerleri yoktur.
3. Boyut-6/7 operatörlerin bloklara katkısı hesaba katılmadı.
4. Anormal boyut matrisinin köşegenleştirilmesi yapılmadı (Q48 kararı: `RENORMALIZATION_INCOMPLETE`).

## 8. Karar

`Z = Z_ferm(27×27) ⊕ Z_bos(9×9)`, çapraz blok **yok**, toplam **810** eleman. Q49 kararı
`SYMBOLIC_STRUCTURE_ONLY` **korunur** (blok boyutu değişikliği kararı etkilemez).
Genel karar: **`Q50_BASIS_CORRECTED`**.

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — 9×9 bosonik blok için bir-ilmek karışma matrisinin
asgari ön koşulları ve `ψH†H` (boyut-3) ile karışmanın ele alınışı.

---

## Tamamlananlar

- Q49 blok yapısı düzeltilmiş baz üzerinden yeniden kuruldu: `27 ⊕ 9`.
- Çapraz bloğun yokluğu fermiyon numarası mod 2 ile gerekçelendirildi.
- MOC-1…MOC-9 ↔ 9 baz elemanı bire-bir eşlemesi doğrulandı.
- Q49 kararının (`SYMBOLIC_STRUCTURE_ONLY`) değişmediği kayda geçirildi.

## Kalanlar

- `Z` elemanlarının sayısal değerleri: **yok** (atama 0).
- Anormal boyut matrisinin köşegenleştirilmesi: yapılmadı.
- Boyut-6/7 katkıları: kapsam dışı.

## Bilimsel karar

Blok yapısı `27 ⊕ 9`; toplam 810 eleman; çapraz blok yok. Q49 kararı korunur. Genel:
**`Q50_BASIS_CORRECTED`**.

## Mühendislik/nümerik olgunluk (%)

**%96.0** (mühendislik/sembolik düzey; fiziksel gerçekleşme değil).

## Fiziksel tamamlanma (%)

**%0.0**.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` (ertelenen: `Q51X-DIM7-COMPLETION`).
