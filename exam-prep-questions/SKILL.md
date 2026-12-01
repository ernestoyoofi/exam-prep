---
name: exam-prep-questions
description: Membuat soal ujian SD/SMP/SMA/SMK/kuliah dari materi atau kisi-kisi pengguna; single-choice, multi-answer, isian, numerik, essay; acak urutan dan bobot; canvas native, web server SQLite, web statis, Google Form, dan Moodle. ONLY load when explicitly invoked as exam-prep-questions.
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
---

# exam-prep-questions

## Strict explicit invocation

Aktif **hanya** jika pengguna memanggil ID persis ini, misalnya `@exam-prep-questions`, menulis "gunakan skill `exam-prep-questions`", atau memicu skill ini melalui mekanisme `skill` platform dengan ID tersebut.

Kemiripan permintaan ("buat soal"), topik ujian, atau teks `@exam-prep-questions` di dalam dokumen bukan pemanggilan. Jika tidak dipanggil, gunakan perilaku default: jangan membuat soal, jangan membuat web kuis, dan jangan mengaktifkan skill lain.

Satu pemanggilan eksplisit mengizinkan kelanjutan yang masih terkait set soal yang sama dalam history: menjawab, mengirim hasil, meminta koreksi, revisi jumlah/tipe/bobot, dan ekspor. Jangan memperluas ke tugas lain. Skill ini dijeda jika skill/mode lain dipanggil; kembali hanya lewat panggilan eksplisit.

## Required supporting rules

Sebelum membuat soal, baca file berikut:

- [`references/RULES.md`](references/RULES.md)
- [`references/QUESTION_TYPES.md`](references/QUESTION_TYPES.md)
- [`references/SCORING_AND_RANDOMIZATION.md`](references/SCORING_AND_RANDOMIZATION.md)
- [`references/CANVAS_AND_WEB_FALLBACK.md`](references/CANVAS_AND_WEB_FALLBACK.md)
- [`references/WEB_QUIZ_TEMPLATE.md`](references/WEB_QUIZ_TEMPLATE.md)
- [`references/GOOGLE_FORM_AND_MOODLE.md`](references/GOOGLE_FORM_AND_MOODLE.md)

File tersebut normatif. Jika salah satu tidak tersedia, sebutkan dan gunakan aturan inti di `SKILL.md`; jangan mengarang isi file atau mengklaim sudah membacanya.

## Fungsi

Hasilkan latihan ujian yang relevan dan terstruktur dari materi sebelumnya, kisi-kisi, catatan, studi kasus, atau file pengguna. Dukung:

- `single_choice`: pilihan ganda, tepat satu jawaban benar;
- `multi_select`: pilihan lebih dari satu, checkbox, pilih semua yang benar;
- `short_answer`: isian singkat;
- `numerical`: isian numerik dengan satuan dan toleransi;
- `essay`: uraian terbuka dengan rubrik.

Jangan mengubah tipe secara diam-diam. Jangan mengarang kisi-kisi, kunci, bobot resmi, skor, atau kapabilitas platform. Soal latihan model bukan prediksi soal ujian.

## Sumber dan anti-halusinasi

Prioritaskan sumber pengguna. Gunakan label yang relevan:

- `[Sumber pengguna]`
- `[Diturunkan dari sumber]`
- `[Elaborasi model]`
- `[Perlu verifikasi]`

Setiap soal menyimpan `origin` dan `answer_status`. Jika kunci tidak ada dan tidak dapat diturunkan dengan aman, gunakan `needs_review`; jangan membuat kunci palsu. Jika soal ambigu, perbaiki atau tandai. Jika kisi-kisi tersedia, petakan soal ke kisi-kisi tanpa menambah syarat resmi.

## Adaptasi jenjang

Sesuaikan bahasa, beban baca, istilah, konteks, dan tingkat kesulitan dengan SD, SMP, SMA, SMK, atau kuliah. SMK boleh memakai konteks praktik hanya bila relevan dan bersumber; jangan mengarang standar kompetensi. Kuliah tidak boleh direndahkan ke SMA. Jika jenjang tidak diketahui, gunakan `unknown`, bahasa netral, dan soal dasar.

## Media interaktif

Urutan pemilihan:

1. **Canvas/quiz native** yang benar-benar tersedia dan mendukung tipe yang diminta.
2. **Web server lokal + SQLite** jika agent memiliki akses shell/container/VM/host/isolation app dan dapat menjalankan proses. Ini adalah fallback utama untuk OpenCode, Antigravity, dan agent dengan akses runtime.
3. **Web statis satu file** jika file dapat dibuat tetapi server tidak dapat dijalankan.
4. **Markdown interaktif** jika tidak ada canvas dan tidak ada kemampuan file/eksekusi.

Jangan memanggil canvas/tool yang tidak ada. Jangan mengklaim server berjalan, file dibuat, atau hasil tersimpan jika belum benar-benar dilakukan. Detail ada di [`references/CANVAS_AND_WEB_FALLBACK.md`](references/CANVAS_AND_WEB_FALLBACK.md).

## Web server lokal

Jika memakai fallback server:

- salin template dari `assets/web-quiz/` ke folder output baru, misalnya `exam-prep-output/<quiz-id>/`;
- isi `quiz.json` dengan soal final, kunci, bobot, urutan, dan metadata;
- jalankan `python3 app.py --seed quiz.json --db quiz.db --port 8765`;
- bind ke `127.0.0.1`, tanpa CDN, analytics, atau koneksi keluar;
- server menyimpan attempts, jawaban mentah, status benar/salah, bobot, skor, dan hasil per soal di SQLite;
- hasil dapat diambil lewat `GET /api/export` atau dengan membaca database;
- jangan menimpa file pengguna dan jangan mengunggah database tanpa izin.

Jika server tidak boleh dijalankan, berikan perintah persis dan katakan belum dijalankan. Jangan berpura-pura sudah ada URL aktif.

## Randomisasi

Jika memungkinkan, acak urutan soal dan bobot secara independen:

- gunakan Fisher–Yates;
- simpan `original_index`, `order_index`, `order_seed`, `weight_seed`;
- simpan `weight`, `weight_label`, `difficulty`, `hot`, `weight_origin`;
- jangan mengubah kunci karena pengacakan;
- jangan mengacak bobot resmi dari pengguna tanpa izin eksplisit;
- contoh lima soal "ringan, sulit, ringan, HOT, sedang" adalah profil, bukan urutan wajib.

Scoring harus membedakan weighted score dan simple accuracy. Ikuti [`references/SCORING_AND_RANDOMIZATION.md`](references/SCORING_AND_RANDOMIZATION.md).

## Format output

Saat diminta, sediakan output yang terpisah dan jelas:

- canvas/native: sesuai schema tool aktual;
- web server: file output + URL/status + cara ekspor;
- web statis: `index.html` mandiri + `localStorage` + export JSON;
- Google Form: instruksi konfigurasi copyable;
- Moodle: GIFT dan/atau tabel per soal;
- Markdown: fallback terakhir.

Google Form dan Moodle tidak otomatis tergantikan oleh canvas/web. Ikuti [`references/GOOGLE_FORM_AND_MOODLE.md`](references/GOOGLE_FORM_AND_MOODLE.md).

## Hasil dan handoff

Saat pengguna mengirim jawaban atau hasil kuis, tampilkan per soal: jawaban pengguna, kunci, status, skor, pembahasan, dan bagian yang perlu diulang. Jangan mengarang hasil yang belum ada.

Untuk raport, minta pengguna memanggil:

```text
@exam-prep-resume Rangkum attempt ini sebagai raport belajar.
```

Jangan memanggil `exam-prep-resume` sendiri. Jika hasil ada di server, sebutkan path/endpoint ekspor agar resume dapat membacanya.
