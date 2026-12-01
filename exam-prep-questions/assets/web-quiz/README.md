# Web quiz lokal

Template kuis dengan server Python standard library + SQLite. Tidak memerlukan npm, framework, CDN, atau koneksi internet.

## Menjalankan

Dari folder ini:

```bash
python3 app.py --seed quiz.sample.json --db quiz.db --port 8765
```

Buka `http://127.0.0.1:8765`.

Untuk data final, ganti `quiz.sample.json` dengan `quiz.json`, lalu:

```bash
python3 app.py --seed quiz.json --db quiz.db --port 8765
```

Jika database sudah berisi soal, seed dilewati. Untuk mengulang dari nol secara eksplisit:

```bash
python3 app.py --seed quiz.json --db quiz.db --reset
```

`--reset` menghapus database. Jangan jalankan tanpa memastikan data lama tidak diperlukan.

## Ekspor hasil

Saat server berjalan:

```bash
curl -s http://127.0.0.1:8765/api/export > answers.json
```

Atau tanpa server:

```bash
python3 app.py --db quiz.db --export answers.json
```

File export memuat quiz, soal, attempt, jawaban mentah, status, skor, bobot, kunci, dan pembahasan.

## API

```text
GET  /api/health
GET  /api/quiz
POST /api/attempts
GET  /api/attempts/<id>
POST /api/attempts/<id>/answers
POST /api/attempts/<id>/submit
GET  /api/export
```

`GET /api/quiz` dan attempt yang belum dikirim tidak memuat kunci. Kunci dan pembahasan muncul setelah submit.

## Penyimpanan

- `quiz.db`: database SQLite.
- `localStorage`: hanya menyimpan ID attempt aktif di browser.
- Jawaban sebenarnya disimpan di SQLite melalui API.

Tabel:

- `quizzes`
- `questions`
- `attempts`
- `answers`

## Keamanan

- Default bind `127.0.0.1`.
- Tidak ada autentikasi.
- Jangan buka ke jaringan publik.
- Tidak ada analytics atau request keluar.
- Jangan commit `quiz.db` atau `answers.json` berisi data pengguna.

## Catatan

- Essay dan kunci `needs_review` tidak dinilai otomatis.
- Partial credit multi-answer hanya dipakai jika `scoring_mode` soal adalah `partial_credit`.
- Bobot `%` Moodle bukan total marks soal; atur marks di Moodle secara terpisah.
- Template ini bukan pengganti verifikasi platform LMS.
