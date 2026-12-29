# EOM ve Toplam Türev İndirgemesi (Q50)

Kaynak: `Q50_REDUCTION.json` (6 adım), `Q50_NUMERIC_IDENTITIES.json` (N6–N8, N12).

---

## 1. Araştırma sorusu

Boyut-5 ham adaylar arasında hangi ilişkiler toplam türev, integrasyonla parçalama ve hareket denklemi
kaynaklıdır; bu ilişkiler hangi varsayımlara dayanır ve hangi operatör hangisine dönüşür?

## 2. Kullanılan kaynaklar

- `main.tex:2250` — `V_H` (Higgs EOM'in potansiyel kısmı)
- `main.tex:2267` — `−(D_μH)†D^μH − V_H(H)` (kanonik kinetik terim → EOM normalizasyonu)
- `main.tex:2236–2238` — kovaryant türev tanımı
- Q49 `Q49_CLOSURE.json` → `eom_derivative: BASIS_NOT_REDUCED` (Q50 bu boşluğu kapatır)

## 3. Matematiksel yöntem

Altı indirgeme adımı (`RED-*`), her biri: özdeşlik + varsayım + etki + doğrulama kimliği.

| ID | Tür | Özdeşlik | Etki |
|---|---|---|---|
| RED-IBP-1 | IBP | `□(H†H)=∂²(H†H)` | `C4 ≡ −C2 (mod TD)` |
| RED-IBP-2 | Leibniz | `∂_μ[ψ(D^μH)†H] = ∂_μψ(D^μH)†H + ψ(D²H)†H + ψ(D^μH)†D_μH` | `C1 = TD − ½C2 + (i/2)C3 − ψH†D²H` |
| RED-CUR-1 | tanım | `(D^μH)†H = ½∂^μ(H†H) + (i/2)J^μ` | C3'ün gauge-invariant tanımı |
| RED-EOM-1 | H EOM | `D²H = μ_H²H − 2λ_H(H†H)H` | `ψH†D²H → μ_H²·(ψH†H) − 2λ_H·A1` |
| RED-EOM-2 | H EOM | `∂_μJ^μ = i[H†D²H − h.c.] = 0` | `C3 → TD` |
| RED-EOM-3 | H EOM | `□(H†H) = 2(DH)†DH + 2H†D²H` | `C2 → A1 + ψH†H` |

**Varsayımlar (açıkça):** (i) düz uzayda yüzey terimleri atılır; (ii) H'nin kinetik terimi kanoniktir
(`2267`); (iii) `ψH†H` alt-boyut operatörü tam bazda tutulur.

## 4. Operatör bazının sonucu

```
off-shell (15)  --[C4, TD]-->  IBP (14)  --[C1,C2,C3 + H EOM]-->  EOM/fiziksel (11)
```

| Liste | İçerik | Sayı |
|---|---|---|
| Off-shell | 1 A + 8 B + 4 C + 2 M | 15 |
| IBP | C4 çıkarıldı | 14 |
| EOM | C1, C2, C3 çıkarıldı | **11** |

**Kritik ayrım (korunmuştur):** bir operatörün hareket denklemiyle başka bir sektöre taşınabilmesi,
onun fiziksel etkisinin otomatik olarak **sıfır** olduğu anlamına **gelmez**. C1/C2/C3'ün etkisi
`ψH†H` (boyut 3) ve `ψ(H†H)²` üzerinden **yeniden ortaya çıkar**.

## 5. Sayısal/cebirsel doğrulama

| ID | Kontrol | Sapma |
|---|---|---|
| N6 | `(DH)†H = ½∂(H†H) + (i/2)J` | `0.0` |
| N6 | `Im(J)=0` | `0.0` |
| N7 | `∂·J = i[H†D²H−h.c.]`, EOM'da `0` | `1.4e-17` |
| N8 | IBP zinciri (C1 ↔ C2, C3) | `0.0` |
| N12 | 15−1 = 14, 14−3 = 11 | ✓ |

Rastgele kompleks `H`, `∂H`, `W`, `B` değerleri ve keyfi `g, g'` ile çalışıldı; sonuçlar örneğe bağlı
değildir (cebirsel özdeşlikler).

## 6. Fiziksel yorum

- İndirgeme **baz seçimini** belirler, **fiziksel etkiyi** silmez. Bu nedenle alt-boyut `ψH†H`
  operatörünün bazda tutulması bir **zorunluluktur**; çıkarılırsa 11 operatör bağımsız olmaz.
- `∂_μψ J^μ` yapısı yalnızca EOM üzerinde toplam türeve iner; off-shell'de gerçek bir türev
  etkileşimidir. Bu, Q49'un `BASIS_NOT_REDUCED` etiketinin kapatılmasının neden önemli olduğunu gösterir.
- İndirgeme zinciri, boyut-5 sektörünün **boyut-3 sektörle** karıştığını ortaya koyar: Q49'un
  "alt-boyut karışımı yok" (CL4 `NOT_APPLICABLE`) ifadesi **fermiyonik** `𝒪_SM` için doğruydu; bosonik
  ψ sektörü için **geçerli değildir**.

## 7. Sınırlamalar

1. Eğrilik sektöründeki `ψ□R` benzeri yapılar için aynı analiz yapılmadı (kapsam dışı).
2. Yüzey terimlerinin atılması, alanların sonsuzda sönmesi varsayımına dayanır.
3. `μ_H²`, `λ_H` ve `ψH†H` katsayıları **sayısal değil** — indirgeme sembolik düzeyde doğrudur.
4. Alan yeniden tanımlamaları (field redefinition) ile alternatif indirgeme yolları incelenmedi;
   yalnızca IBP + EOM kullanıldı.

## 8. Karar

İndirgeme **tamamlandı ve gerekçelendirildi**: 15 → 14 → 11. Q49'un `BASIS_NOT_REDUCED` etiketi bu
sektör için kapatıldı; ancak **fermiyonik** sektörde (Q49) aynı iş yapılmadığı için Q49 kararı
değişmez.

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — alt-boyut karışımının bir-ilmek defterine nasıl gireceği.

---

## Tamamlananlar

- Altı indirgeme adımı, özdeşlik/varsayım/etki/doğrulama alanlarıyla yazıldı.
- Üç liste (15/14/11) ve aralarındaki geçişler kanıtlandı.
- "İndirgeme ≠ etkisizlik" ayrımı vurgulandı ve alt-boyut karışımı zorunlu koşul olarak kaydedildi.

## Kalanlar

- Alan yeniden tanımlaması ile alternatif indirgeme: incelenmedi.
- Eğrilik sektörü: kapsam dışı.
- Katsayılar: yok.

## Bilimsel karar

İndirgeme geçerli; fiziksel bağımsız baz 11; alt-boyut `ψH†H` ayrı tutulmalıdır.

## Mühendislik/nümerik olgunluk (%)

%95.0 (paket geneli).

## Fiziksel tamamlanma (%)

%0.0.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`.
