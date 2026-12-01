# Bukti dan scoring

## 1. Membaca history

Urutan yang aman:

1. Tentukan scope yang diminta pengguna.
2. Identifikasi skill/percakapan yang benar-benar terlihat.
3. Catat materi yang dibahas, pertanyaan, jawaban, koreksi, dan hasil.
4. Jika ada file/DB, baca hanya jika path/izin jelas.
5. Pisahkan fakta, demonstrasi, laporan, inferensi, dan ketidakpastian.
6. Baru susun raport.

Jangan mengisi celah dengan asumsi. Jangan menganggap semua topik yang dibahas sudah dipahami.

## 2. Hierarki bukti pemahaman

| Level | Bukti |
| --- | --- |
| Kuat | Menjawab benar pada variasi baru, menjelaskan alasan, mengoreksi diri |
| Cukup | Menjawab benar pada contoh dasar, mampu mengikuti langkah |
| Rapuh | Benar dengan bantuan, salah pada variasi, atau ragu |
| Miskonsepsi | Ada kesalahan konsep berulang atau penjelasan yang salah |
| Belum terbukti | Hanya membaca/mendengar, belum ada jawaban |
| Belum tahu | Pengguna menyatakan belum pernah belajar atau diagnosis dasar gagal berulang |

Jangan memakai satu jawaban benar untuk menyimpulkan seluruh bab kuat. Jangan memakai satu kesalahan untuk menyimpulkan pengguna tidak mampu.

## 3. Data kuis

Ambil dari sumber yang terlihat:

```yaml
attempt_id: ...
quiz_id: ...
submitted_at: ...
total_questions: ...
answered: ...
fully_correct: ...
partial: ...
incorrect: ...
unanswered: ...
needs_review: ...
total_score: ...
max_score: ...
weighted_accuracy: ...
simple_accuracy: ...
per_question:
  - question_id: ...
    question_type: ...
    selected_options: []
    answer_text: ...
    status: ...
    is_correct: ...
    awarded_score: ...
    weight: ...
    correct_answer: {}
    explanation: ...
```

Jika field tidak ada, gunakan `unknown`; jangan menebak.

## 4. Rumus

```text
max_score = sum(weight soal yang dapat dinilai)
total_score = sum(awarded_score)
weighted_accuracy = total_score / max_score
auto_gradable_answered = jawaban yang dinilai otomatis dan benar-benar dijawab
simple_accuracy = fully_correct / auto_gradable_answered
```

- `max_score = 0` → `not_available`.
- `auto_gradable_answered = 0` → `not_available`.
- Essay dan `needs_review` tidak masuk denominator otomatis.
- `partial` tidak masuk `fully_correct`.
- `unanswered`: 0 awarded, tetapi tidak masuk denominator simple accuracy.
- Jika skor platform berbeda, tampilkan keduanya dan jelaskan perbedaannya jika diketahui.

## 5. Jawaban salah

Untuk setiap jawaban salah/parsial/kosong yang relevan, catat:

- nomor dan tipe soal;
- topik/kisi-kisi;
- jawaban pengguna;
- kunci/rubrik;
- status;
- skor dan bobot;
- kategori kesalahan;
- bukti singkat.

Kategori:

- `concept`: salah konsep;
- `prerequisite`: prasyarat hilang;
- `calculation`: hitung/satuan;
- `formula_condition`: salah rumus/syarat;
- `reading_question`: salah membaca soal;
- `terminology`: istilah;
- `option_selection`: memilih terlalu banyak/sedikit;
- `incomplete`: jawaban belum lengkap;
- `no_answer`: kosong;
- `needs_review`: tidak dapat dinilai otomatis.

Jangan memaksakan kategori jika bukti tidak cukup.

## 6. Pola kesalahan

Pola hanya boleh disimpulkan jika ada beberapa bukti yang konsisten. Sebutkan jumlah dan denominator. Untuk sampel 1–2 soal, tulis "sampel kecil". Jangan mengklaim kebiasaan permanen.

## 7. Rekomendasi

Format yang disarankan:

```markdown
### Prioritas 1 — ...
- Alasan:
- Bukti:
- Yang harus dipelajari:
- Latihan:
- Kriteria siap lanjut:
```

Pisahkan:

- **harus dipelajari**: belum ada dasar;
- **harus didalami**: dasar ada, belum stabil;
- **maintenance**: sudah kuat, cukup dipertahankan;
- **opsional**: pengayaan, bukan blocker.

## 8. Contoh perhitungan

Jika 4 soal auto-gradable dijawab, 3 benar, 1 salah, dan 1 essay manual:

```text
simple_accuracy = 3 / 4 = 75%
weighted_accuracy = total_score / max_score
needs_review = 1 essay (tidak masuk skor otomatis)
```

Jangan menulis 3/5 = 60% jika essay tidak termasuk denominator otomatis; jelaskan pemisahannya.
