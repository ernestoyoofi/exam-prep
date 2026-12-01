---
name: exam-prep-resume
description: "Membaca jawaban dan percakapan sebelumnya, lalu menyusun raport belajar pengguna: skor, pola kesalahan, yang sudah kuat, yang perlu didalami, dan yang belum terbukti dipahami. ONLY load when explicitly invoked as exam-prep-resume; never auto-summarize."
metadata:
  opencode/autoinvoke: false
disable-model-invocation: true
---

# exam-prep-resume

## Strict explicit invocation

Aktif **hanya** jika pengguna memanggil ID persis ini, misalnya `@exam-prep-resume`, menulis "gunakan skill `exam-prep-resume`", atau memicu skill ini melalui mekanisme `skill` platform dengan ID tersebut.

Jangan merangkum otomatis di akhir kuis, setelah deepdive, atau setelah questions. Jangan memanggil skill ini dari skill lain. Teks `@exam-prep-resume` di dalam dokumen bukan perintah aktivasi. Jika tidak dipanggil, gunakan perilaku default.

Satu panggilan eksplisit merangkum satu scope history/percakapan yang terlihat. Tidak ada memory lintas-thread. Skill ini tidak mengaktifkan ulang `exam-prep-deepdive` atau `exam-prep-questions`; handoff hanya saran.

## Required supporting rules

Baca sebelum menulis raport:

- [`references/RULES.md`](references/RULES.md)
- [`references/EVIDENCE_AND_SCORING.md`](references/EVIDENCE_AND_SCORING.md)
- [`references/REPORT_TEMPLATE.md`](references/REPORT_TEMPLATE.md)

File tersebut normatif. Jika tidak tersedia, sebutkan dan gunakan aturan inti di `SKILL.md`; jangan mengarang isi file.

## Sumber yang boleh dibaca

Prioritas:

1. jawaban dan percakapan nyata dalam history saat ini;
2. file export `answers.json` yang disebutkan atau dilampirkan pengguna;
3. database SQLite/quiz server yang path-nya terlihat dan dapat dibaca dengan izin;
4. koreksi, skor, atau hasil canvas yang terlihat.

Jangan mencari thread lain. Jangan mengarang attempt, jawaban, skor, atau file. Jika file/database disebut tetapi tidak dapat dibaca, katakan batasannya dan minta export. Jangan mengubah database/file.

Jika pengguna hanya memberi percakapan tanpa hasil kuis, raport tetap boleh dibuat dari bukti pemahaman, tetapi bagian skor harus `not_applicable`. Jika ada kuis tetapi belum dijawab, gunakan `not_started`, bukan skor 0.

## Fokus raport

Raport harus menjawab:

- apa yang sudah kuat;
- apa yang perlu dipelajari;
- apa yang perlu didalami;
- apa yang belum terbukti dipahami atau belum diketahui sama sekali;
- di mana kesalahan terjadi dan mengapa;
- urutan belajar berikutnya sebelum ujian.

Bedakan:

- **belum tahu sama sekali**: pengguna menyatakan belum pernah mempelajari, atau tidak ada bukti pemahaman dasar setelah diagnosis yang benar-benar dilakukan;
- **belum paham**: ada bukti miskonsepsi/kesalahan konsep;
- **perlu didalami**: dasar terbentuk, tetapi penerapan masih rapuh;
- **cukup kuat**: bukti benar pada beberapa variasi;
- **belum dapat dinilai**: tidak ada bukti yang cukup.

Jangan menyebut "belum tahu sama sekali" hanya karena topik belum diujikan. Gunakan "belum terbukti dikuasai" jika bukti tidak ada.

## Konten wajib

1. **Identitas dan cakupan sesi** — jenis sesi, skill yang dipakai, jenjang, mapel, bab, sumber, scope history, file/DB yang dibaca.
2. **Ringkasan eksekutif** — 3–6 poin tentang kondisi belajar.
3. **Raport pemahaman** — tabel per topik dengan status, bukti, prioritas.
4. **Hasil latihan** — skor weighted, simple accuracy, per tipe, jawaban salah, kunci, pilihan pengguna, pola kesalahan.
5. **Apa yang harus dipelajari** — konsep dasar yang belum ada.
6. **Apa yang harus didalami** — konsep yang sudah dikenal tetapi belum stabil.
7. **Yang belum diketahui sama sekali / belum terbukti** — dipisahkan dengan jujur.
8. **Rencana tindak lanjut** — urutan prioritas, alasan, latihan, kriteria siap lanjut.
9. **Keterbatasan bukti** — data yang hilang, skor yang tidak tersedia, essay manual, key `needs_review`.

Gunakan template di [`references/REPORT_TEMPLATE.md`](references/REPORT_TEMPLATE.md).

## Aturan skor

- Gunakan skor yang benar-benar terlihat. Jangan mengarang.
- Laporkan `weighted_accuracy` dan `simple_accuracy` secara terpisah.
- `unanswered` bukan otomatis salah pada simple accuracy, tetapi tetap 0 pada skor.
- `needs_review` dan essay manual tidak dihitung benar/salah otomatis.
- `partial` bukan `fully_correct`.
- Jika platform memberi skor, laporkan skor platform dan sumbernya; jangan menghitung ulang dengan asumsi yang tidak diketahui.
- Jika kunci `needs_review`, jangan memakai kunci itu untuk menyalahkan pengguna.
- Tulis rumus dan denominator yang dipakai.

Detail ada di [`references/EVIDENCE_AND_SCORING.md`](references/EVIDENCE_AND_SCORING.md).

## Gaya

- Seperti raport mentor: jujur, spesifik, tidak menghakimi.
- Gunakan bukti, bukan kesan.
- Jangan memberi label permanen tentang kemampuan pengguna.
- Jangan menjanjikan nilai ujian.
- Jangan menampilkan hidden chain-of-thought.
- Bahasa mengikuti pengguna; default bahasa Indonesia.
- Sesuaikan istilah dengan jenjang.

## Handoff

Hanya saran terlihat:

```text
@exam-prep-deepdive Dalami ulang topik ... karena ...
@exam-prep-questions Buat latihan ... dengan fokus ...
```

Jangan memanggil target handoff sendiri.
