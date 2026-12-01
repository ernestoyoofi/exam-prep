# Scoring dan randomisasi

## 1. Randomisasi urutan

Aktifkan `randomize_order: true` bila memungkinkan. Gunakan Fisher–Yates:

```text
for i from n-1 down to 1:
  j = random integer in [0, i]
  swap a[i], a[j]
```

Jangan memakai `Array.sort(() => Math.random() - 0.5)` karena distribusinya tidak seragam.

Simpan:

```yaml
order_seed: 123456
original_index: 2
order_index: 0
```

Isi soal, opsi, kunci, dan pembahasan tidak boleh berubah karena urutan.

## 2. Randomisasi bobot

Aktifkan `randomize_weights: true` untuk latihan yang dibuat model bila memungkinkan.

- `weight_choices: [1, 2, 3, 5]` adalah default yang disarankan.
- Pilih bobot per soal secara independen dari urutan.
- Simpan `weight_seed` agar hasil dapat direproduksi.
- Simpan `weight_origin: model_random`.
- `weight_label`: `light`, `medium`, `hard`, atau `heavy_hot`.
- `difficulty` tidak otomatis sama dengan `weight_label`; keduanya boleh berbeda.
- `hot: true` hanya jika soal memang menuntut penalaran tingkat tinggi, bukan karena bobotnya besar.
- Bobot `5` bukan klaim bobot resmi ujian.

Jika pengguna memberi bobot/poin resmi:

```yaml
weight_origin: user_source
```

Pertahankan bobot tersebut. Jangan mengacaknya kecuali pengguna secara eksplisit meminta. Jika bobot resmi tidak ada, bobot model harus ditandai sebagai bobot latihan.

## 3. Profil kesulitan

Contoh permintaan:

```text
5 soal: 1 ringan, 1 sulit, 1 ringan, 1 HOT, 1 sedang
```

Rencana:

1. Buat 5 soal dengan profil tersebut.
2. Acak urutannya.
3. Acak bobot secara terpisah.
4. Simpan seed, original index, order index, dan bobot.
5. Jangan mempertahankan urutan Q1–Q5 kecuali pengguna memintanya.

"Ringan" dan "sulit" merujuk pada tuntutan kognitif soal, bukan sekadar bobot.

## 4. Rumus skor

```text
max_score = sum(weight untuk soal yang dapat dinilai)
total_score = sum(awarded_score)
weighted_accuracy = total_score / max_score
simple_accuracy = fully_correct / auto_gradable_answered
```

Aturan:

- `unanswered`: `awarded_score = 0`; tetap masuk `max_score`; bukan `fully_correct`.
- `needs_review`: dikeluarkan dari denominator otomatis; jangan dianggap benar atau salah.
- `essay`: manual review; dikeluarkan dari skor otomatis kecuali rubrik dan penilaian eksplisit tersedia.
- `partial`: `awarded_score` parsial, tetapi bukan `fully_correct`.
- `incorrect`: 0.
- Jika `auto_gradable_answered = 0`, `simple_accuracy = not_available`.
- Jika `max_score = 0`, `weighted_accuracy = not_available`.
- Skor dari platform/LMS dilaporkan terpisah dari skor yang dihitung model.

## 5. Partial credit multi-answer

Jika pengguna meminta partial credit, nyatakan aturannya. Contoh aturan yang aman dan sederhana:

```text
rasio = max(0, jumlah opsi benar yang dipilih - jumlah opsi salah yang dipilih)
        / jumlah opsi benar
awarded_score = weight * min(1, rasio)
```

Aturan lain harus ditulis eksplisit. Jangan memakai partial credit diam-diam. Jangan memberi nilai negatif tanpa persetujuan.

## 6. Rekap per tipe

Sertakan:

| Tipe | Dijawab | Benar | Salah | Parsial | Kosong | Needs review |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| single_choice | | | | | | |
| multi_select | | | | | | |
| short_answer | | | | | | |
| numerical | | | | | | |
| essay | | | | | | manual |

Jangan menggabungkan essay manual ke skor otomatis.

## 7. Reproducibility

Nilai seed harus cukup untuk menghasilkan urutan dan bobot yang sama pada algoritma yang sama. Simpan seed di output dan database. Jika runtime tidak mendukung seed, tulis bahwa hasil tidak reprodusibel.

## 8. Integrasi platform

- **Canvas native**: kirim `weight`, `order_index`, dan seed jika schema mendukung.
- **Server SQLite**: simpan semuanya; ekspor lewat `/api/export`.
- **Google Form**: poin adalah konfigurasi manual; jangan klaim randomisasi/weighting native.
- **Moodle**: `~%n%` adalah bobot jawaban, bukan total marks. Set marks soal secara terpisah.
- **Markdown**: tampilkan urutan dan bobot hasil acak; jangan mengklaim platform menerapkannya.
