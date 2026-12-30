# Enerji Bölüştürme Konvansiyonları (Q57.1)

Kanonik Lagrangian (main.tex:355-360, 2481):

```
V_act = ½ m_eff²(Φ) ψ² + (λ_ψ/4) ψ⁴ ,    m_eff²(Φ) = m_ψ²(αΦ²/E_th² − 1)
U_Φψ  = c Φ² ψ² ,                        c ≡ α m_ψ²/(2 E_th²) = 8.669965e−12  (boyutsuz)
m_eff²(Φ) = 2cΦ² − m_ψ²
```

Aynı Lagrangian iki farklı şekilde **sektörlere bölünebilir**. Bölünme fiziği değiştirmez,
ama "ψ sektörünün enerjisi" ve "kaynak terimi" tanımlarını değiştirir.

## A. Ayrılabilir konvansiyon (`SEPARABLE`)

```
ρ_Φ   = Φ̇²/2 + V_eff(Φ)                          p_Φ = Φ̇²/2 − V_eff
V_ψ   = −m_ψ²ψ²/2 + λ_ψψ⁴/4   (Φ'den BAĞIMSIZ)    ρ_ψ = ψ̇²/2 + V_ψ
ρ_tot = ρ_Φ + ρ_ψ + U_Φψ                          p_tot = p_Φ + p_ψ − U_Φψ
```

Süreklilik denklemleri (Φ ve ψ EOM'ları ikame edilerek, Ψ üzerinde bağımsız türetim):

```
ρ̇_Φ + 3H(ρ_Φ+p_Φ) = −∂U/∂Φ · Φ̇ = −2c Φ ψ² Φ̇
ρ̇_ψ + 3H(ρ_ψ+p_ψ) = −∂U/∂ψ · ψ̇ = −2c Φ² ψ ψ̇
toplam: Q_Φ + Q_ψ^A = −dU/dt   ⇒   d/dt(ρ_tot) + 3H(ρ_tot+p_tot) = 0
```

Bu konvansiyonda kaynaklar **antisimetrik değildir**; toplam korunum ancak `U` ve `−U`
(p basıncında) dahil edilince sağlanır.

## B. Etkin kütle konvansiyonu (`EFFECTIVE_MASS`, Q57'nin kullandığı)

```
ρ_ψ = ψ̇²/2 + m_eff²(Φ)ψ²/2 + λ_ψψ⁴/4          p_ψ = ψ̇²/2 − m_eff²(Φ)ψ²/2 − λ_ψψ⁴/4
ρ_tot = ρ_Φ + ρ_ψ        (ayrı U terimi YOK)     p_tot = p_Φ + p_ψ
```

```
ρ̇_ψ + 3H(ρ_ψ+p_ψ) = +2c Φ ψ² Φ̇ = Q_ψ^B = −Q_Φ^B ,   Q_Φ^B = −2c Φ ψ² Φ̇
```

Bu konvansiyonda kaynaklar **antisimetriktir** ve `U`'nun tamamı ψ sektörünün içine gömülmüştür.

## Kritik kimlik

```
ρ_ψ^B = ρ_ψ^A + U_Φψ            (her durumda)
Q_ψ^B − Q_ψ^A = dU/dt           (cebirsel özdeşlik; S5'te sayısal doğrulandı)
```

`Q_ψ^B`'nin içinde, etkileşim enerjisinin zaman türevi **gizli olarak** bulunur. Bu yüzden
`Q_ψ^B`'yi "aktarım" olarak adlandırmak, `U`'nun değişimini hesabın dışında bırakır.

## Toplamlar aynıdır (sayısal doğrulama)

| büyüklük | A | B | göreli fark |
|---|---|---|---|
| `ρ_tot` (3 test durumu) | — | — | `≤ 5e−16` |
| `p_tot` (3 test durumu) | — | — | `≤ 5e−16` |

## Referans koşuda sektör enerjileri (SEED_1, `ψ_init = ψ_0`, `τ=0`)

| nicelik | A | B |
|---|---|---|
| `ρ_Φ` | `2.8897e62` | `2.8897e62` |
| `ρ_ψ` | **`−9.8510e50`** | **`+9.9003e48`** |
| `U_Φψ` | `+9.9500e50` | — (dahil) |
| `ρ_tot` | `2.8897e62` | `2.8897e62` |

A'da ψ sektörünün enerjisi negatiftir, çünkü `ψ_0` **V_ψ^A'nın minimumu değildir**
(V_ψ^A'nın minimumu `ψ = m_ψ/√λ_ψ = 3.16e13`'tür); B'de ise eşikte `m_eff² ≈ 0` olduğu için
ψ enerjisi neredeyse sıfırdır. Aradaki fark tam olarak `U`'dur.

## Sonuç

1. İki konvansiyon **farklı fizik** değildir: aynı `ρ_tot`, aynı `p_tot`, aynı evrim.
2. Yalnızca **sektör kaynakları** farklıdır.
3. Bu nedenle "Φ→ψ enerji aktarımı" ifadesi **konvansiyon etiketi olmadan** kullanılamaz.
