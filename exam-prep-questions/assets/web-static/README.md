# Web quiz statis

Fallback satu file tanpa server. Gunakan ketika file dapat dibuat tetapi proses server tidak dapat dijalankan.

## Memakai

1. Salin `index.html` ke folder output.
2. Ganti objek `QUIZ` di dalam `<script>` dengan soal final.
3. Buka `index.html` di browser.
4. Jawab dan tekan **Kirim jawaban**.
5. Tekan **Export JSON** untuk menyimpan `answers.json`.

Data disimpan di `localStorage` browser. Data tidak tersinkron ke perangkat lain dan tidak dapat dibaca agent sampai pengguna mengekspor atau menempelkan hasilnya.

## Batasan

- Kunci jawaban ada di file HTML, sehingga tidak cocok untuk ujian dengan pengawasan ketat.
- Tidak ada database server.
- Tidak ada autentikasi.
- Essay dan `needs_review` tidak dinilai otomatis.
- Jika browser memblokir `file://`, buka melalui server statis lokal.

```bash
python3 -m http.server 8765
```
