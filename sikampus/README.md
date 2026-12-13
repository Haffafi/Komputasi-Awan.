# SIKAMPUS

SIKAMPUS mengelola data mahasiswa, organisasi, kegiatan kampus, dan pendaftaran peserta. Backend menggunakan Flask, sedangkan frontend menggunakan HTML, CSS, dan JavaScript yang dijalankan melalui Vite.

## Menjalankan proyek di Windows

Siapkan Python dengan perintah `py` serta Node.js dan npm. Versi yang digunakan untuk pengujian adalah Python 3.15 dan Node.js 24. Buka dua jendela Command Prompt (CMD) di folder yang berisi README ini.

### 1. Siapkan backend di CMD pertama

```bat
cd backend
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
copy .env.example .env
notepad .env
```

Isi `ADMIN_PASSWORD` dengan kata sandi baru untuk akun uji. Pastikan nilainya tidak kosong. Email untuk masuk mengikuti `ADMIN_EMAIL`. Simpan file lalu jalankan perintah berikut di CMD yang sama.

```bat
python app.py
```

Biarkan terminal ini terbuka. Akses [daftar kegiatan](http://localhost:5000/api/events) untuk melihat respons JSON pada port bawaan. Alamat dasar Flask tanpa path API dapat menampilkan 404.

### 2. Siapkan frontend di CMD kedua

```bat
cd frontend
copy .env.example .env
npm ci
npm run dev
```

Buka URL **Local** yang ditampilkan Vite, biasanya [http://localhost:5173](http://localhost:5173). Masuk menggunakan email dan kata sandi yang diatur di `backend/.env`. Pastikan dashboard dan daftar kegiatan dapat dibuka.

### 3. Jalankan lagi setelah instalasi

Untuk menghentikan server, tekan Ctrl+C di masing-masing CMD. Saat membuka terminal baru, jalankan kembali `.venv\Scripts\activate.bat` dan `python app.py` di folder `backend`, lalu `npm run dev` di folder `frontend`. Pertahankan kedua file `.env` yang sudah diisi.

## Konfigurasi pengembangan

| File lokal | Variabel | Fungsi |
| --- | --- | --- |
| `backend/.env` | `APP_PORT` | Port server Flask, awalnya `5000` |
| `backend/.env` | `APP_DEBUG` | Mode debug untuk pengembangan lokal |
| `backend/.env` | `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Akun admin untuk pengujian |
| `frontend/.env` | `VITE_API_URL` | Alamat API, awalnya `http://localhost:5000/api` |

Untuk menguji perubahan konfigurasi, ubah `APP_PORT` menjadi `5001` dan `VITE_API_URL` menjadi `http://localhost:5001/api`. Mulai ulang kedua server dan masuk kembali tanpa mengubah kode aplikasi.

## Batas penggunaan

Proyek ini untuk demonstrasi lokal. Data dan sesi tersimpan di memori sehingga akan kembali ke kondisi awal ketika backend dimulai ulang. Aplikasi contoh masih membandingkan kata sandi dalam bentuk teks biasa. Gunakan kata sandi khusus pengujian dan simpan hanya di backend.

Sertakan kedua file `.env.example` saat membagikan proyek. Kecualikan `.env`, `.venv/`, `node_modules/`, `dist/`, dan `__pycache__/` dari Git dan ZIP.
