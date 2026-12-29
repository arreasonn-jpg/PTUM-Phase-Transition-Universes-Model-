# EOM, Eşik Eşleşmesi ve Vev Ayrımı

## 1. Beş ayrı nesne

| Kimlik | Nesne | Durum | UV karışım mı? |
|---|---|---|---|
| **E1** | dim-5 UV operatör karışımı (bu raporun konusu) | `CONDITIONAL_BENCHMARK_COMPUTED_NONZERO` | **evet** |
| **E2** | ψ EOM kaynak ilişkisi | `EXISTS_NOT_ADM` | **hayır** |
| **E3** | vev sonrası dim-4 etkin operatör | `TREE_LEVEL_ONLY` | **hayır** |
| **E4** | eşik düzeltmesi / matching | `NOT_COMPUTED` | **hayır** |
| **E5** | alan yeniden tanımları (`Z_ψ`, `Z_H`) | `NOT_COMPUTED` | **hayır** |

## 2. E2 — ψ EOM iki sektörü bağlar

```
□ψ − m_ψ²(αΦ²/E_th² − 1)ψ − λ_ψψ³ − g_ψH ψ H†H − O_SM/Λ = 0
```

`main.tex:2096-2102`. Fermiyonik operatör **ψ için kaynak** görevindedir; iki sektör dinamik olarak
bağımsız **değildir**.

**Ama:** bu bir **anormal boyut girdisi değildir**. Alan yeniden tanımı `≥ 8` alanlı yapılar
üretir (`O_SM(H†H)²/(Λm²)`), yani dim-5 EFT bazına **girmez**. Q52'nin CH3/CH4 kayıtlarıyla
aynı sonuç.

## 3. E3 — vev indirgemesi

```
−(ψ/Λ) Q̄_L C_d H d_R → −ψ f̄ (y^S_{ψf} + i y^P_{ψf}γ₅) f ,  y^S = c^S v/(√2Λ),  y^P = c^P v/(√2Λ)
```

Agac düzeyi, döngü yok → `1/ε` kutbu **üretmez**. Bu indirgeme **UV karışım kanıtı olarak
kullanılmadı** (`vev_used_as_uv_proof: false`).

**Dikkat:** `c^P` (pseudoskalar) bileşeni **yalnızca burada** ortaya çıkar; dim-5 yapıda
`Q̄_Lγ₅d_R = 0` olduğu için yoktur. Dolayısıyla Q53'ün kutup hesabı ile vev indirgemesi
**farklı yapıları** konuşur.

## 4. E4 — eşik/matching

`μ ~ v` civarında finite matching koşulları kanonik olarak **seçilmemiştir** (`main.tex:5857`).
Hesaplanmadı. Bu kanal, vev indirgemesinden gelen dim-4 `ψ f̄ f` katsayılarının **koşucu**
davranışını etkiler; UV karışımıyla karıştırılmamalıdır.

## 5. E5 — alan yeniden tanımları

`Z_ψ`, `Z_H` tanımlı değildir ve Q53 hesabına **katılmamıştır** (varsayım AS9). Tam bir `γ` için
zorunludur.

## 6. Karıştırılması yasak olan çıkarımlar

| Yasak çıkarım | Gerekçe |
|---|---|
| "ψ EOM iki sektörü bağlıyor ⟹ UV karışım var" | EOM bir **eşik/alan** ilişkisidir, ADM değildir. |
| "vev indirgemesi karışımı kanıtlar" | Agac düzeyi; döngü ve kutup yok. |
| "dim-4 sektör karışımı dim-5 karışımıdır" | Boyut farklı; ayrı hesap gerekir. |
| "eşik düzeltmesi β fonksiyonudur" | Farklı nesneler; `μ` ve reçete yok. |
| "alan yeniden tanımı karışım matrisine katılır" | Katkı **ayrı** raporlanmalı; burada yok. |

## 7. Q53'ün konumu

Q53 yalnızca **E1**'i hesaplar (ve yalnızca koşullu benchmark hattında). Diğer dört nesne
**ayrı** tutulur ve hiçbiri UV karışım kanıtı olarak kullanılmaz.

## 8. Kapsam notu

Bu belgedeki tek UV karışım nesnesi **E1**'dir ve o da yalnızca **koşullu benchmark** hattında
hesaplanmıştır. E2–E5 hiçbir koşulda UV karışım kanıtı sayılmaz; E1'in koşullu ifadesi bir
**PTUM katsayısı değildir** ve kanonik karar `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS` olarak kalır.
