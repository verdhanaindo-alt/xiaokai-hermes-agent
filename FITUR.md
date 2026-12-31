# Hermes Cloud • Panduan pemasangan

## Render Environment

Pertahankan ALLOWED_USER_ID, TELEGRAM_TOKEN, DATABASE_URL, LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, PUBLIC_URL, GITHUB_TOKEN, GITHUB_REPO, GITHUB_BRANCH, DEV_FILES, RENDER_API_KEY dan RENDER_SERVICE_ID yang sudah berfungsi. Jika DEV_HEALTH_URL kosong, aplikasi memakai alamat publik Render + /health. Jika sebelumnya salah, perbaiki atau hapus nilai yang salah. DATABASE_URL tetap menunjuk database memori Hermes. Gunakan akun database yang berhak membuat tabel dan mengatur RLS. Aplikasi tidak memerlukan reset.

- VISION_MODEL diisi ID model sesuai katalog gateway yang sama dengan LLM_BASE_URL dan LLM_API_KEY. Gateway harus menerima format Chat Completions dengan image_url berupa data URL base64. Tanpa model tersebut, percakapan biasa dan dokumen teks tetap berfungsi. Jangan mengasumsikan model teks mendukung gambar.
- Untuk membaca log aktifkan Monitoring Read di Render, ditambah Services Read dan Deploys Read. Deploys Write hanya untuk permintaan deploy manual. Hindari All. Analisis log mengambil maksimal 100 entri terkini dari satu layanan. Jika log build tak tersedia, kirim berkas .log.
- Untuk GitHub, pilih hanya repo yang dibutuhkan pada fine-grained token. Contents Read & Write dan Pull requests Read & Write untuk PR. Actions Read untuk melihat tes. Actions Write hanya jika mau memicu tes manual dari Telegram. Tes otomatis PR dan push tidak memerlukan token Hermes. Terapkan proteksi branch. Jangan berikan rahasia produksi ke CI.
- DEV_FILES berisi nama file dipisah koma, misalnya main.py. Maksimal enam file teks yang sudah ada, 150 KB per file dan 155.000 karakter total. Pilih sesedikit mungkin sesuai kapasitas model. Tidak dapat membuat berkas baru lewat edit AI.
- SUPABASE_READ_URL opsional untuk akses metadata memakai akun khusus baca. Tanpa variabel ini, repo utama memakai DATABASE_URL dalam transaksi hanya baca. Perintah Cek Supabase melihat hingga 60 nama tabel dan view, tanpa menjalankan SQL dari AI.

## Menambah target secara opsional

Target utama menggunakan variabel di atas. Untuk menambahkan repo lain, masukkan JSON satu baris ke HERMES_TARGETS di Render. Contoh berikut memakai nama ilustrasi yang perlu diganti.

```json
{"toko":{"repo":"pemilik/toko","branch":"main","files":["app.py","tests/test_app.py"],"service":"srv-xxxxxxxx","health":"https://contoh.onrender.com/health"}}
```

Jika repo hanya di GitHub, hilangkan service dan health. Alias memakai huruf kecil, angka, strip atau garis bawah. Branch sederhana tanpa garis miring. Pastikan token punya akses. Tambahkan SUPABASE_READ_URL_TOKO untuk metadata database toko. Database memori tetap sama. Ketik Daftar repo, Pilih repo toko, lalu Cek koneksi tools. Untuk kembali ketik Pilih repo utama. Proyek percakapan dan repo dipilih terpisah. Gunakan proyek berbeda untuk menjaga konteks terpisah. Skill dan preferensi bersifat global.

## Cara bekerja dari Telegram

1. Cek fitur, lalu Cek koneksi tools. Perintah Tools menampilkan pintasan. Contoh kalimat lain adalah “Bagaimana kondisi server kita?” dan “Apakah GitHub sudah terhubung?”. Model hanya memilih fungsi baca yang diizinkan. Hasil pilihan dapat bervariasi.
2. Kirim gambar JPEG, PNG atau WebP dengan caption “Baca error dan jelaskan penyebabnya”. Kirim dokumen PDF teks, DOCX, TXT, log, CSV, JSON, Markdown, kode sumber atau HTML. Setiap lampiran diproses terpisah. Maksimal 5 MB, 15 halaman awal PDF, 20.000 karakter per halaman, dan hingga 24.000 karakter teks gabungan. File PDF terenkripsi atau hasil pindai membutuhkan foto halaman.
3. Untuk memeriksa langsung, kirim “Analisis log Render”. Setelah ada diagnosis, kirim “Perbaiki bug tadi”. Perintah memakai hasil analisis terakhir di target dan proyek yang sama selama 24 jam. Cek dahulu apakah diagnosis relevan. Alternatif “Kembangkan proyek: perbaiki validasi masukan pada app.py”.
4. Tinjau seluruh diff dan nama repo. Bot memeriksa sintaks Python tanpa menjalankan program. Balas frasa Buat PR disertai kode yang ditampilkan dalam 15 menit. Batal untuk menolak. Hermes membuat branch dan pull request. Tidak ada merge otomatis. Cek CI menunjukkan lima run terbaru. Cocokkan commit di GitHub. Untuk tes manual, workflow hermes-ci.yml harus tersedia di branch default dan mendukung workflow_dispatch. Kirim Jalankan pengujian otomatis lalu Uji beserta kode. Tes manual menggunakan branch target, bukan branch PR. Workflow paket ini ditujukan untuk repo Hermes.
5. Setelah review dan merge, gunakan auto-deploy atau matikan Auto-Deploy lalu kirim Deploy ke Render. Verifikasi layanan, SHA dan konfirmasi dengan kode. Ini men-deploy HEAD branch target, bukan PR yang belum di-merge. Bot tidak mensyaratkan CI hijau. Pantau dengan Cek Render dan Cek kesehatan aplikasi. Periksa Lihat aktivitas pengembangan bila proses gagal sebagian.

## Privasi dan batas operasi

Foto dikirim ke gateway AI. Teks dokumen, cuplikan log, pertanyaan dan file DEV_FILES yang dipilih untuk perubahan kode juga dapat dikirim ke gateway. Penyaringan rahasia teks tidak sempurna dan gambar tidak disensor otomatis. Tutupi data sensitif sebelum mengirim. Hasil analisis dan pertanyaan disimpan dalam riwayat proyek Supabase. File asli tidak disimpan oleh aplikasi. Delapan percakapan terakhir dipakai sebagai konteks dengan pemotongan teks. Pesan bisa tertunda saat Render Free tidur. Tugas latar belakang dapat terputus saat restart. Periksa GitHub dan Render sebelum mengulangi tindakan.
