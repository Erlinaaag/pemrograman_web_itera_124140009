# Dashboard Mahasiswa ITERA (Produktif & Organisasi)

Aplikasi web satu halaman untuk membantu mahasiswa ITERA mengelola jadwal kuliah, tugas, dan catatan harian. Dibuat dengan HTML, CSS, dan JavaScript ES6+ tanpa framework dan tanpa API key.

## Fitur

- **Jadwal Kuliah & Daftar Tugas (CRUD):** tambah, edit, hapus, tandai selesai, dan filter status (Semua / Belum selesai / Selesai), dilengkapi bar progres.
- **Cuaca kampus ITERA (Lampung Selatan):** suhu, kondisi, dan kecepatan angin dari Open-Meteo.
- **Kutipan motivasi:** kutipan acak di header dari DummyJSON, bisa diganti dengan tombol "Kutipan lain".
- **Catatan cepat:** simpan dan hapus catatan singkat.
- **Penyimpanan permanen:** tugas dan catatan disimpan di `localStorage`.
- **Data awal:** jika `localStorage` belum pernah diisi, 5 tugas awal diambil dari JSONPlaceholder.
- **UX:** indikator loading, notifikasi (toast), pesan error yang jelas jika API gagal, dan tampilan responsif.

## Pemetaan Fitur ES6+ (berkas `app.js`)

| Fitur ES6+ | Baris | Keterangan |
|---|---|---|
| `const` | 4, 5, 10, 18, 20 | Konstanta konfigurasi dan fungsi pembantu |
| `let` | 204 | `let percent` untuk persentase progres yang diubah nilainya |
| Tanpa `var` | seluruh berkas | Tidak ada `var` di `app.js` |
| Arrow function | 18, 20, 109, 123, 133, 138, 224, 233, 260 | Lebih dari 3 arrow function (contoh: `escapeHTML`, `makeId`, callback `map`/`filter`/event) |
| Template literal | 20, 90, 98–101, 182–193, 203, 207–209 | Render HTML dinamis untuk tugas, catatan, cuaca, dan kutipan |
| `async/await` | 56, 81–82, 86–89, 95–97, 106–108 | `init`, `fetchJSON`, `loadQuote`, `loadWeather`, `seedTasks` |
| `Promise.allSettled` | 63–65 | Memuat tiga API paralel tanpa saling memblokir |
| `class TaskItem` | 23–37 | Model data tugas dan catatan |
| `class DashboardApp` | 39–261 | State, DOM, `localStorage`, dan fetch API |
| Destructuring (parameter) | 25, 109, 233, 240, 253 | Mis. `constructor({ id, title, ... })`, `({ target })` |
| Destructuring (variabel) | 89, 97, 121, 146, 176, 201, 226, 234, 241, 254 | Objek bersarang pada baris 97 (`current_weather`) |
| Spread operator | 34, 110, 126, 164 | Salinan objek dan array saat memperbarui state, tanpa mutasi |
| Default parameter | 25 | `category = 'Tugas'`, `completed = false` |
| Nullish coalescing `??` | 58, 60, 100 | Nilai cadangan jika data kosong |
| Optional `catch` binding | 73, 91, 102, 114 | `catch { ... }` tanpa parameter |

> Nomor baris mengacu pada `app.js` versi yang dikumpulkan. Jika Anda mengubah kode, perbarui tabel ini.

## Cara Menjalankan

1. Ekstrak atau salin folder proyek.
2. Buka `index.html` langsung di browser (Chrome, Edge, atau Firefox), atau gunakan Live Server di VS Code (disarankan).
3. Pastikan perangkat terhubung ke internet agar cuaca, kutipan, dan data awal dapat dimuat.
4. Untuk mengulang data awal, buka DevTools (F12) → Application → Local Storage → hapus `itera_tasks_v1` dan `itera_notes_v1`, lalu muat ulang halaman.

## Struktur Folder

Ganti `NIM` dengan NIM Anda saat mengumpulkan (contoh: `pemrograman_web_itera_123140001`).

```
pemrograman_web_itera_[NIM]/
├── index.html
├── styles.css
├── app.js
└── README.md
```

## API yang Digunakan

| Fungsi | Endpoint |
|---|---|
| Cuaca | `https://api.open-meteo.com/v1/forecast?latitude=-5.36&longitude=105.31&current_weather=true` |
| Kutipan | `https://dummyjson.com/quotes/random` |
| Data awal | `https://jsonplaceholder.typicode.com/todos?_limit=5` |
