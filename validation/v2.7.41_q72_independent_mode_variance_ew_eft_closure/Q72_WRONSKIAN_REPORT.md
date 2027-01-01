# Q72 Wronskian Raporu — Çift Hassasiyetten 50 Hane Hassasiyete

Post-endpoint kozmik-zaman Wronskianı:
`W(τ) = a_phys³(δψ δψ̇* − δψ* δψ̇)`, analitik beklenti W ≡ i (BD normalize).
Hükümler τ≤40 ve τ=80 için **ayrı** verilir.

## Yöntemler

1. **Çift hassasiyet** (DOP853, rtol=1e-11): 41 mod, checkpoint τ=0,10,20,40,80.
2. **Yüksek hassasiyet** (mpmath, 50 ondalık hane, sabit adımlı RK4):
   kc=0.001/0.6607 (h=0.005) ve kc=50.12 (h=0.0025), τ≤80. Arka plan
   (h(τ), m_eff²(τ), a(τ)) çift hassasiyetli kozmik çözümün spline
   katsayılarından mp'ye aktarıldı (arka plan hatası ~10⁻¹¹ göreli —
   W drift'ine katkısı ≪10⁻⁸ mertebesi, aşağıda step-halving ile doğrulandı).
3. **Adım yarıya indirme** kontrolü: kc=0.661'de h=0.01 vs 0.005 drift farkı
   1.6×10⁻¹¹.

## Sonuçlar

| τ | Çift hassasiyet (max, 41 mod) | 50 hane mpmath |
|---|---|---|
| Nb segmenti (endpoint'e) | 7.4×10⁻⁹ | — |
| 10 | ~10⁻⁹ | kc=0.001: 3.9×10⁻¹⁰ |
| 20 | ~10⁻⁸ | 2.7×10⁻¹⁰ |
| 40 | 1.25×10⁻⁶ | 4.1×10⁻¹⁰ |
| 80 | **4.4×10³** (iptal) | **4.3×10⁻¹⁰** (kc=0.001, 0.661); 3.3×10⁻⁸ (kc=50.12) |

Yorum: τ=80'deki çift hassasiyet drift'i entegrasyon hatası değildir;
büyümüş mod neredeyse gerçek tekil çözümdür ve Im(δψδψ̇*) analitik κ ile
ölçülen ~10¹⁸ büyütme faktörüne sahiptir — Q71'in κ·ε_mach zarfı açıklaması
bu bağımsız ölçümle de tutarlıdır. Ancak 50 haneli çözüm aynı büyüklüğü
10⁻¹⁰ mertebesine indirir: **Wronskian korunumu τ=80'de fiziksel olarak
geçerlidir; başarısız olan yalnız çift hassasiyetli temsilidir.**

## Hükümler

- τ≤40 Wronskian korunumu: **VERIFIED** (iki yöntem de).
- τ=80 Wronskian korunumu: **VERIFIED** (yüksek hassasiyet);
  çift hassasiyetli yöntem bu amaçla **NOT MET** (bilinen temsil sınırı,
  gizlenmedi).
- Genlik çözümünün Wronskian'dan bağımsız yakınsaması:
  q0 taraması 4.8×10⁻¹⁰, rtol taraması 3.4×10⁻⁹ (MODES raporu) —
  büyüme oranları Wronskian ölçümüne dayanmaz.
