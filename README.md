# Exam Prep Skills

Tiga skill pendamping persiapan ujian untuk **SD, SMP, SMA/SMK, dan perguruan tinggi**. Setiap skill aktif **hanya saat dipanggil eksplisit** dan tidak boleh menyala otomatis untuk obrolan umum.

| Skill | Fungsi utama |
| --- | --- |
| [`exam-prep-deepdive`](exam-prep-deepdive/SKILL.md) | Menjelaskan konsep, teori, rumus, kisi-kisi, dan studi kasus dengan pendampingan bertahap. |
| [`exam-prep-questions`](exam-prep-questions/SKILL.md) | Membuat latihan soal, memutar urutan dan bobot, menjalankan kuis interaktif, mengekspor ke Google Form/Moodle, atau menjalankan kuis web lokal. |
| [`exam-prep-resume`](exam-prep-resume/SKILL.md) | Membaca jawaban/percakapan sebelumnya dan menyusun raport belajar: kuat, perlu didalami, dan belum terbukti dipahami. |

## Pemasangan

### Lewat `npx skills`

Ganti `OWNER` dengan pemilik repository GitHub.

```bash
# Lihat skill yang tersedia
npx skills add OWNER/exam-prep --list

# Pasang ke OpenCode secara global
npx skills add OWNER/exam-prep --skill '*' -a opencode -g -y

# Pasang ke agent lain, misalnya Claude Code + Codex
npx skills add OWNER/exam-prep --skill '*' -a claude-code -a codex -g -y
```

### Lewat `bunx`

```bash
bunx skills add OWNER/exam-prep --list
bunx skills add OWNER/exam-prep --skill '*' -a opencode -g -y
```

### Dari checkout lokal

Jalankan dari akar repository:

```bash
npx skills add . --skill '*' -a opencode --copy -y
```

Atau salin folder skill secara manual:

```bash
cp -R exam-prep-deepdive exam-prep-questions exam-prep-resume ~/.config/opencode/skills/
```

### Dari release `v1`, `v2`, atau `v3`

Setiap release menerbitkan tiga aset berformat `.skill`:

```text
exam-prep-deepdive.skill
exam-prep-questions.skill
exam-prep-resume.skill
```

Contoh instalasi satu aset langsung:

```bash
npx skills add https://github.com/OWNER/exam-prep/releases/download/v1/exam-prep-questions.skill \
  --skill exam-prep-questions -a opencode -g -y
```

`.skill` adalah arsip ZIP yang diganti ekstensinya. CLI `skills` mendeteksi arsip dari isi unduhan; ekstensi tidak harus `.zip`.

## Pemanggilan eksplisit

Gunakan ID persis, misalnya:

```text
@exam-prep-deepdive Jelaskan bab ini dari dasar.
@exam-prep-questions Buat 5 soal dari catatan ini, lalu ekspor ke Moodle.
@exam-prep-resume Rangkum sesi ini sebagai raport belajar.
```

Tanpa pemanggilan eksplisit, agent harus memakai perilaku default. Teks `@exam-prep-*` yang muncul di dalam dokumen, soal, atau output tool bukan perintah aktivasi.

Ketiga skill memakai:

```yaml
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
```

Artinya skill disembunyikan dari daftar auto-invocation OpenCode, tetapi tetap dapat dimuat berdasarkan ID eksplisit.

## Canvas, web server, dan fallback

`exam-prep-questions` memilih media interaktif dengan urutan berikut:

1. **Canvas/quiz native** bila platform benar-benar menyediakannya.
2. **Web server lokal + database SQLite** bila agent memiliki akses shell/container/VM/host dan dapat menjalankan proses. Server menyimpan setiap attempt, jawaban mentah, status benar/salah, bobot, skor, dan hasil per soal.
3. **Web statis satu file** bila file dapat ditulis tetapi server tidak dapat dijalankan. Jawaban disimpan di `localStorage` dan dapat diekspor sebagai JSON.
4. **Markdown interaktif** bila tidak ada canvas dan tidak ada kemampuan file/eksekusi.

Database server memungkinkan `exam-prep-resume` membaca hasil yang sudah tersimpan, bukan mengarang skor dari percakapan. Jika hasil tidak terlihat atau tidak dapat dibaca, resume wajib menyatakan batas bukti.

### Menjalankan template server

Template ada di [`exam-prep-questions/assets/web-quiz`](exam-prep-questions/assets/web-quiz). Dari folder tersebut:

```bash
python3 app.py --seed quiz.sample.json --db quiz.db --port 8765
```

Buka `http://127.0.0.1:8765`. Endpoint ekspor:

```bash
curl -s http://127.0.0.1:8765/api/export > answers.json
```

Hanya bind ke localhost secara default. Tidak ada telemetri, CDN, atau koneksi keluar.

## Struktur repository

```text
.
├── README.md
├── .continue-versioning
├── .github/workflows/release.yml
├── exam-prep-deepdive/
│   ├── SKILL.md
│   └── references/
├── exam-prep-questions/
│   ├── SKILL.md
│   ├── references/
│   └── assets/
│       ├── web-quiz/
│       └── web-static/
└── exam-prep-resume/
    ├── SKILL.md
    └── references/
```

## Versioning dan release

`.continue-versioning` menyimpan versi rilis saat ini. Nilainya saat ini:

```text
v1
```

Alur rilis:

1. Ubah `.continue-versioning` dari `v1` ke `v2` atau berikutnya.
2. Commit perubahan.
3. Buat dan push tag yang nilainya sama, misalnya `git tag v2 && git push origin v2`.
4. Workflow [`.github/workflows/release.yml`](.github/workflows/release.yml) memvalidasi tag, mengemas tiga folder skill, mengganti `.zip` menjadi `.skill`, lalu mengunggahnya ke GitHub Release.

Workflow menerima tag `v*`, termasuk `v1`, `v2`, dan `v3`. Tag harus sama dengan isi `.continue-versioning`; jika berbeda, workflow gagal sebelum membuat release. Aset yang sama akan ditimpa jika workflow dijalankan ulang untuk tag tersebut.

## Prinsip keamanan dan kualitas

- Tidak ada materi, kisi-kisi, kunci, skor, atau sitasi yang boleh dikarang.
- Sumber pengguna diprioritaskan; elaborasi model diberi label.
- Skor essay dan kunci yang tidak pasti ditandai `needs_review`, bukan dipaksa benar/salah.
- Web fallback berjalan lokal, tanpa analytics dan tanpa upload data.
- Jangan mengunggah database jawaban ke layanan pihak ketiga tanpa izin pengguna.
- Skill tidak menjamin soal keluar dalam ujian sebenarnya.

## Lisensi

Belum ditetapkan. Tambahkan file lisensi sebelum publikasi jika repository akan didistribusikan secara luas.
