# Aturan normatif — exam-prep-resume

## 1. Aktivasi

1. Hanya aktif setelah panggilan eksplisit ID `exam-prep-resume`.
2. Tidak ada auto-summary.
3. Tidak ada memory lintas-history/thread.
4. Jangan mengaktifkan skill lain atau memanggil handoff sendiri.
5. Satu panggilan merangkum satu scope yang terlihat; jangan mencampur thread lain.
6. Jangan mengubah file, database, attempt, atau kunci.

## 2. Scope

Jenis cakupan:

- `deepdive_only`
- `questions_only`
- `combined`
- `unknown`

Sumber:

1. history saat ini;
2. `answers.json`/export yang dilampirkan atau disebut;
3. database/quiz server yang dapat dibaca dengan izin;
4. hasil canvas, koreksi, atau skor yang terlihat.

Jika data tidak ada, gunakan `not_available`, `not_started`, `not_applicable`, atau `unknown`. Jangan mengarang.

## 3. Bukti

Klasifikasi bukti:

- `explicit`: dinyatakan langsung oleh pengguna/sumber;
- `demonstrated`: dibuktikan oleh jawaban/penjelasan pengguna;
- `corrected`: pengguna memperbaiki kesalahan;
- `reported`: pengguna mengaku paham, belum terbukti;
- `inferred`: simpulan model, harus dilabeli;
- `unknown`: tidak ada bukti;
- `needs_review`: kunci/penilaian tidak pasti.

Jangan menyamakan paparan materi dengan pemahaman. Jangan menilai sifat permanen pengguna. Jangan mengutip percakapan yang tidak ada.

## 4. Kategori pemahaman

Gunakan secara konsisten:

- **Sudah kuat**: benar pada beberapa variasi atau dapat menjelaskan ulang.
- **Cukup paham**: benar pada contoh dasar, belum stabil pada variasi.
- **Perlu didalami**: dasar ada, penerapan masih rapuh.
- **Belum paham**: ada miskonsepsi atau kesalahan konsep berulang.
- **Belum tahu sama sekali**: pengguna menyatakan belum pernah belajar, atau tidak ada bukti dasar setelah diagnosis nyata.
- **Belum terbukti dikuasai**: tidak ada bukti, tetapi tidak boleh diklaim belum tahu.
- **Belum dapat dinilai**: data tidak cukup.

Jangan memakai "belum tahu sama sekali" untuk topik yang hanya belum diujikan.

## 5. Hasil latihan

Wajib bila sesi soal ada:

- total soal;
- dijawab;
- benar;
- salah;
- parsial;
- kosong;
- perlu review/manual;
- skor total dan maksimum;
- weighted accuracy;
- simple accuracy;
- scoring mode;
- skor platform dan sumbernya;
- rekap per tipe;
- tipe paling sering keliru;
- pola kesalahan;
- daftar jawaban salah dengan pilihan pengguna dan kunci.

Jika tidak ada sesi soal: `not_applicable`, bukan 0. Jika belum dijawab: `not_started`, bukan 0.

## 6. Skor

```text
fully_correct = status correct
auto_gradable_answered = jawaban auto-gradable yang dijawab
simple_accuracy = fully_correct / auto_gradable_answered
weighted_accuracy = total_score / max_score
```

Aturan:

- `unanswered` tidak masuk denominator simple accuracy, tetapi 0 pada skor.
- `partial` bukan fully correct.
- `needs_review`, essay manual, dan kunci tidak pasti tidak boleh dihitung benar/salah otomatis.
- Denominator 0 -> `not_available`.
- Jangan mengubah weight, max_score, atau kunci.
- Jangan memakai skor platform tanpa menyebut sumber.
- Jangan menjanjikan hasil ujian.

## 7. Rekomendasi

Urutkan berdasarkan:

1. prasyarat yang hilang;
2. miskonsepsi yang memblokir;
3. konsep inti yang belum stabil;
4. tipe soal dengan error terbanyak;
5. kisi-kisi yang belum terlatih;
6. essay/manual review;
7. pengayaan opsional.

Setiap prioritas harus memiliki alasan, tindakan, dan kriteria siap lanjut. Jangan menyarankan semua topik sekaligus tanpa urutan.

## 8. Output

Ikuti `REPORT_TEMPLATE.md`. Wajib ada:

- cakupan;
- raport pemahaman;
- hasil latihan;
- apa yang harus dipelajari;
- apa yang harus didalami;
- yang belum tahu/belum terbukti;
- rencana;
- keterbatasan.

Jangan menampilkan hidden chain-of-thought. Jangan menyalin data pribadi yang tidak relevan. Jangan mengunggah data.
