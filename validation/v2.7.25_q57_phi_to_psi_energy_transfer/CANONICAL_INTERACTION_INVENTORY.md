# Kanonik Φ–ψ Etkileşim Envanteri (Q57)

**Kaynak:** `main.tex` (SHA-256 `Q57_PROVENANCE.json → tex_sha256`), 35 doğrulanmış çapa
(`Q57_SOURCE_ANCHORS.json`), makine-okunur envanter `Q57_INTERACTION_INVENTORY.json` (20 terim).

## 1. Temel sonuç

Φ–ψ arasında **tek** doğrudan etkileşim vardır ve bu, ψ'nin **Φ'ye bağlı kütlesidir**:

```
L_act = -1/2 (∂ψ)² - (m_ψ²/2) ψ² (αΦ²/E_th² - 1) - (λ_ψ/4) ψ⁴        [main.tex:355-360]
U_Φψ  = (α m_ψ² / (2 E_th²)) Φ² ψ²                                    [main.tex:2481]
L_int^{ψΦ} = -(1/2) α m_ψ² (Φ²/E_th²) ψ²                              [main.tex:2138]
```

* Bu bir **boyut-4 operatördür** (`[U_Φψ]=4`, `[α]=0`), `E_th²` ile bastırılmış görünüm kütle
  teriminden gelir (main.tex:2350 doğrulanmıştır).
* `m_eff²(Φ) = m_ψ²(αΦ²/E_th² - 1)` bu operatörün **aynı serbestliğin** yeniden ifadesidir;
  çift sayılmamalıdır (I05 + I06).
* Kanonik lagrangian **ψ'de tek kuvvet içeren hiçbir terim taşımaz**: ne trilinear `σΦψ²`,
  ne türev bağlaşması, ne kinetik karışım vardır. Dolayısıyla **Φ → ψψ bozunması yoktur.**

## 2. Sınıflandırma dağılımı

| sınıf | sayı | örnekler |
|---|---|---|
| `CANONICAL_EXPLICIT` | 9 | V_eff(Φ), V_act, U_Φψ, Q_Φ^ν, Q_ψ^ν, Q_Φ^0, Q_ψ^0, V_min, kaydırılmış kaynak |
| `CANONICAL_DERIVED` | 3 | Φ EOM çapraz terimi, Q_ψ,Y^0 / Q_ψ,H^0, doğrusal mod denklemi |
| `CONDITIONAL` | 3 | ψ–SM boyut-5, Higgs portali, kuantum mod üretimi |
| `MISSING` | 5 | ξR, türev bağlaşması, trilinear portal, E_th nokta değeri, Λ/g_ψH/C_f |

## 3. Envanterin tamamı (özet)

| ID | sektör | terim | kaynak | durum |
|---|---|---|---|---|
| I01 | Φ | -½(∂Φ)² | main.tex:287-289 | CANONICAL_EXPLICIT |
| I02 | ψ | -½(∂ψ)² | main.tex:356 | CANONICAL_EXPLICIT |
| I03 | Φ | V_eff = V_0(1-e^{-λ_ΦΦ²/M_Pl²}) | main.tex:290-300 | CANONICAL_EXPLICIT |
| I04 | ψ | V_act = ½m_eff²ψ²+¼λ_ψψ⁴ | main.tex:355-360 | CANONICAL_EXPLICIT |
| I05 | Φ-ψ | **U_Φψ = (αm_ψ²/2E_th²)Φ²ψ²** | main.tex:2481 | CANONICAL_EXPLICIT |
| I06 | ψ | m_eff²(Φ) | main.tex:362-364 | CANONICAL_EXPLICIT (I05 ile aynı) |
| I07 | Φ | +(αm_ψ²/E_th²)Φψ² (EOM) | main.tex:414 | CANONICAL_DERIVED |
| I08 | Φ-ψ | Q_Φ^ν = -Q_ψ^ν = +αm_ψ²(Φ/E_th²)ψ²∂^νΦ | main.tex:2565-2569 | CANONICAL_EXPLICIT |
| I09 | Φ-ψ | Q_ψ^0 = -Q_Φ^0 = +(αm_ψ²/E_th²)Φψ²Φ̇ | main.tex:2584-2586 | CANONICAL_EXPLICIT |
| I10 | ψ | Q_ψ,exc^0 = Q_ψ^0 - dV_min/dt | main.tex:2547-2549 | CANONICAL_EXPLICIT |
| I11 | ψ-SM | -(ψ/Λ)O_SM | main.tex:2140 | CONDITIONAL |
| I12 | ψ-Higgs | -½g_ψHψ²H†H | main.tex:2141 | CONDITIONAL |
| I13 | ψ-SM | Q_ψ,Y^0, Q_ψ,H^0 | main.tex:2648-2656 | CANONICAL_DERIVED |
| I14 | χ-Φ_res | -g_DMχ²Φ_res² | main.tex:383-386 | CANONICAL_EXPLICIT (Q57 kapsamı dışı) |
| I15 | — | ξ_φφ²R, ξ_H H†HR | main.tex:2205-2213 | MISSING (açıkça dışarıda) |
| I16 | — | türev bağlaşması / kinetik karışım | YOK | MISSING |
| I17 | — | trilinear σΦψ² | YOK | MISSING |
| I18 | ψ | δψ_k doğrusal mod | main.tex:723-742 | CONDITIONAL |
| I19 | parametre | E_th nokta değeri | main.tex:1476 | MISSING |
| I20 | parametre | Λ, g_ψH, C_f, m_χ, g_DM | YOK | MISSING |

## 4. Proxy uyarısı

Kanonik metin ψ'yi **"proxy activation mode"** olarak tanımlar (main.tex:261). Bu pakette ψ'nin
bağımsız fiziksel alan gibi ele alındığı hiçbir sonuç **kanonik iddia** olarak sunulmamıştır.
ψ–SM operatörleri (I11, I12) ψ'yi SM'e **boşaltan** kanallardır; Φ'yi besleyen kanal değildir.

## 5. "null" ve sıfır ayrımı

`Λ`, `g_ψH`, `C_f`, `E_th` nokta değeri ve `λ_ψ` nokta değeri kanonik kaynakta **sayısal olarak
yoktur**. Bu büyüklükler **sıfır kabul edilmedi**; `MISSING` olarak işaretlendi ve hiçbir hesapta
kullanılmadı (`Q57_PARAMETER_SETS.json → missing_canonical_inputs`, `null_zero_policy`).
