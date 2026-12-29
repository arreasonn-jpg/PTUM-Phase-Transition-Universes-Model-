# Higgs ve Türev Operatörleri (Q50)

Kaynak: `Q50_OPERATOR_SPACE.json` (sınıf A ve C), `Q50_REDUCTION.json`, `Q50_NUMERIC_IDENTITIES.json` (N6–N8).

---

## 1. Araştırma sorusu

Higgs sektöründen ve türevlerden doğan boyut-5, ψ-tek, gauge-invariant operatörler hangileridir;
hangileri toplam türev veya hareket denklemi ile bağımlı hale gelir?

## 2. Kullanılan kaynaklar

- `main.tex:2250` — `V_H(H) = −μ_H²H†H + λ_H(H†H)²`
- `main.tex:2236–2238` — `D_μH = (∂_μ − igW_μ^Iτ^I/2 − i(g'/2)B_μ)H`
- `main.tex:2267` — `−(D_μH)†D^μH − V_H(H)` (kanonik kinetik terim)
- `main.tex:2210` — ψ'nin gerçek singlet skaler olması

## 3. Matematiksel yöntem

Dört ham yapı incelenir:

```
C1 = psi (D_mu H)^dag D^mu H
C2 = d_mu psi d^mu (H^dag H)
C3 = d_mu psi J^mu,   J^mu = i( H^dag D^mu H - (D^mu H)^dag H )
C4 = psi Box(H^dag H)
```

Kullanılan özdeşlikler:

1. `□(H†H) = ∂_μ∂^μ(H†H)` → `C4 ≡ −C2 (mod TD)`
2. `(D^μH)†H = ½∂^μ(H†H) + (i/2)J^μ` → **N6** ile sayısal doğrulandı (sapma `0.0`)
3. Leibniz: `∂_μ[ψ(D^μH)†H] = ∂_μψ(D^μH)†H + ψ(D²H)†H + ψ(D^μH)†D_μH` → **N8**
4. Higgs EOM: `D²H = μ_H²H − 2λ_H(H†H)H` → `ψH†D²H → μ_H²·(ψH†H) − 2λ_H·A1`
5. Akım ıraksaması: `∂_μJ^μ = i[H†D²H − (D²H)†H]` → EOM üzerinde **0** (**N7**, `1.4e-17`)

## 4. Operatör bazının sonucu

| Adım | İçerik | Sayı |
|---|---|---|
| Ham C sınıfı | C1, C2, C3, C4 | 4 |
| IBP sonrası | C4 elendi (TD) | 3 |
| EOM sonrası | C1, C2 → A1 + `ψH†H`; C3 → TD | **0** |

**Sonuç:** türev sınıfından bağımsız boyut-5 operatör **kalmaz**. Higgs potansiyel sınıfından kalan tek
operatör `D5-A1 = ψ(H†H)²`'dir (CP-even).

Bu, "türev operatörleri yoktur" demek **değildir**: onlar **bağımsız değildir**, çünkü

```
C1 + ½C2 − (i/2)C3 = TD + ψ(∂V_H/∂H†)†H = TD + μ_H²(ψH†H) − 2λ_H·A1
```

## 5. Sayısal/cebirsel doğrulama

| ID | Kontrol | Sapma |
|---|---|---|
| N6 | `(DH)†H = ½∂(H†H) + (i/2)J` | `0.0` |
| N6 | `Im(J) = 0` (J gerçek) | `0.0` |
| N7 | `∂·J = i[H†D²H−h.c.]`, EOM üzerinde 0 | `1.4e-17` |
| N8 | `ψ(DH)² = TD − ∂ψ(DH)†H − ψ(D²H)†H` | `0.0` |
| N1 | `Y(H†H) = 0` | `0.0` |
| N2 | `∂_μψ∂^μ(H†H)` indeks dengesi | ✓ |

Rastgele kompleks çiftliler, keyfi ayar alanları ve keyfi `(g,g',B,W)` değerleri kullanıldı; özdeşlikler
**her** örnekte tam olarak (float duyarlılığında) sağlandı.

## 6. Fiziksel yorum

- `ψ(DH)²` ve `ψ□(H†H)` **fiziksel olarak etkisiz değildir**: `ψH†H` (boyut 3) sektörüne katsayı
  taşırlar. "EOM ile başka sektöre taşınabilir" olması "etkisi sıfırdır" anlamına **gelmez**.
- `∂_μψ J^μ` yalnızca Hareket denklemi üzerinde toplam türeve iner; off-shell'de gerçek bir etki taşır
  (özellikle Goldstone/uzunlamasına modlar üzerinden).
- Bu nedenle baz tanımı **alt-boyut operatörün bazda tutulup tutulmadığına** bağlıdır; Q50 bunu açıkça
  koşul olarak yazar.

## 7. Sınırlamalar

1. `μ_H`, `λ_H` değerleri metinde **yok** (yalnızca `μ_H²>0`, `λ_H>0` işaretleri); indirgeme sembolik.
2. `ψH†H` sektörünün kendi Wilson katsayısı hesaplanmadı.
3. Yüzey terimlerinin atılması, alanların sonsuzda sıfıra gitmesi varsayımına dayanır.
4. Eğrilik sektöründeki `ψ□R` benzeri yapılar bu analizin dışındadır.

## 8. Karar

Higgs-türev sınıfı **tamamen bağımlıdır** (0 bağımsız operatör); Higgs-potansiyel sınıfından **1**
bağımsız operatör kalır. Toplam kapsam içi baz 11'dir (9 tek-ψ + 2 çoklu-ψ).

## 9. Sonraki araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES` — alt-boyut `ψH†H` karışımının bir-ilmek defterine nasıl
girdiği.

---

## Tamamlananlar

- Dört ham türev yapısı, beş özdeşlik ve üç indirgeme adımı yazıldı.
- `(D^μH)†H` ayrışımı, `∂·J` kimliği ve IBP zinciri **numerik olarak** doğrulandı.
- EOM sonrası bağımsız türev operatörü kalmadığı kanıtlandı (0).
- Alt-boyut karışımının baz koşulu olduğu açıkça kaydedildi.

## Kalanlar

- `μ_H`, `λ_H` değerleri ve `ψH†H` katsayısı: yok.
- Türev sektörünün bir-ilmek karışımı: hesaplanmadı.

## Bilimsel karar

Türev/Higgs sınıfı bağımlı; `ψ(H†H)²` tek bağımsız temsilci.

## Mühendislik/nümerik olgunluk (%)

%95.0 (paket geneli).

## Fiziksel tamamlanma (%)

%0.0.

## Q51 için önerilen araştırma sorusu

`Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES`.
