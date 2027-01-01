# Aktarım Mekanizmalarının Sınıflandırılması (Q57)

Altı mekanizma ayrı ayrı incelendi (`Q57_CHANNEL_CLASSIFICATION.json`).

| ID | mekanizma | kanonik? | analitik aktarım | yön | hesaplanabilir? | durum |
|---|---|---|---|---|---|---|
| M1 | Doğrudan Φ–ψ potansiyel etkileşimi (ψ kütlesinin Φ bağımlılığı) | **EVET** | EVET, korunumlu | `sign(Q_ψ^0)=sign(ΦΦ̇)`; yokuşta **ψ→Φ** | EVET | `CANONICAL_EXPLICIT + QUANTIFIED` |
| M2 | Zamanla değişen etkin ψ kütlesi (tachyonik geçiş) | EVET | genlik büyür, **enerji Φ'den gelmez** | ψ → ψ_0,loc(Φ) | EVET (genlik) | `QUANTIFIED`, seed kanonik değil |
| M3 | Eşik geçişi kaynaklı aktarım (ani quench) | EVET (kayıt tutma) | EVET ama işaret ters | `Q_ψ,exc^0 ∝ (ψ²-ψ_0,loc²)` | EVET | `BOOKKEEPING, fiziksel dissipasyon değil` |
| M4 | Parametrik / rezonans aktarımı (Φ→ψ) | **HAYIR** | HAYIR: ψ'de tek kuvvetli sürücü terim yok | belirlenemez | HAYIR | `MISSING` |
| M5 | SM operatörleri üzerinden aktarım | EVET (operatör), katsayılar eksik | EVET ama yön **ψ → SM** | ψ'yi boşaltır | HAYIR (Λ,g_ψH,C_f yok) | `CONDITIONAL` |
| M6 | Diğer çapraz etkileşimler (kinetik karışım, trilinear, ξR) | **HAYIR** | HAYIR | yok | HAYIR | `MISSING` |

## Ana sonuç

1. **Tek gerçek Φ–ψ kanalı M1'dir ve korunumludur.** Φ'nin ψ'ye enerji aktardığı dissipatif bir
   kanal kanonik modelde **yoktur**.
2. **M1 kanonik yokuş yönünde tersine çalışır** (ψ → Φ). Bu, "yetersiz" olmaktan öte
   "yanlış işaretli" bir durumdur ve metin bunu açıkça uyarır (main.tex:2688-2691).
3. **M2 genliği büyütür ama enerji gerektirmez**: tachyonik büyüme, ψ'nin kendi negatif
   potansiyel kuyusundan beslenir; genlik üst sınırı `ψ_0,loc(Φ)=|m_eff|/√λ_ψ` ile verilir ve
   Φ→0 için `7.09 ψ_0`'dır.
4. **Tek gerçek aktarım M5'tir ve yönü terstir**: ψ → SM (reheating), yani ψ'yi boşaltır.
5. Parametrik pompalama (M4) ve türev bağlaşması (M6) kanonik değildir; **benchmark olarak bile
   kullanılmadı**, yalnızca `MISSING_MECHANISMS_AND_EXTENSIONS.md` içinde uzantı olarak listelendi.

## Yön belirleme

| durum | `ΦΦ̇` | `Q_ψ^0` | fiziksel anlam |
|---|---|---|---|
| kanonik yokuş (Φ>0, Φ̇<0) | < 0 | **< 0** | ψ sektörü enerji kaybeder |
| fuel tırmanırken | > 0 | > 0 | ψ sektörü enerji kazanır (kanonik senaryoda gerçekleşmez) |
| Φ=0 geçişi | 0 | 0 | kanal anlık olarak kapanır |

Sayısal doğrulama: referans koşuda `Q_ψ^0`'nin işaret değiştirme oranı `0.526`; net integral
**negatif** (`-7.16e51 GeV⁴`) — yani yokuşun ilk yarısındaki negatif akım baskın.
