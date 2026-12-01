# Template web quiz

Template nyata berada di:

```text
assets/web-quiz/
├── app.py
├── index.html
├── quiz.sample.json
└── README.md
```

Fallback tanpa server:

```text
assets/web-static/
└── index.html
```

## Cara memakai template server

1. Salin seluruh isi `assets/web-quiz/` ke folder output baru.
2. Ganti `quiz.sample.json` menjadi `quiz.json`.
3. Isi `quiz.json` dengan data final, termasuk kunci, bobot, urutan, seed, dan metadata sumber.
4. Jangan mengubah `app.py` kecuali diperlukan. Jika diubah, uji endpoint utama.
5. Jalankan:

   ```bash
   python3 app.py --seed quiz.json --db quiz.db --port 8765
   ```

6. Buka `http://127.0.0.1:8765`.
7. Ekspor hasil:

   ```bash
   curl -s http://127.0.0.1:8765/api/export > answers.json
   ```

## Aturan edit template

- Jangan menaruh kunci di respons `GET /api/quiz`.
- Jangan menambahkan dependency eksternal.
- Jangan mengganti SQLite dengan layanan cloud.
- Jangan mengaktifkan CORS wildcard.
- Jangan membuka bind ke publik secara default.
- Jangan menghapus tombol export.
- Jangan menghapus penyimpanan jawaban mentah.
- Jangan mengubah status essay menjadi otomatis benar.
- Jangan menambahkan analytics.
- Pertahankan palet abu-abu dan layout minimal.

## Mengganti sample

File `quiz.sample.json` adalah contoh lima soal. Hapus seluruh isi sample dan ganti dengan soal final. Jika sample dibiarkan, beri label jelas bahwa itu contoh dan jangan mencampurnya dengan quiz pengguna.

## Validasi minimum

- [ ] Server start tanpa dependency.
- [ ] `GET /api/quiz` tidak memuat kunci.
- [ ] Attempt baru tersimpan.
- [ ] Setiap tipe soal dapat dijawab.
- [ ] Submit mengembalikan hasil.
- [ ] `answers` menyimpan pilihan mentah dan teks.
- [ ] `needs_review` tidak dihitung benar.
- [ ] `GET /api/export` mengembalikan JSON.
- [ ] Reload tidak kehilangan attempt.
- [ ] Database tidak ditimpa tanpa `--reset`.

## Fallback statis

Gunakan `assets/web-static/index.html` bila server tidak bisa dijalankan. Ganti objek `QUIZ` di dalam file. Data hanya tersimpan di browser. Sertakan tombol export JSON dan peringatan penyimpanan lokal.
