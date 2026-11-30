# KlinikCare — Sistem Informasi Manajemen Klinik

Starter aplikasi web responsif berbasis Flask + PostgreSQL dengan desain Teal & Navy.

## Yang sudah tersedia
- Public landing page.
- Registrasi pasien menggunakan email dan password.
- Login/logout dengan password hash.
- Role dasar: admin, dokter, perawat, resepsionis, kasir, pasien.
- Admin membuat akun staf dan menetapkan role (dokter/perawat/resepsionis/kasir).
- Dashboard ringkasan.
- Manajemen dasar obat dan stok.
- Portal pasien untuk melihat nomor RM dan mengajukan kunjungan.
- Endpoint AI Assistant menggunakan Google Gemini API.
- CSRF protection, session cookie flags, dan pembatasan akses role dasar.
- Layout responsif untuk desktop, tablet, dan smartphone.

## Pembaruan terbaru (UI + Toko Obat)
- **Logout untuk semua role** — tombol *Keluar* ada di sidebar & menu profil (staf) dan di menu profil/menu mobile (pasien & publik). Logout memakai POST + CSRF.
- **UI baru** — landing page bergaya marketplace kesehatan, dashboard staf dengan sidebar navy, kartu statistik, grafik 7 hari, stok menipis, dan aktivitas terbaru.
- **Banner otomatis geser** (autoplay, tombol prev/next, titik navigasi, swipe di HP, pause saat hover). Isi banner (info kesehatan/promo) dikelola admin di menu *Banner & Konten*.
- **Artikel kesehatan** (`/artikel`) dan kalkulator BMI di beranda.
- **Toko Obat** (`/obat`) — katalog dummy (Paracetamol, Ibuprofen, Vitamin C, dst), pencarian, filter kategori, dan halaman detail (indikasi, dosis, efek samping, peringatan). Bisa dilihat semua orang/role.
- **Keranjang → Checkout → Pembayaran → Pesanan** untuk semua pengguna yang login. Obat berstatus *resep dokter* tidak bisa dibeli bebas.
- **Pembayaran masih SIMULASI** (`PAYMENT_MODE=simulation`): tombol "Simulasikan Pembayaran Berhasil". Untuk produksi, set `PAYMENT_MODE=gateway`, lalu sambungkan Midtrans/Xendit lewat webhook yang memverifikasi signature dan mengubah status pesanan (lihat `shop.order_pay`).
- Kasir/Admin mengelola pesanan di *Pesanan Obat*; Perawat/Admin mengelola harga, stok, dan info obat di *Farmasi & Stok*.
- Stok dikunci saat pesanan dibuat dan dikembalikan bila dibatalkan / kedaluwarsa (24 jam).

### Upgrade dari versi sebelumnya
Tabel `medicines` otomatis ditambah kolom baru saat aplikasi start (tanpa menghapus data). Tabel baru (`banners`, `articles`, `orders`, `order_items`) dibuat otomatis. Data dummy dibuat sekali; matikan dengan `SEED_DEMO_DATA=false`.

## Prasyarat
- Python 3.11+
- PostgreSQL 14+
- pip dan virtual environment

## Menjalankan secara lokal (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Buat database PostgreSQL:

```sql
CREATE DATABASE klinikcare;
```

Edit `.env` dan sesuaikan `DATABASE_URL`, `SECRET_KEY`, serta `GEMINI_API_KEY`.
Jangan pernah memasukkan API key ke JavaScript atau mengunggah file `.env` ke GitHub.

Jalankan:

```powershell
python run.py
```

Buka http://127.0.0.1:5000

## Membuat akun admin pertama

Pendaftaran publik hanya membuat akun pasien. Buat admin pertama melalui Flask shell:

```powershell
flask --app run.py shell
```

Kemudian:

```python
from app import db
from app.models import User, Role
admin = User(name="Administrator", email="admin@klinikcare.local")
admin.set_password("GantiPasswordKuat!123")
admin.roles.append(Role.query.filter_by(name="admin").first())
db.session.add(admin)
db.session.commit()
```

Keluar dari shell, lalu login menggunakan akun tersebut. Segera ganti email/password contoh dengan kredensial yang aman.

## Catatan OAuth Google, Apple, Facebook

Tombol dan alur OAuth belum diaktifkan karena memerlukan konfigurasi aplikasi developer masing-masing provider, callback URL HTTPS, validasi state/nonce, serta kebijakan penautan akun. Jangan menganggap kolom kredensial `.env.example` sudah membuat OAuth berfungsi. Implementasikan dengan Authlib atau SDK resmi sebelum production.

## Catatan AI

AI route `/ai/chat` hanya tersedia bagi pengguna yang sudah login. Masukkan `GEMINI_API_KEY` di backend `.env` atau Environment Variables hosting. AI dibuat untuk informasi umum dan edukasi, bukan diagnosis atau resep. Tambahkan rate limiting, logging yang meminimalkan data, dan kebijakan retensi sebelum production.

## Penting sebelum digunakan klinik sungguhan

Ini adalah fondasi implementasi awal, bukan sistem rekam medis siap produksi. Sebelum menangani pasien nyata, wajib lengkapi:
- Verifikasi email dan reset password.
- OAuth yang benar-benar tervalidasi.
- Migrasi database (Alembic/Flask-Migrate), backup dan restore.
- MFA untuk staf, rate limiting, lockout, audit log yang tidak mudah diubah.
- Otorisasi granular per pasien/kunjungan, bukan hanya role.
- Enkripsi data sensitif, HTTPS, manajemen secret, dan pengujian keamanan.
- Persetujuan pasien, kebijakan privasi, retensi dan akses rekam medis.
- Alur klinis yang ditinjau tenaga kesehatan, validasi resep, stok, tagihan, dan rekonsiliasi.
- Kepatuhan terhadap peraturan perlindungan data pribadi, rekam medis, dan ketentuan fasilitas pelayanan kesehatan Indonesia.

Jangan gunakan data pasien asli pada tahap pengembangan. Gunakan data dummy.


## Deploy ke Vercel

Project menyediakan `index.py` pada root sebagai WSGI entrypoint Flask untuk Vercel. Modul route `app/main.py` dipindahkan menjadi `app/main_routes.py` agar tidak terdeteksi keliru sebagai entrypoint.

1. Push isi folder project ini ke repository Git (jangan sertakan `.env` atau `.venv`).
2. Import repository ke Vercel.
3. Atur Root Directory ke folder yang berisi `index.py` dan `requirements.txt`.
4. Tambahkan Environment Variables berikut di Vercel:
   - `SECRET_KEY`: string acak panjang.
   - `DATABASE_URL`: URL PostgreSQL managed eksternal dengan SSL.
   - `GEMINI_API_KEY`: API key baru dari Google AI Studio.
   - `GEMINI_MODEL`: `gemini-2.5-flash`.
   - `COOKIE_SECURE`: `true`.
   - `PAYMENT_MODE`: `simulation`.
   - `SEED_DEMO_DATA`: `false` setelah data demo awal dibuat/ditinjau.
5. Redeploy project.

**Penting untuk Vercel:** jangan memakai `localhost` sebagai `DATABASE_URL`. Vercel tidak menjalankan PostgreSQL di dalam function. Gunakan PostgreSQL managed eksternal (misalnya Neon, Supabase, atau provider PostgreSQL lain) dengan koneksi SSL. Aplikasi menjalankan `db.create_all()` dan seed saat startup, sehingga database harus dapat dijangkau.
