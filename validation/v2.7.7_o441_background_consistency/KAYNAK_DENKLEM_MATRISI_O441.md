# Kaynak Denklem Matrisi — O4.4.1 §2

Her cevap **dosya / fonksiyon / satır aralığı / hash** ile verilir. Satır aralıkları ve gövde parmak izleri
`ast` ile programatik olarak çıkarılır (`O441_SOURCE_MATRIX.json → source_files.ptum_task1_simulation.py.spans`);
modül kaynak dosyayı **import etmez**.

| Girdi | sha256 |
|---|---|
| `ptum_task1_simulation.py` | `c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9` |
| `validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json` | `e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d` |

Her iki hash de her koşuda yeniden hesaplanır; uyuşmazlıkta modül `exit 1` verir.

---

## Sembol envanteri (satır aralıkları)

| Sembol | Satırlar | Rol |
|---|---|---|
| `PTUMParameters` | 76–143 | model parametreleri (`V0`, `lambda_phi`, `Phi_c`, `m_psi`, `lambda_psi`, `E_th`, `alpha`) |
| `waterfall_transfer_rate` | 158–175 | `Q` benzeri aktarım hızı |
| `veff_phi` | 178–186 | `V = V0(1−e^{−λ_φ(Φ/M)²})` — **metin değil, kod konvansiyonu** |
| `dveff_dphi` | 189–195 | `2V0λ_φΦ/M²·e^{−x}` |
| `meff_sq_psi` | 196–198 | `m_ψ²(αΦ²/E_th² − 1)` |
| `rho_phi` | 201–203 | `½Φ̇² + V_eff(Φ)` (etkileşim **sayılmaz**) |
| `rho_psi` | 217–220 | `½ψ̇² + ½m_eff²ψ² + ¼λ_ψψ⁴` |
| `rho_total` | 211–214 | `ρ_φ + ρ_ψ + ρ_other` |
| `hubble_rate` | 307–320 | `H = √(ρ_total/3M_Pl²)` |
| `background_equations` | 323–344 | `[Φ, Φ̇, ψ, ψ̇]`; her iki alan dinamik |
| `dimensionless_state_scales` | 347–364 | `τ=μt`, `Φ/Φ_c`, `ψ/ψ₀` |
| `_dimensionless_rhs_with_scales` | 379–389 | boyutsuz sağ taraf |
| `run_simulation` | 405–679 | üretim çözücüsü (`rtol=1e-9`, `atol=1e-12`) |
| `create_initial_conditions` | 1067–1107 | tohum üretimi (kuantum tabanı dahil) |

---

## Q1 — ψ dinamik bir arka plan alanı mı?

**Evet.** Kanıt üç bağımsız yerden gelir ve üçü de aynı şeyi söyler:

1. **Kod:** `background_equations` (L323–344) durumu `y = [Φ, Φ̇, ψ, ψ̇]` olarak taşır ve
   `ψ̈ = −3Hψ̇ − m_eff²ψ − λ_ψψ³`, `Φ̈ = −3HΦ̇ − dV_eff/dΦ − (αm_ψ²/E_th²)Φψ²` yazar.
   ψ'nin kendi hareket denklemi **ve** Φ üzerine geri tepki terimi vardır.
2. **Ön-kayıt:** `model.fields = "real Z2 waterfall field psi, real fuel field Phi, homogeneous, FRW metric"`,
   `model.equations = "Phi'' + 3H Phi' + dV/dPhi = 0 and psi'' + 3H psi' + dV/dpsi = 0"`.
3. **Simülasyon:** `run_simulation` (L405–679) bu dört bileşenli durumu entegre eder.

Etiket: `MATHEMATICALLY_PROVEN`.

## Q2 — `ρ_tot` ψ sektörünü içeriyor mu?

**Evet.** `rho_total` (L211–214) `= rho_phi + rho_psi + rho_other`; `hubble_rate` (L307–320)
`H = √(ρ_total/3M_Pl²)`. `rho_phi` docstring'i etkileşim potansiyelinin `rho_phi`'ye **sayılmadığını**,
yalnızca `rho_psi`'de göründüğünü belirtir — bu, §7'deki sektör atfının kaynağıdır.
Ön-kayıt: `model.friedmann = "H^2 = (rho_Phi + rho_psi + rho_rad)/(3 M_Pl^2) with rho_psi including the
negative broken-phase minimum explicitly"`. Etiket: `MATHEMATICALLY_PROVEN`.

## Q3 — Kanonik modelde `Ḣ` nedir?

Kanonik iki alan için `ρ + p = Φ̇² + ψ̇²` **tam olarak** (potansiyel terimleri iptal olur, kinetik terimler
toplanır). Friedmann'dan `Ḣ = −(ρ+p)/(2M_Pl²)`:

| Dal | `Ḣ` | `−(3/2)Ḣ` |
|---|---|---|
| **A** — ψ dinamik, tam `ρ` | `−(Φ̇² + ψ̇²)/(2M_Pl²)` | `+(3/4)(Φ̇² + ψ̇²)/M_Pl²` |
| **B** — `ψ = 0` dilimi, geri tepki yok | `−Φ̇²/(2M_Pl²)` | `+(3/4)Φ̇²/M_Pl²` |

`Ω²_A − Ω²_B = (3/4)ψ̇²/M_Pl² ≥ 0` (sembolik olarak doğrulandı, `O441_BRANCHES.json`).
Etiket: `MATHEMATICALLY_PROVEN`.

## Q4 — O4.4'ün **sayıalları** hangi dalı kullandı?

**B dalını.** Kanıt, O4.4'ün kendi JSON'undan (`O44_A_DAMPING.json → assumptions.background`):

> "Phi evolves on the single-field FRW trajectory (psi=0): no psi backreaction on H, and
> `Hdot = -Phi_dot^2/(2M_Pl^2)` exactly"

`O44_ROWS.json` içindeki tüm `Hdot` türevleri bu varsayımla kurulmuştur.
Etiket: `MATHEMATICALLY_PROVEN`.

## Q5 — O4.4'ün **iddia metni** hangi dalı kullandı?

**A dalını.** Aynı JSON'un `symbolic_damping_removal.sign_table` girdisi:

> `"-(3/2) Hdot = +(3/4)(Phi_dot^2 + psi_dot^2)/M_Pl^2": "always >= 0: the expansion rate slowing down adds
> to the frequency"`

ve `O44_CLAIMS.json → O44-2`, `O44_METHODS.json → why_not_periodic` (7 yerde) `Hdot = -Phi_dot^2/(2M^2)`
kullanır. Yani **aynı paket içinde** iki dal yan yana durmaktadır; etiket eksiktir.
Etiket: `ANALYTICALLY_DERIVED`.

---

## Konvansiyon uyuşmazlığı (devralınmış, retro-düzeltilmemiştir)

| | `V_eff` | Kaynak |
|---|---|---|
| **Kod** (bu paketin kullandığı) | `V0(1 − e^{−λ_φ(Φ/M_Pl)²})` | `veff_phi` L178–186; `dveff_dphi` L189–195 |
| **P01 metni** | `V0(1 − e^{−λ_φΦ²/(2M_Pl²)})` | `model.potential` |

`V_c = V(Φ_c)` bu iki konvansiyonda **√2** kadar farklıdır; `H_pot`, `q_floor = H/2π` ve dolayısıyla
`requirement = ln(ψ₀/floor)` da değişir. Bu fark **O4.3/E2 olarak `UNRESOLVED`** durumdadır. O4.4.1:
(i) farkı retro-düzeltmez, (ii) yalnızca kod konvansiyonunu kullanır, (iii) hangisini kullandığını
`O441_FROZEN_INPUTS.json`'a yazar. O4.4 de kod konvansiyonunu kullandığı için satır karşılaştırması
elmayla elmadır.

## Biçimsel sonuç

| Soru | Dal | Kanonik mi? | O4.4 sayıalları | O4.4 metni |
|---|---|---|---|---|
| Q1 | A | ✔ | B kullanıldı | A kullanıldı |
| Q2 | A | ✔ | B kullanıldı | A kullanıldı |
| Q3 | A / B | her ikisi de kendi diliminde | B | A |
| Q4 | B | dilim olarak ✔ | ✔ | ✘ |
| Q5 | A | ✔ | ✘ | ✔ |

**Tek cümle:** kanonik model A'dır; O4.4 sayısal olarak A'nın `ψ=0` diliminde (B) çalışmış, iddia metninde
ise A'yı yazmıştır. Bu bir *sayısal* değil *kapsam* hatasıdır ve düzeltmesi §3'te ölçülmüştür.
