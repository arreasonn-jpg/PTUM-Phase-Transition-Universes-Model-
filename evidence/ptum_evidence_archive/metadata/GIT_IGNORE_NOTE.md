# Git Ignore Etkileşim Notu (Faz 0I)

- **Bulgu:** Deposun `.gitignore:40` kuralı `*.json` ile **tüm** JSON dosyalarını yok sayar (üstel `!reports/*.json` istisnası yalnız kök `reports/*.json` yolunu kapsar; arşiv altındaki yolları kapsamaz).
- **Etkilenen arşiv dosyaları (10):** `PTUM_EVIDENCE_ARCHIVE_MANIFEST_v1.0.json`, `json/canonical_regenerated_9ada298d/` altındaki8 kanonik summary JSON, `legacy_evidence/reports/ptum_gate5_consistency_audit.json`.
- **Karar:** Görev brief'i arşivin eksiksiz GitHub'da kalıcılaşmasını zorunlu kıldığı için bu10 dosya **yalnızca** `git add -f` ile eklendi. **`.gitignore` değiştirilmedi** (depo normları korundu); zorlama yalnız bu paketin yeni arşiv dosyalarına uygulanır, mevcut hiçbir dosyaya dokunmaz.
- **Tutarlılık:** Eklenen dosyalar diskteki içerikle birebir olduğu için `PTUM_EVIDENCE_ARCHIVE_SHA256SUMS.txt` ve manifest bu dosyaları zaten kapsar (üretim sırası: not eklendikten sonra manifest+SUMS yeniden üretildi).
- **Test/kabul etkisi:** Yok — bilimsel/kabul dosyalarına değişiklik yapılmadı; CI kapsamı değişmedi.
