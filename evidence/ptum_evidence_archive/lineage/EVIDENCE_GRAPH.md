# Kanıt Grafiği — Tarihsel Version Lineage (Faz 0I)

Düğümler ve kenarlar; sınıflandırma: VERIFIED / PARTIAL / UNRESOLVED / NOT RECORDED / NOT APPLICABLE (matris: `../PTUM_EVIDENCE_LINEAGE_MATRIX_v1.0.csv`).

```
[MAIN @55668f07]──(temel)──[YEREL DAL arena/1663d800 @55668f07]
      │                              │ fetch (Faz0I, salt-okunur)
      │                              ▼
      │                    [UZAK DAL @13eb089 = PR#36 head]
      │                              │
      │            ┌─────────────────┼──────────────────┬─────────────────┐
      │            ▼                 ▼                  ▼                 ▼
      │   plan 2b734ee0        kz 67cc59bb        test a37895fa     NPZ+JSON+raporlar
      │   (diff141 vs WT)     (diff15 vs WT)      (diff92 vs WT)    (byte-equal uçlar)
      │            ▲                 ▲                  ▲                 ▲
      │            │ zincir uçları   │ zincir uçları    │ zincir+geçişler │ manifest+ağaç
      │   6ef96322→d5362e10→9723bb9f→5cb5856→13eb089 (git içerik zinciri — VERIFIED uçlar)
      │            ▲                 ▲                  ▲
      │            │ (halka YOK)     │ (halka YOK)      │ a14464e4 → 9ada298d (geçişler VERIFIED)
      │   WT plan d22e82f7    WT kz b6b57572     WT test 5883cb65
      │   (hiçbir commit'te)  (hiçbir commit'te)  (6ef96322'de eklenmiş = WT içerik)
      │        │                    │
      │        ▼                    ▼
      │   blob e19fa0ea        blob 04a1ec22      blob 5f5de8b4 ←── WT ACCEPTANCE 56be3754
      │   (unreachable, MEVCUT, worktree ile birebir — RECOVERED/VERIFIED)
      │
      ├─[NPZ7]── kimlik: WT=manifest=ağaç (VERIFIED) ── üretici sürüm: UNRESOLVED (f8/f32 koşullu)
      │     │ raw_output_path (PARTIAL yol-bağı)
      │     ▼
      ├─[JSON8 özgün]── hash kayıtları (HASH_ONLY, LOCAL manifest) ── içerik: NOT_FOUND_IN_SEARCHED_SOURCES
      │     │ (kayıp; hiçbir commit/db/artifact'ta yok)
      │     ▼ [yeniden-üretim olayı = 9ada298d VERIFIED]
      ├─[JSON8 kanonik]── byte-equal WT-yok/manifest (kimlik VERIFIED) ── özgünle eşitlik: UNRESOLVED
      │
      ├─[LOCAL manifest29 f1132881]── karşılaştırma:29=13+10+6 (VERIFIED) ── farklı belge (213 satır138567ea)
      ├─[PRE_LOSS manifest8c4c6266]── binding birebir (VERIFIED);8 JSON satırı YOK
      ├─[ALL17]── içerik NOT_FOUND_IN_SEARCHED_SOURCES (kısmi hash1f9c4364)
      │
      ├─[KZ raporu358c899d / FINAL b4d2468a]── iki uç byte-equal (VERIFIED); üretim-commiti NOT RECORDED
      ├─[ACCEPTANCE56be3754↔290a5afe / CB↔76bb27c8]── diff'li (PARTIAL)
      │
      └─[Faz0A yedek23]── silindi; içerik worktree'de PRESERVED; batch-1+Faz0I23/23 (VERIFIED)
```

## Kritik ayrımlar (grafikte uygulanan kurallar)

1. **Test/source lineage ≠ NPZ producer lineage** (E07–E10): test zinciri VERIFIED, producer UNRESOLVED.
2. **Dosya hash'i ≠ üretim parametresi** (E11/E12): NPZ kimlik VERIFIED, parametre/üretici NOT RECORDED/UNRESOLVED.
3. **Manifest kaydı ≠ producer commit** (E17/E18): manifest kimlik kanıtı, üretim-anı değil.
4. **Byte-equal ≠ aynı üretim geçmişi** (E16): özgün-kanonik eşitliği kanıtlanmadı.
5. **f8/f32 koşullu** (E12): "doğrudan ve dönüşümsüz" iddiasıyla uyumsuzluk; kesin dışlama yok.
6. **settled etkisizliği kapsam-grenli** (E26): yalnız karşılaştırılan değer + Stage-1 grid.
