# Karşıterim, `Z_{A1,F_d}` ve Anormal Boyut

> **Kapsam uyarısı:** Bu belgedeki tüm sayısal yapılar **koşullu benchmark** hattına aittir.
> `C_d` ve `Y_d` değerleri kanonik olarak verilmediği için bunlar **PTUM katsayısı değildir**.

## 1. Karşıterim

`1/ε` kutbu, `A1` ile **aynı dış alan yapısına** sahip yerel bir terimle soğurulmalıdır:

```
δL_{A1} = −(1/Λ) · (1/16π²ε) · 12 · Re tr[C_d Y_d† Y_d Y_d†] · ψ(H†H)²
```

| Özellik | Değer |
|---|---|
| Alan içeriği | ψ, H, H†, H, H† — **A1 ile aynı** |
| Türev yapısı | **yok** (kutup momentumdan bağımsız) |
| Gauge | singlet (`SU(3) × SU(2) × U(1)`) ✓ |
| `ψ` gücü | 1 (A1 ile aynı; ψ-paritesi tek) ✓ |
| Tek anlamlılık | ψ + 4H yapısındaki tek dim-5 operatör A1'dir (Q50.1 bazı; varsayım **AS7**) |

## 2. `Z` matrisi

Tanım `O_i^{bare} = Z_{ij} O_j^{ren}`, karşıterim `δL = −(1/ε)ΔO` ⟹ `Z = δ + Δ/ε`:

```
Z_{A1,F_d} = − (12/(16π²ε)) · Re tr[C_d Y_d† Y_d Y_d†] + O(1/ε²)
```

| Girdi | Durum |
|---|---|
| `Z_{A1,F_d}` (çapraz) | **hesaplandı (koşullu, sembolik)** |
| `Z_{A1,A1}` (diyagonal) | **hesaplanmadı** |
| `Z_{F_d,F_d}` (diyagonal) | **hesaplanmadı** |
| `Z_ψ, Z_H, Z_f` alan `Z`'leri | **hesaplanmadı** |
| Sayısal değer | **yok** (`no_numeric_value: true`) |

## 3. Anormal boyut

```
γ = Z^{-1} μ dZ/dμ ,     Z = δ + a/ε  ⟹  γ^{(0)} = −2a
```

```
γ^{(0)}_{A1,F_d} = − (24/(16π²)) · Re tr[C_d Y_d† Y_d Y_d†]
```

| Kontrol | Değer |
|---|---|
| `1/ε` katsayısı `a` | **12** |
| `γ` çarpanı | **−24 = −2 × 12** ✓ (kontrol N20) |
| Boyut | 0 (boyutsuz) ✓ |
| RG denklemi | `dC_{A1}/d ln μ = (γ^T C)_{A1} = γ_{A1,F_d} C_{F_d} + …` |

## 4. `β` fonksiyonuna geçiş — yapılmadı

`β` fonksiyonu buradan **türetilmez**, çünkü:

* `C_f` ve `Λ` PTUM'da **serbest parametrelerdir** (`main.tex:2362`),
* alan `Z`'leri ve diyagonal `Z` girdileri yoktur,
* ölçek `μ`'nün koşucu davranışı için başlangıç koşulu tanımlı değildir,
* karışım matrisinin diğer elemanları (27 + 9'luk bloklar) hesaplanmamıştır.

## 5. Alan ve operatör renormalizasyonunun ayrılması

| Katkı | Durum |
|---|---|
| Operatör karışımı (bu hesap) | **hesaplandı (koşullu)** |
| Dış bacak alan renormalizasyonu (`Z_ψ^{1/2}`, `Z_H^{1/2}`) | **katılmadı / hesaplanmadı** |
| Kütle ve dalga fonksiyonu yeniden tanımları | hesaplanmadı |
| Eşik düzeltmeleri | hesaplanmadı |

Bu nedenle tam bir `γ` için bu belgedeki ifade **zorunlu bir alt katkıdır**, tamamı değildir.

## 6. Neden bu bir PTUM sonucu değildir

1. `C_d` matris boyutu, texture'ı ve değeri kanonik olarak **yok**.
2. `Y_d` değerleri **yok**.
3. `Λ` değeri **yok**.
4. Operator renormalizasyon reçetesi (MS̄ benzeri kutup çıkarımı, ölçek) **tanımlı değil**.
5. `CP(ψ)` tanımlı değil → A1'in CP yorumu yapılamaz.
6. Farklı-bacak karışımı için ADM konvansiyonu kanonik metinde **tanımlı değil** (varsayım **AS6**).

Bu altı madde nedeniyle `Q53_CANONICAL_DECISION.json → verdict` **`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`**
olarak kalmaktadır ve bu belgedeki ifadeler **kanonik karar yerine kullanılamaz**.

## 7. Ne zaman PTUM sonucuna dönüşür

| Koşul | Sonuç |
|---|---|
| `C_d`, `Y_d` için kanonik 3×3 şema + değerler | `γ` sayısal olur |
| `Λ`, `μ` tanımlanırsa | koşucu çözüm başlatılabilir |
| `Z_ψ`, `Z_H` hesaplanırsa | alan katkıları eklenir |
| ADM konvansiyonu tanımlanırsa | "karışım" etiketi kanonik olur |
| `CP(ψ)` tanımlanırsa | CP yorumu yapılabilir |
