# Google Form dan Moodle

Keduanya adalah output ekspor. Canvas dan web tidak menghapus kewajiban menyediakan format ini jika diminta.

## Google Form

Google Form tidak diimpor sebagai file native. Berikan instruksi konfigurasi copyable.

```markdown
## GOOGLE FORM — <judul>
- Jenjang:
- Sumber:
- Total soal:
- Total poin:
- Catatan: konfigurasi poin dan koreksi dilakukan manual

### Pertanyaan n
**Judul:** ...
**Jenis:** Pilihan ganda | Kotak centang | Isian singkat | Paragraf
**Pertanyaan:** ...
**Opsi:**
1. ...
2. ...
**Wajib:** Ya/Tidak
**Poin/bobot:** ...
**Kunci:** ...
**Scoring:** exact / partial / manual / numeric tolerance
**Validasi:** ...
**Pembahasan:** ...
```

Pemetaan:

| Tipe | Google Form | Catatan |
| --- | --- | --- |
| `single_choice` | Pilihan ganda | Tepat satu jawaban benar |
| `multi_select` | Kotak centang | Tulis "Pilih semua yang benar"; daftar semua kunci |
| `short_answer` | Isian singkat | Kunci manual/otomatis sesuai fitur |
| `numerical` | Isian singkat | Tambahkan validasi angka; satuan di prompt |
| `essay` | Paragraf | Rubrik manual |

Aturan:

1. Jangan menyebut `multi_select` hanya sebagai "pilihan ganda".
2. Jangan mengklaim Google Form mendukung scoring parsial tanpa verifikasi.
3. Jangan mengklaim kunci isian/paragraf dinilai otomatis jika tidak.
4. Poin dan bobot hasil random tetap harus diisi manual.
5. Sediakan answer key terpisah dengan nomor, tipe, kunci, bobot, pembahasan.
6. Jangan mengklaim impor native.

## Moodle GIFT

Gunakan UTF-8. Satu soal per blok. Beri satu baris kosong antar-soal. Escape karakter literal: `\~`, `\=`, `\#`, `\{`, `\}`, `\:`.

### Single-choice

Tepat satu `=`.

```gift
// TYPE: single_choice; exactly one correct answer
// WEIGHT: 2; set question marks manually in Moodle
::Q1:: Pertanyaan ... {
=Jawaban benar#Feedback benar
~Jawaban salah#Feedback salah
~Jawaban salah lain#Feedback salah
}
```

### Multi-answer

Tidak memakai `=`. Gunakan `~%n%` untuk jawaban benar dan `~` atau `~%-n%` untuk salah. Total bobot positif harus 100. Ini bobot jawaban, bukan total marks soal.

```gift
// TYPE: multi_select; choose all correct answers; multiple correct answers
// WEIGHT: 5; set question marks manually in Moodle
::Q2:: Pilih semua yang benar. ... {
~%50%Jawaban benar 1
~%50%Jawaban benar 2
~Jawaban salah 1
~Jawaban salah 2
}
```

Untuk dua benar + dua salah tanpa penalti, gunakan dua `~%50%` dan dua `~`. Jangan menulis `=Jawaban` pada multi-answer. Jangan mencampur syntax single-choice. Verifikasi partial credit dan negative weighting di versi Moodle target.

### Short answer

```gift
// TYPE: short_answer
// WEIGHT: 1; set question marks manually in Moodle
::Q3:: Isian ... {
=jawaban
=ejaan diterima lain
}
```

### Numerical

```gift
// TYPE: numerical; unit ...; tolerance ...
// WEIGHT: 2; set question marks manually in Moodle
::Q4:: Hitung ... {#4.2:0.1}
```

### Essay

```gift
// TYPE: essay; manual review with rubric
// WEIGHT: 5; set question marks manually in Moodle
::Q5:: Uraian ... {}
```

Rubrik ditulis di luar blok GIFT atau di catatan konfigurasi. Jangan mengklaim essay dinilai otomatis.

## Catatan konfigurasi Moodle

Setelah GIFT, berikan tabel:

| No | Tipe Moodle | Single/Multi | Kunci | Salah | Marks | Partial/tolerance | Rubrik |
| --- | --- | --- | --- | --- | ---: | --- | --- |
| 1 | MCQ | single | ... | ... | 2 | exact | ... |
| 2 | MCQ | multi-answer | ... | ... | 5 | ... | ... |
| 3 | Short answer | - | ... | - | 1 | exact | ... |
| 4 | Numerical | - | ... | - | 2 | 0.1 | ... |
| 5 | Essay | - | rubrik | - | 5 | manual | ... |

Marks soal diatur terpisah dari `~%n%`. Jangan mengklaim GIFT menyimpan total marks soal.

## Urutan dan bobot acak

- Google Form: tulis poin hasil random; user mengisi manual.
- Moodle: tulis `WEIGHT` di komentar dan tabel; user mengatur marks manual.
- Jangan mengacak ulang urutan saat menyalin ke platform tanpa memberi tahu.
- Sertakan `order_index`, `original_index`, dan seed di catatan.

## Verifikasi

Sebelum dipakai:

1. Impor GIFT di Moodle sandbox.
2. Cek tipe soal yang terbentuk.
3. Cek multi-answer benar-benar checkbox.
4. Cek bobot, partial credit, dan negative weighting.
5. Cek essay manual.
6. Cek Google Form satu jawaban vs checkbox.
7. Jangan mengklaim sudah diuji jika belum.
