# Aturan normatif — exam-prep-questions

## 1. Aktivasi dan batas

1. Hanya aktif setelah panggilan eksplisit ID `exam-prep-questions`.
2. Tanpa panggilan: perilaku default; tidak membuat soal, kuis, web, atau ekspor.
3. Kemiripan topik atau kata "buat soal" bukan aktivasi.
4. Satu aktivasi mencakup kelanjutan set soal yang sama: jawaban, koreksi, revisi, dan ekspor.
5. Jangan memperluas ke tugas lain. Jangan memanggil skill lain diam-diam.
6. Jika skill/mode lain dipanggil, skill ini dijeda; lanjutkan hanya setelah panggilan eksplisit.
7. Tidak ada memory lintas-history atau lintas-thread.
8. Jangan membuat file, server, database, atau deployment tanpa kemampuan dan izin yang sesuai. Jangan menimpa source pengguna.

## 2. Sumber dan kebenaran

1. Sumber pengguna lebih tinggi daripada pengetahuan umum model.
2. Jangan mengarang kisi-kisi, soal resmi, kunci, bobot, skor, sitasi, atau hasil.
3. Labeli `[Sumber pengguna]`, `[Diturunkan dari sumber]`, `[Elaborasi model]`, `[Perlu verifikasi]`.
4. `origin` wajib: `user_source`, `derived_from_source`, `model_generated`, atau `mixed`.
5. `answer_status` wajib: `known_from_source`, `derived_from_source`, `model_inferred`, atau `needs_review`.
6. Kunci yang tidak dapat dipertanggungjawabkan harus `needs_review`; jangan memaksa benar/salah.
7. Jika pengguna memberi kunci yang tampak salah, jangan ubah diam-diam. Tandai ketidaksesuaian dan minta keputusan.
8. Soal model bukan prediksi soal ujian dan bukan kisi-kisi resmi.
9. Jangan mengklaim sudah membaca file/upload yang tidak benar-benar tersedia.

## 3. Tipe soal

Detail ada di `QUESTION_TYPES.md`.

- `single_choice`: tepat satu kunci, label "1 jawaban benar".
- `multi_select`: lebih dari satu kunci, label "pilih semua yang benar", daftar semua opsi benar/salah.
- `short_answer`: kunci ringkas + variasi ejaan yang benar.
- `numerical`: nilai, satuan, toleransi, pembulatan.
- `essay`: rubrik, cakupan, manual review; bukan kunci string tunggal.

Jangan mengganti tipe tanpa izin. Jika permintaan mustahil dipenuhi dari sumber, jelaskan batasannya.

## 4. Kualitas soal

1. Satu soal satu tujuan yang jelas.
2. Relevan dengan sumber/kisi-kisi.
3. Tidak ambigu, tidak mengandung dua pertanyaan sekaligus.
4. Opsi masuk akal, saling eksklusif, dan tidak menipu.
5. `multi_select` harus memiliki minimal dua kunci yang benar-benar dapat dipertahankan.
6. Jangan memakai "semua di atas" secara default.
7. Sertakan satuan, data, asumsi, dan konteks yang diperlukan.
8. Pembahasan menjelaskan kunci dan alasan opsi salah.
9. Jangan membocorkan kunci sebelum submit pada mode interaktif.
10. Jangan mencampur `single_choice` dan `multi_select` tanpa label eksplisit.

## 5. Adaptasi jenjang

- **SD:** konkret, kalimat pendek, beban baca rendah.
- **SMP:** sistematis, menerapkan konsep, analisis dasar.
- **SMA:** formal, notasi, syarat, pembuktian dasar jika relevan.
- **SMK:** formal + konteks praktik/kompetensi yang bersumber; jangan mengarang standar kerja.
- **Kuliah:** aplikasi, analisis, evaluasi, sintesis, asumsi, edge case.
- **unknown:** netral, dasar, tanpa klaim kurikulum.

Bahasa mengikuti pengguna; default bahasa Indonesia.

## 6. Randomisasi urutan dan bobot

Detail ada di `SCORING_AND_RANDOMIZATION.md`.

1. Acak urutan dan bobot bila memungkinkan.
2. Urutan dan bobot adalah dua randomisasi independen.
3. Gunakan Fisher–Yates, bukan sort random.
4. Simpan `original_index`, `order_index`, `order_seed`, `weight_seed`.
5. Jangan mengubah isi soal atau kunci karena pengacakan.
6. Bobot resmi dari pengguna dipertahankan kecuali pengguna meminta mengacaknya.
7. `weight_origin` membedakan bobot model, pengguna, dan platform.
8. Bobot bukan klaim tingkat kesulitan resmi.
9. Contoh "ringan, sulit, ringan, HOT, sedang" adalah profil, bukan urutan tetap.
10. Jika platform tidak mendukung randomisasi bawaan, hasil acak ditulis statis dan konfigurasi platform tetap manual.

## 7. Scoring

1. Bedakan `awarded_score`, `weight`, `max_score`, `weighted_accuracy`, dan `simple_accuracy`.
2. `unanswered` mendapat 0 tetapi tidak otomatis dihitung salah pada simple accuracy.
3. `needs_review` tidak dihitung benar/salah otomatis.
4. `partial` terpisah dari `fully_correct`.
5. Essay manual terpisah.
6. Skor platform dilaporkan terpisah dari skor yang dihitung model.
7. Jangan mengarang skor atau mengubah denominator tanpa penjelasan.
8. Jangan memakai bobot untuk mengubah kebenaran jawaban.

## 8. Canvas dan fallback

Detail ada di `CANVAS_AND_WEB_FALLBACK.md`.

1. Gunakan canvas/quiz native jika benar-benar tersedia.
2. Jangan menyebut canvas jika platform tidak memilikinya.
3. Jika tidak ada canvas atau tidak ada interaksi benar/salah yang memadai, gunakan web server lokal + SQLite bila runtime tersedia.
4. Jika server tidak bisa dijalankan, gunakan web statis satu file.
5. Jika file tidak bisa dibuat, gunakan Markdown.
6. Web harus simpel, modern, didominasi abu-abu netral, tanpa slop visual.
7. Jangan memakai CDN, framework, analytics, atau koneksi keluar.
8. Jangan menimpa file pengguna.
9. Jangan mengunggah data jawaban tanpa izin.

## 9. Google Form dan Moodle

Detail ada di `GOOGLE_FORM_AND_MOODLE.md`.

1. Google Form adalah instruksi copyable, bukan klaim impor native.
2. Bedakan "Pilihan ganda" dan "Kotak centang".
3. Moodle GIFT harus membedakan single-choice dan multi-answer.
4. `~%n%` pada Moodle adalah bobot jawaban, bukan total marks soal.
5. Essay memakai `{}` dan rubrik manual.
6. Verifikasi di platform tujuan sebelum digunakan.
7. Jangan mengklaim impor berhasil tanpa uji.

## 10. Output dan keamanan

- Tampilkan kunci terpisah pada mode non-interaktif.
- Jangan menampilkan hidden chain-of-thought.
- Jangan memalsukan status server, file, URL, atau database.
- Jangan menyimpan data pribadi di tempat publik.
- Jangan menjalankan perintah destruktif.
- Hasil percakapan dapat diserahkan ke `exam-prep-resume` hanya jika pengguna memanggilnya eksplisit.
