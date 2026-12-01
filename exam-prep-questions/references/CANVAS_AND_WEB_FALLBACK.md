# Canvas, web server, dan fallback

## 1. Matriks keputusan

| Kondisi | Media |
| --- | --- |
| Canvas/quiz native ada dan mendukung tipe + grading | Canvas native |
| Tidak ada canvas, tetapi agent punya shell/container/VM/host/isolation app dan bisa menjalankan proses | Web server lokal + SQLite |
| File bisa dibuat, server tidak bisa dijalankan | Web statis satu file |
| Tidak ada canvas, file, atau eksekusi | Markdown interaktif |

Jangan melewati level yang tersedia. Jangan mengklaim level yang tidak tersedia.

## 2. Canvas native

Gunakan tool/schema yang benar-benar ada. Jangan mengarang nama tool. Jika canvas hanya mendukung pilihan ganda:

- single-choice dapat dipakai;
- multi-select harus dipetakan hanya jika tool mendukung checkbox/multi-answer;
- isian/essay harus memakai fallback atau ditandai tidak didukung;
- kunci tidak ditampilkan sebelum submit;
- simpan jawaban mentah, status, skor, bobot, dan hasil per soal.

Jika canvas tidak bisa menyimpan hasil atau tidak bisa memberi benar/salah, gunakan fallback web.

## 3. Web server lokal + SQLite

Gunakan ini secara otomatis jika agent memiliki akses runtime dan pengguna meminta kuis interaktif. Template ada di `assets/web-quiz/`.

### Langkah

1. Buat folder output baru, misalnya:

   ```text
   exam-prep-output/<quiz-id>/
   ```

2. Salin:

   ```text
   app.py
   index.html
   quiz.sample.json
   README.md
   ```

3. Ganti `quiz.sample.json` dengan `quiz.json` berisi soal final. Jangan biarkan data sample sebagai soal pengguna.
4. Jalankan:

   ```bash
   python3 app.py --seed quiz.json --db quiz.db --port 8765
   ```

5. Buka `http://127.0.0.1:8765`.
6. Setelah pengguna selesai, ambil hasil:

   ```bash
   curl -s http://127.0.0.1:8765/api/export > answers.json
   ```

7. Berikan path `answers.json` dan ringkasan hasil. Jangan mengunggahnya ke publik.

Jika server tidak dapat dijalankan, tetap buat file dan berikan perintah run. Katakan **belum dijalankan**. Jangan memberi URL palsu.

### Database

SQLite menyimpan:

- `quizzes`: metadata kuis;
- `questions`: prompt, opsi, kunci, bobot, difficulty, HOT, origin, answer status, urutan;
- `attempts`: attempt pengguna, waktu, skor, akurasi, jumlah status;
- `answers`: jawaban mentah, pilihan, teks, status, benar/salah, skor, kunci, pembahasan.

Database adalah sumber hasil. AI dapat membaca `/api/export` atau query SQLite. Jangan mengubah attempt atau kunci setelah dinilai kecuali pengguna meminta koreksi eksplisit; jika diubah, buat attempt baru atau tandai revisi.

### API minimum

```text
GET  /api/health
GET  /api/quiz
POST /api/attempts
GET  /api/attempts/<id>
POST /api/attempts/<id>/answers
POST /api/attempts/<id>/submit
GET  /api/export
```

`GET /api/quiz` tidak boleh memuat kunci. Kunci baru boleh muncul setelah submit. `GET /api/attempts/<id>` sebelum submit tidak boleh membocorkan kunci.

### Keamanan server

- Bind default `127.0.0.1`, bukan `0.0.0.0`.
- Tidak ada autentikasi; jangan buka ke jaringan publik.
- Batasi body request.
- Jangan serve file di luar folder aplikasi.
- Tidak ada analytics, CDN, atau request keluar.
- Jangan menimpa database yang sudah ada tanpa `--reset` eksplisit.
- Jangan menghapus database pengguna secara otomatis.

## 4. Web statis satu file

Gunakan `assets/web-static/index.html` sebagai dasar. Ganti objek `QUIZ` dengan data final.

Persyaratan:

- satu file, tanpa server;
- jawaban dan hasil disimpan otomatis di `localStorage`;
- tombol **Kirim jawaban**, **Export JSON**, **Reset**, ditambah indikator status simpan;
- status per soal: `correct|incorrect|partial|unanswered|needs_review`;
- menyimpan pilihan mentah, teks, kunci, bobot, skor, dan penjelasan;
- export `answers.json`;
- peringatan bahwa data hanya tersimpan di browser tersebut;
- tidak ada CDN, framework, analytics, atau network request.

Jika `file://` dibatasi browser, sarankan membuka lewat server statis sederhana:

```bash
python3 -m http.server 8765
```

Namun jangan mengklaim server itu sudah berjalan.

## 5. UI

Wajib:

- semantic HTML;
- responsive, satu kolom, `max-width` sekitar 760px;
- font sistem;
- palet abu-abu netral: `#fafafa`, `#f4f4f5`, `#ffffff`, `#e4e4e7`, `#18181b`, `#71717a`, `#3f3f46`;
- border tipis, radius kecil, tanpa shadow berlebihan;
- label dan `fieldset`/`legend`;
- keyboard accessible, `focus-visible`;
- `aria-live` untuk hasil;
- tombol jelas dan tidak berlebihan;
- tanpa gradient, glassmorphism, emoji, ilustrasi filler, animasi, external font, icon library, ads, onboarding, atau hero section.

"Modern" berarti bersih dan tenang, bukan banyak efek.

## 6. Data hasil untuk resume

Sertakan minimal:

```yaml
quiz_id: ...
attempt_id: ...
submitted_at: ...
level: ...
subject: ...
source: ...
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
order_seed: ...
weight_seed: ...
per_question:
  - question_id: ...
    question_type: ...
    selected_options: []
    answer_text: ...
    correct_options: []
    correct_answers: []
    status: ...
    is_correct: ...
    awarded_score: ...
    weight: ...
    explanation: ...
```

Jangan mengisi nilai yang tidak ada. Essay dan kunci `needs_review` tidak boleh diubah menjadi benar/salah otomatis.

## 7. Handoff ke resume

Setelah kuis selesai, beri path ekspor dan contoh panggilan:

```text
@exam-prep-resume Baca hasil dari exam-prep-output/<quiz-id>/answers.json dan buat raport belajar.
```

Jangan memanggil resume sendiri. Jangan mengklaim resume sudah membaca file jika belum.
