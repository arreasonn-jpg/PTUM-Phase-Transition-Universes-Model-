# Q76 — Kanıt Defteri (Evidence Ledger)

On dört çekirdek iddia · her biri bir Q76 kanıt dosyasına, bir motora ve bir
teste bağlı · hiçbir iddia eski bir paketin kanıt dosyasına **tek başına**
dayanmaz.

Makine okunur: `evidence/Q76_E1_CLAIM_INVENTORY.json`,
`evidence/Q76_E4_CHAIN_GRAPH.json`.

## 1. Çekirdek iddialar

| ID | iddia | ilk → son | Q76 kanıt dosyası | motor | test | bağımsızlık | karar |
|---|---|---|---|---|---|---|---|
| C-01 | `H²=V/[3M_Pl²(1−X²)]` | Q67 → Q76 | `Q76_B1_BACKGROUND_TESTS.json` | `core::flow_F1/F2` | `B1_friedmann_constraint`, `B1_F2_constraint_holds` | I3 (kısıt dayatılmadan ikinci formülasyon) | VALIDATED |
| C-02 | `ε_H = 3X²` | Q67 → Q76 | `Q76_B1_BACKGROUND_TESTS.json` | `core` | `B1_eps_identity` | I3 | ANALYTICALLY_DERIVED |
| C-03 | `ψ=χ/a`, `dψ/dN=(u′−u)/a` | Q70 → Q76 | `Q76_B2_TRANSFORMATION_AUDIT.json` | `workstreams::sym_transformation` | `B2_chain_exact`, `B2_numeric_equivalence`, kod denetimi | I4 | ANALYTICALLY_DERIVED |
| C-04 | `(ξ−1/6)Rψ²` karşıt-terimi | Q55 → Q76 | `Q76_A2_DIVERGENCES.json` | `renormalization::a2_divergences` | `A2_a1_gives_xi_minus_1_6`, `A2_conformal_point_verified`, `A2_Rpsi2_from_lambda…` | I4 | PARTIAL |
| C-05 | 6 sonlu parça (genel) / 3 (homojen) | Q75 → Q76 | `Q76_A1_OPERATORS.json` | `renormalization::a1_operators` | `A1_five_counts_distinct`, `A1_R_Ric2_independent` | I4 | ANALYTICALLY_DERIVED |
| C-06 | `c_ψ` ailesi, ölçek `1.266515×10²⁴ GeV²` | Q75 → Q76 | `Q76_A4_CPSI_SCALE.json` | `renormalization::a4_cpsi` | `A4_scale_resolved` | I4 | NUMERICALLY_REPRODUCED |
| C-07 | FRC-1'in fiziksel çıpası yok | Q75 → Q76 | `Q76_A3_FRC1_CONDITIONS.json` | `renormalization::a3_frc1` | `A3_no_physical_anchor` | I4 | OPEN |
| C-08 | `64.84` / `8.04` tanıları | Q73 → Q76 | `Q76_B3_BACKREACTION.json` | `core` + `workstreams::b3` | `B3_reproduces_*` | I3 | NUMERICALLY_REPRODUCED |
| C-09 | UV asimptotu `k_c²m_ψ²/(4π²a⁵)` | Q74 → Q76 | `Q76_C1_UV_ASYMPTOTE.json` | `workstreams::c1_uv_asymptote` | `C1_uv_asymptote_matches_analytic` | I3 | VALIDATED |
| C-10 | taşyonik sınır `k_c(P>0)` | Q74 → Q76 | `Q76_C3_IR_TACHYONIC.json` | `workstreams::c3_ir` | `C3_tachyonic_band_reproduced` | I3 | NUMERICALLY_REPRODUCED |
| C-11 | süreklilik (koşan kütleli) | Q57/Q74 → Q76 | `Q76_D4_CONSERVATION.json` | `workstreams::d_energy_transfer` | `D4_conservation_numeric`, `D4b_conservation_symbolic` | I4 | VALIDATED |
| C-12 | `sign(Q_Φ)=sign(ΦΦ̇)` | Q74 → Q76 | `Q76_D3_SIGN_CROSSINGS.json` | `workstreams` | `D2_exchange_antisymmetric`, `D3_zero_crossings` | I4 | ANALYTICALLY_DERIVED |
| C-13 | `⟨ψ²⟩_ren`, `⟨T_μν⟩_ren` hesaplanamaz | Q73 → Q76 | `Q76_A3_FRC1_CONDITIONS.json` | `renormalization` | `A3_no_physical_anchor`, `A5_none_physically_fixed` | I4 | OPEN |
| C-14 | seviye-2 / seviye-3 geri tepkime | Q73 → Q76 | `Q76_B3_BACKREACTION.json` | `workstreams::b3` | (test yapılamaz) | — | REJECTED |

## 2. Kanıt zinciri grafiği

`Q76_E4_CHAIN_GRAPH.json`: **56 düğüm, 56 kenar**. Her iddia için dört düğüm:

```
iddia → kod → veri → test → iddia
```

**Etki kuralı:** bir veri düğümü kaybolursa, ona giden yolu olan her iddia
`UNVERIFIABLE` hâle gelir.

**Azaltma:** Q76 her kanıt dosyasını kendi paketinde üretir ve `Q71..Q75`'e
yazmaz. Bu yüzden Q73/Q74 kanıt kaybı artık hiçbir Q76 kararını kırmaz.

## 3. Bağımsızlık seviyeleri

| seviye | tanım |
|---|---|
| I0 | aynı kodun tekrarı |
| I1 | ayrı çalıştırma, aynı motor |
| I2 | ayrı implementasyon, ortak formül veya veri |
| I3 | ayrı implementasyon **ve** farklı nümerik yöntem |
| I4 | bağımsız analitik türetim **ve** sayısal doğrulama |

**Çapraz paket importu: hiç yok.** Q76 motorlarının hiçbiri başka bir paketin
kodunu import etmez (`evidence/Q76_E2_INDEPENDENCE.json`: `cross_package_imports`
boş).

**Paylaşılan sabitler kod bağımlılığı değildir.** `M_Pl`, `m_ψ`, `λ_ψ`, `E_th`,
`x_c`, `λ_Φ` PTUM'un model girdileridir; paylaşılmaları bir kod bağımlılığı
değildir ve her dosyada formüller yeniden türetilmiştir.

## 4. Tarihsel mi, kurtarma mı?

| | Q73 | Q74 |
|---|---|---|
| tarihsel motor | **29/29** | **31/31** |
| tarihsel testler | 50 passed | 24 passed |
| kurtarma motoru | 29/29 (Q75'te yeniden koşuldu) | **30/31** (`Q74_T0e` artık bilinçli `false`) |
| kurtarma testleri | 50 passed | **23 passed, 1 failed** (`test_engine_checks_all_pass`) |

**Tek fark provenans kontrolüdür**, bilimsel değil. Q73'ün 12 kanıt dosyası artık
yok edilen orijinallerle byte-özdeş değildir; `T0e`'nin `true` raporlaması bir
provenans hatası olurdu.

| durum | dosya sayısı (Q73) | (Q74) |
|---|---|---|
| `ORIGINAL_BYTE_IDENTICAL` | 15 | 12 |
| `MISSING` | 16 | 15 |
| `REGENERATED` | 0 | 0 |

**Hiçbiri üzerine yazılmadı.** Manifestler orijinal iddialarını korur ve eksik
dosyalar `MISSING` olarak raporlanır.

## 5. Tekrarlanabilirlik

* **Rastgelelik yok**: Q76 motorlarının hiçbiri RNG kullanmaz, dolayısıyla
  sabitlenecek bir seed yoktur.
* **Determinizm**: `ptum_q76_renormalization.py` iki kez koşulduğunda bayt-eşit
  kanıt üretir (test: `test_renormalization_engine_is_deterministic`).
* Her kanıt dosyasının SHA256'sı `evidence/Q76_E5_REPRODUCIBILITY.json` içinde.
