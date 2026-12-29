# Q53 — Açık Bir-İlmek Genlik: F_d → A1 Çapraz Sektör Operatör Karışımı

**Paket:** `validation/v2.7.20_q53_explicit_one_loop_amplitude/`
**Konu:** `F_d = (ψ/Λ) Q̄_L C_d H d_R` eklemesinden `A1 = ψ (H†H)²` dış alan yapısına giden 1PI
Green fonksiyonu ve UV `1/ε` kutbu.
**Durum:** İki hat ayrı ayrı yürütüldü — kanonik PTUM hattı **hesaplanamaz**, koşullu benchmark
hattında bir-ilmek hesabı **yapıldı** ve kutup **sıfırdan farklı** çıktı.

---

## 0. Tek paragraf özet

F_d eklemesinin iki fermiyon bacağı, **üç Yukawa vertex'li kapalı bir fermiyon halkası** ile
kapatılabilir; her Yukawa vertex'i bir dış Higgs verdiği için dış alan içeriği tam olarak
`ψ + 2H + 2H†`, yani **A1'in dış alan yapısı** olur ve döngü sayısı **1**'dir. Bu, bacak/döngü
muhasebesiyle yapılan sayımda bir ilmekte **tek** topolojidir. A1 ile uyumlu **6** diyagram vardır;
bunlardan **2**'si log diverjandır ve bu ikisi **tam olarak** kiralite projektörlerinin sırayla
(alternating) geldiği düzenlerdir. Dirac izi bu düzenlerde `k⁴` payı verir (katsayı **2**), halka
integrali ise `1/(16π²ε)` kutbu üretir; renk `N_c = 3` ve SU(2) ε-kontraksiyonu `2` ile birlikte
yerel faktör **12 = 2 × 3 × 2** olur. Kutup kütleden **bağımsızdır** ve bu genlikte `γ₅` hiç
geçmediği için **γ₅ şemasından bağımsızdır**. Karşıterim yapısı `ψ(H†H)²`, yani **A1'in kendisidir**;
dolayısıyla `Z_{A1,F_d} = −(12/(16π²ε)) Re tr[C_d Y_d† Y_d Y_d†]` ve
`γ^{(0)}_{A1,F_d} = −(24/(16π²)) Re tr[C_d Y_d† Y_d Y_d†]` (yalnızca ve yalnızca **koşullu
benchmark** hattında). Kanonik PTUM hattı ise **`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`**'tir:
16 kanonik girdinin yalnızca 1'i tam belirtilmiştir.

## 1. Araştırma sorusu

1. `F_d` ve `A1` tanımları kaynaklardan doğrulandı mı? → **evet** (§2).
2. F_d eklemesinden A1'ın dış alan yapısına sahip 1PI Green fonksiyonu **üretilebilir mi**? →
   **evet**, tek bir 1-ilmek topolojisiyle (§3).
3. Uygun bir EFT/renormalizasyon reçetesi altında UV `1/ε` kutbu **sıfırdan farklı mı**? →
   benchmark'ta **evet** (§4); kanonik modelde **hesaplanamaz** (§5).

## 2. Operatör doğrulaması (kaynak bağlı)

| Alan | `F_d` | `A1` |
|---|---|---|
| İfade | `−(ψ/Λ)[Q̄_L C_d H d_R] + h.c.` | `(c_{A1}/Λ) ψ (H†H)²` |
| Kaynak | `main.tex:2149-2155` (O_SM ve L_ψSM^(5)) | **kanonik metinde YOK**; Q50.1 `physically_independent` listesi |
| Kanonik Lagrangian'da | **var** (U_Y) | **yok** (aday baz operatörü) |
| Alan içeriği | ψ, Q̄_L, H, d_R (2 fermiyon) | ψ, 2H, 2H† (0 fermiyon) |
| Yapı boyutu | 5 | 5 |
| Lagrangian terimi boyutu | 4 | 4 |
| SU(3) | `3̄ × 3 → 1` | renksiz |
| SU(2) | `ε_{αβ} Q̄_L^α H^β` | `(H†H)²` → 1 |
| U(1) | `−1/6 + 1/2 − 1/3 = 0` | 0 |
| Lorentz | skaler, türevsiz | skaler, türevsiz |
| Kiralite | `Q̄_L` (P_R) … d_R (P_R) → vertex matrisi **P_R**; h.c. → **P_L** | fermiyon yok |
| CP | `C_d` karmaşık; `c^S/c^P` **yalnızca vev sonrası** belirir | `(H†H)²` CP-çift; CP'si **CP(ψ)**'ye bağlı — tanımsız |
| Flavour | `C_d`: boyutu **yazılmamış**, texture **yok**, değer **yok** | flavour-singlet |

**Kritik nokta:** `Q̄_L γ₅ d_R = 0` olduğu için dim-5 seviyesinde **pseudoskalar bileşen yoktur**;
kaynakta görülen `c^P` yalnızca vev sonrası L ve R elli terimler birleşince ortaya çıkar
(`main.tex:2160-2173`). Bu, §4'teki iz hesabının neden `γ₅` içermediğini açıklar.

## 3. Tek 1-ilmek topolojisi (bacak/döngü sayımı)

Aranan: dış `ψ + 2H + 2H†`, iç fermiyon 0, döngü 1. Aday taraması (Yukawa, kuartik, `ψ²H†H`, `ψ⁴`,
gauge vertex'leri) sonucu **tek bağlı 1PI çözüm**: `n_Y = 3` (ekleme + 3 Yukawa), `V = 4`,
`I = 4`, `L = 4 − 4 + 1 = 1`. Diğer adaylar tadpole/kopukluk veya `L = 2` nedeniyle elenir
(`Q53_TOPOLOGY_ENUMERATION.json`).

A1 uyumlu **6** kiralite düzeni vardır (2 direct + 2 h.c.):

| Diyagram | Projektörler | Flavour izi | `k⁴` katsayısı | UV |
|---|---|---|---|---|
| R4-03 | L L R R | `tr[C_d† Y† Y Y]` | 0 | **sonlu** (`2 m²k²`) |
| R4-05 | **L R L R** | `tr[C_d† Y Y† Y]` | **2** | **log → 1/ε** |
| R4-06 | L R R L | `tr[C_d† Y Y Y†]` | 0 | sonlu |
| R4-09 | R L L R | `tr[C_d Y† Y† Y]` | 0 | sonlu |
| R4-10 | **R L R L** | `tr[C_d Y† Y Y†]` | **2** | **log → 1/ε** |
| R4-12 | R R L L | `tr[C_d Y Y† Y†]` | 0 | sonlu |

Mekanizma: `P_R k̸ P_R = 0` (kesirli aritmetikle doğrulandı). Komşu aynı projektörlü propagator
yalnızca **kütle** terimi verir; integral derecesi `−4`'e düşer, UV sonlu olur. Sıralı düzenlerde
kaçış yoktur: iz `2k⁴` verir, derece `0` (log).

## 4. Genlik ve UV kutbu (koşullu benchmark)

```
Γ^(1)_{ψH⁴}|_{1/ε} = (1/Λ)(1/16π²ε)·12·Re tr[C_d Y_d† Y_d Y_d†] · ψ(H†H)²
```

* `12 = 2 (Dirac izi) × 3 (renk) × 2 (SU(2))`
* kutup **kütleden bağımsız** (log diverjans; `I₄ = (k²)²/(k²+m²)⁴` → kutup tam olarak `1/(16π²ε)`)
* **UV/IR ayrımı:** kütlesiz limitte halka **ölçeksiz** olur ve dim-reg'de **sıfır** verir; bu
  "UV kutbu yok" demek **değildir** — aynı integralin UV ve IR kutupları birbirini götürür. Bu
  nedenle `m_d ≠ 0` (IR regülatör) kullanıldı ve geriye yalnızca UV kutbu kaldı.
* **Pozitif kontrol:** boyut-3 kanal (`ψ H†H`) 4 kiralite düzeninin **tamamında** kutup üretir
  (`ψ H†H` katsayısı `∝ m_Q m_d/Λ`); makine gerçekten kutup üretiyor.

## 5. Karşıterim, Z ve anormal boyut (yalnızca benchmark)

* Karşıterim: `δL = −(1/Λ)(1/16π²ε)·12·Re tr[...] ψ(H†H)²` — **A1 ile aynı dış alan yapısı**.
* `Z_{A1,F_d} = −(12/(16π²ε))·Re tr[C_d Y_d† Y_d Y_d†]`
* `γ^{(0)}_{A1,F_d} = −2 × (−12/… )` ilişkisiyle `−24/(16π²)·Re tr[...]`
* Alan renormalizasyonları (`Z_ψ`, `Z_H`) **katılmamıştır**; diyagonal `Z` girdileri
  **hesaplanmamıştır**; β fonksiyonuna geçiş **yapılmamıştır** (PTUM'da `C_f` ve `Λ` serbesttir).

## 6. Kanonik hattın kararı

**`NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`.** 16 kanonik girdi: **1 tam** (F_d tanımı),
**3 kısmen**, **12 hiç belirtilmemiş**. Eksikler: `C_d` boyutu/texture/değeri, `Y_d` değerleri,
`Λ`, `μ`, alan `Z`'leri, **operator renormalizasyon reçetesi** (MS̄ yalnızca skaler ısı çekirdeği
için, `main.tex:5543`), `CP(ψ)`, **farklı-bacak karışımı için ADM konvansiyonu**.

> Yapısal bir ifade kanoniktir ve sayı gerektirmez: `C_d ≠ 0`, `Y_d ≠ 0` olduğu sürece sıralı
> düzenlerdeki kutup **sıfırdan farklıdır**. Bu bir **kuvvetli kanıttır**, ama bir PTUM katsayısı
> **değildir** ve kanonik kararı **değiştirmez**.

## 7. Q51/Q52 ile bağlantı

Q51'in "9/9 yasak" iddiası **kanonik olarak doğrulanmamıştı** (Q52: `NOT_ESTABLISHED`,
`INSUFFICIENT_CANONICAL_INPUTS`). Q53, Q52'nin "tanım düzeyinde karışım beklenmez" argümanının
**dış bacak içeriği farklı olduğu için** geçerli olduğunu, ama bunun **farklı-bacak kanallarını**
yasaklamadığını gösterir: A1'in dış alan yapısına giden gerçek bir 1-ilmek kutbu vardır (benchmark).
Hiçbir koşulda bu sonuç "kanonik PTUM kararı" olarak raporlanmaz.

## 8. Sayısal denetimler

29 kontrol (hepsi geçti), 34 iddia, 23 çapa (eksik token yok), 9 ifadelik yokluk taraması
(hepsi 0 isabet), Dirac cebiri 13 özdeşlik, farklı kütleli 4 yapı testi, 16 düzenin Lorentz/ölçek
testleri. Ayrıntı: `Q53_NUMERIC_IDENTITIES.json`.

---

## Tamamlananlar

1. `F_d` ve `A1` tanımlarının, boyutlarının, gauge indislerinin, Lorentz/kiralite yapısının ve
   CP/flavour durumunun kaynak bağlı doğrulanması (23 çapa).
2. Bacak/döngü muhasebesiyle **tek 1-ilmek topolojisinin** kanıtlanması.
3. 16 kiralite düzeninin kesirli aritmetikle **tam iz hesabı**; A1 uyumlu 6 diyagramın
   sınıflandırılması (2 log-diverjan, 4 UV sonlu).
4. Halka integralinin kutup yapısının (3 özdeşlik) ve **UV/IR ayrımının** açık gösterimi.
5. Genlik montajı: yerel faktör `12`, flavour yapısı `tr[C_dY†YY†] + h.c.`.
6. Karşıterim ↔ A1 özdeşliği, `Z_{A1,F_d}` ve `γ^{(0)}` ifadeleri (yalnızca benchmark).
7. Boyut-3 kanalda **pozitif kontrol**.
8. Kanonik/benchmark ayrımı, 10 varsayım defteri, 16 kanonik girdi denetimi.
9. EOM / vev / matching / alan-karışımı ayrımı (5 nesne).
10. 29 kontrol, 34 iddia, manifest (0 uyuşmazlık), Q47-Q52 hash değişmezliği.

## Kalanlar

1. **Kanonik** Z/γ/β: `C_d`, `Y_d`, `Λ`, `μ`, alan `Z`'leri ve MS̄ operator reçetesi olmadan
   **hesaplanamaz**.
2. `CP(ψ)` ve ψ-paritesinin tam/kırık durumu → A1'in CP yorumu yapılamaz.
3. Diyagonal `Z` girdileri ve alan renormalizasyonu katkıları.
4. İki-ilmek ve üzeri kanallar (`λ_H` içerenler dahil).
5. Eşik eşleşmesi ve düşük enerji eşleştirmesi.
6. Diğer 26 çift (matrisin geri kalanı) için aynı hesap.

## Bilimsel karar

**Kanonik PTUM:** `NOT_COMPUTABLE_FROM_CANONICAL_INPUTS`.
**Koşullu benchmark:** `CONDITIONAL_BENCHMARK_COMPUTED_NONZERO`.
Kutup vardır, kütleden ve `γ₅` şemasından bağımsızdır, karşıterimi A1'dir; **ancak bu bir PTUM
katsayısı değildir** ve kanonik karar yerine kullanılamaz.

## Mühendislik/nümerik olgunluk (%)

**%96.0** — yalnızca test/provenans/kapsam/hesap-motoru kalitesi. Ağırlığın `%3`'ü kanonik
Z/γ/β hesabına, `%1`'i iki-ilmek kanallarına ayrıldı ve **0 puan** aldı.

## Fiziksel tamamlanma (%)

**%0.0** — kanonik PTUM için hiçbir Z, γ, β veya Wilson katsayısı hesaplanmadı. Benchmark'taki
kutup katsayısı (`12`) PTUM'un katsayısı **değildir**.

## Q54 için önerilen araştırma sorusu

**Q54-EXPLICIT-TWO-LOOP-AND-FIELD-RENORMALIZATION:** `Z_ψ` ve `Z_H` alan renormalizasyonları
hesaplanıp, aynı `F_d → A1` kanalı iki-ilmek düzeyinde (özellikle `λ_H` içeren) tekrar
değerlendirildiğinde `γ_{A1,F_d}` yapısı değişir mi; ve `C_d`/`Y_d` için kanonik bir şema
tanımlandığında bu giriş sayısal bir PTUM katsayısına dönüşebilir mi?
