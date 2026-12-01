# Tipe soal dan metadata

## Metadata wajib per soal

```yaml
id: q1
question_type: single_choice | multi_select | short_answer | numerical | essay
answer_count: 1
prompt: "..."
options: []
correct_options: []
correct_answers: []
numeric_value: null
unit: null
tolerance: null
weight: 1
weight_label: light | medium | hard | heavy_hot
difficulty: light | medium | hard | heavy_hot | unknown
hot: false
weight_origin: model_random | user_source | model_assigned | platform_default
scoring_mode: exact_combination | partial_credit | manual_review | platform_defined
level: SD | SMP | SMA | SMK | Kuliah | unknown
subject: "..."
kisi_kisi_ref: null
source_ref: null
origin: user_source | derived_from_source | model_generated | mixed
answer_status: known_from_source | derived_from_source | model_inferred | needs_review
explanation: "..."
rubric: []
original_index: 0
order_index: 0
```

Gunakan `null`/`unknown` jika tidak ada, bukan nilai karangan.

## `single_choice`

- Tepat satu `correct_options`.
- `answer_count: 1`.
- Label ke pengguna: **Pilihan ganda — 1 jawaban benar**.
- Google Form: **Pilihan ganda**.
- Moodle: satu `=` dan sisanya `~`.
- Jangan memberi dua kunci atau kunci yang bergantung pada pembacaan ambigu.

## `multi_select`

- Minimal dua `correct_options` yang benar-benar valid.
- `answer_count` = jumlah kunci yang diketahui atau `2+`.
- Prompt wajib: **Pilih semua yang benar**.
- Label ke pengguna: **Pilihan lebih dari satu / checkbox / multi-answer**.
- Google Form: **Kotak centang**.
- Moodle: **multiple answers**, GIFT tanpa `=`, gunakan `~%n%`.
- Scoring harus eksplisit: exact combination atau partial credit.
- Cantumkan semua opsi salah dan benar; jangan menyembunyikan opsi.

## `short_answer`

- `answer_type: text`.
- `correct_answers` berisi jawaban kanonis dan variasi ejaan yang benar-benar diterima.
- Jangan menambahkan sinonim yang mengubah makna.
- Google Form: **Isian singkat**.
- Moodle: satu atau lebih `=`, tanpa `~` pada blok jawaban.

## `numerical`

- `answer_type: numeric`.
- Isi `numeric_value`, `unit`, `tolerance`, dan aturan pembulatan.
- Toleransi default `0` hanya jika soal memang exact; sebutkan.
- Jangan mengarang satuan atau ketelitian.
- Google Form: **Isian singkat** + validasi numerik.
- Moodle: `{#nilai:toleransi}`.
- Server web melakukan parsing angka dan toleransi; satuan ditampilkan terpisah.

## `essay`

- `answer_type: essay`.
- Sertakan cakupan, batas waktu/panjang bila relevan, elemen wajib, dan rubrik.
- `answer_status` boleh `needs_review`.
- Jangan menyatakan essay dinilai otomatis sempurna.
- Google Form: **Paragraf** + rubrik manual.
- Moodle: `{}` + rubrik dan review manual.
- Server web menandai `needs_review`.

## Campuran

Pengguna dapat meminta campuran. Pertahankan jumlah dan tipe yang diminta. Jika jumlah tidak dapat dipenuhi tanpa mengarang, katakan batasannya dan tawarkan opsi; jangan diam-diam mengganti tipe.

## Kesalahan yang dilarang

- `multi_select` dengan satu kunci.
- `single_choice` dengan dua kunci.
- Essay yang diberi skor otomatis tanpa rubrik.
- Kunci yang tidak dapat ditelusuri ke sumber.
- Soal yang memuat dua pertanyaan sekaligus.
- Opsi "semua benar" yang membuat kunci lain tidak bermakna.
