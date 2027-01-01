# Wilson Katsayısı RG Akışı (Q49)

Kaynak: `Q49_WILSON_RG_FLOW.json`.

**Sonuç önden:** akış denklemleri **sembolik olarak** yazıldı ve cebirsel tutarlılıkları doğrulandı;
`C_f`, `Λ`, `γ_O` için **hiçbir değer** verilmedi (`SYMBOLIC_ONLY`).

---

## 1. Kurulum

Renormalize etkileşim:

```
L_int^R = − (ψ_R / Λ_R) [𝒪_SM]_R(μ)
[𝒪_SM]_R(μ) = Z_O(μ) 𝒪_SM + Σ_i Z_Oi(μ) 𝒪_i
```

`𝒪_SM` kendi içinde `C_{u,d,e}` matrislerini taşır; dolayısıyla "Wilson katsayısının koşması" ile
"operatörün koşması" aynı RG yapısının iki yüzüdür.

---

## 2. Denklemler

```
(1)  μ d/dμ C_f(μ) = C_f(μ) γ_O(μ)                       (matris, transpozesiz)
(2)  μ d/dμ Λ = 0                                         (EFT bookkeeping)
(3)  μ d/dμ [ (C_f(μ)/Λ) ⟨[𝒪_SM]_R(μ)⟩ ] = 0              (kaynak RG değişmezliği)
```

**Türetim (3'ten 1'e):** `C Z = sabit` (μ-bağımsız) ve `dZ/dt = −γ Z` (`t = ln μ`) ise
`d(CZ)/dt = ĊZ + CŻ = 0 ⇒ ĊZ = CγZ ⇒ Ċ = Cγ` (`Z` tersinir).

**Transpozisyon konvansiyonu:** `Z` operatöre soldan çarptığı için (`𝒪^R = Z𝒪^B`), katsayının akışı
**transpozesiz** yazılır. Bu, literatürde sık karışan bir noktadır; Q49 tek bir konvansiyon seçip
tüm belgelerde aynı biçimi kullanır (bkz. `ANORMAL_BOYUT_MATRISI_Q49.md` §2).

---

## 3. `Λ`'nın rolü

- `Λ` **koşmaz**: EFT içinde bir ölçek (bookkeeping) parametresidir.
- `Λ`'nın **değeri ve UV kökeni** fiziksel girdidir; metin değer vermez (`main.tex:2827`) ve
  boyut tablosu `[Λ]=1` der (`2356`).
- Bu nedenle kaynak teriminin ölçek bağımlılığı **tamamen** `C_f(μ)`, `Z_ψ^{1/2}(μ)` ve
  `⟨[𝒪_SM]_R(μ)⟩` içinde toplanır.

---

## 4. Cebirsel doğrulama (komut etmeyen matrisler)

`N6` kontrolü: 3×3 **karmaşık rastgele** (dolayısıyla komut etmeyen) `Z` ve `Ż` matrisleriyle
`γ := −ŻZ⁻¹`, `C := Z⁻¹` alınarak

```
Ċ Z + C Ż = 0        (artık ≤ 1e-10; gerçekleşen: 5e-16)
```

Rastgele matrislerle çalışıldığı için bu bir **fizik hesabı değil**, konvansiyonun cebirsel
tutarlılığının doğrulamasıdır.

---

## 5. Gereken β fonksiyonları (hiçbiri yok)

| Fonksiyon | Rol | Durum |
|---|---|---|
| `γ_O` | operatörün koşması | **yok** |
| `β(C_f)` | Wilson katsayısının koşması | **yok** (yalnızca `= Cγ` biçimi) |
| `γ_f, γ_H` | alan renormalizasyonu (kaynak katsayısına `Z_ψ^{1/2}` üzerinden girer) | **yok** |
| `β(Y_f)` | Yukawa bloğunun koşması (zorunlu karışım nedeniyle gerekli) | **yok** |

`main.tex`'te `anomalous dimension`, `beta function` ifadeleri **0 kez** geçer (yokluk taraması).

---

## 6. Şema bağımlı vs şema bağımsız

| Şema bağımlı (ara) | Şema bağımsız (fiziksel) |
|---|---|
| `Z_O`, `Z_Oi`, `γ_O` | `(C_f/Λ) · ⟨[𝒪_SM]_R⟩` toplamı |
| `C_f(μ)`, `μ_R` | — |
| `y_ψf^eff = Re[(C_f)_ii] v_H/(√2Λ)` (`main.tex:1311`) | gözlenebilir kaynak şiddeti |

Son satır metinde **girdi** olarak kullanılır: metin `v_H`'yi "sabit kırılmış-faz beklenti değeri"
sayar ve `y^eff`'i tanımlar, ama `C_f` değerleri yoktur → `y^eff` hesaplanamaz.

---

## 7. Fiziksel yorum: bu akış neyi **vermez**

`μ dC/dμ = Cγ` çözülebilse bile elde edilen şey **operatörün ölçek koşmasıdır**; `⟨𝒪_SM⟩`'in değeri
kuantum durumuna (vakum / termal / denge-dışı), termal ve Higgs geçmişine ve `C_f/Λ` değerlerine bağlıdır.
Bu ayrım Q49'un 5. sorusunun çekirdeğidir (`PSI_KAYNAK_TERIMI_RG_TUTARLILIGI_Q49.md`).

---

## Tamamlananlar

- Üç akış denklemi (operatör, `Λ`, kaynak değişmezliği) yazıldı.
- `Λ`'nın koşmadığı ve fiziksel rolünün ne olduğu netleştirildi.
- Akış denkleminin cebirsel tutarlılığı komut etmeyen matrislerle doğrulandı (N6).
- Gereken dört β fonksiyonu listelendi ve hiçbirinin metinde olmadığı yokluk taramasıyla gösterildi.
- Şema bağımlı ara nicelikler ile şema bağımsız fiziksel nicelik ayrıldı.

## Kalanlar

- `γ_O`, `β(C_f)`, `γ_f/γ_H`, `β(Y_f)`: **yok**.
- `C_f`, `Λ` değerleri: **yok**.
- Akışın çözümü (koşan `C_f(μ)`): **yapılamaz**.

## Operatör bazının durumu

Akış matrisinin boyutu baz tarafından belirlenir; boyut-5 bozonik sınıflar eksik olduğu için akış
matrisi de **tam değil** (KE).

## Tek-ilmek hesabının durumu

**YAPILAMADI** — `β` fonksiyonları tek-ilmek kutup katsayılarından doğar; katsayı yok → `β` yok.

## Anormal boyut matrisi

**ÜRETİLMEDİ**; akış denklemi onu girdi olarak kullanır (`Cγ`), dolayısıyla akış da değer olarak
yazılamaz.

## Wilson katsayısı RG akışı

**SYMBOLIC_ONLY.** Denklemler doğru ve doğrulanmış; katsayı/değer yok. Bu, Q48'in
`RENORMALIZATION_INCOMPLETE` hükmünü **destekler**.

## Q48 kararının güncel durumu

`RENORMALIZATION_INCOMPLETE` — **değişmedi**.

## Sonraki araştırma sorusu

`Q50-PSI-DIM5-BOSONIC-BASIS` (akış matrisinin tam boyutunu belirler).
Ertelenen: `Q50X-ONE-LOOP-Z-MATRIX`.

## Mühendislik/nümerik doğrulama olgunluğu (%)

Wilson RG bileşeni: **%100** (denklemler + cebirsel doğrulama). Katsayı bileşeni: **%0**.
Paket geneli: **%88.0** (mühendislik/nümerik; fizik tamamlanması %0.0).
