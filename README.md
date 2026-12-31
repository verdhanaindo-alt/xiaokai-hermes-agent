# Xiaokai • Hermes Agent dari NousResearch

Paket ini mengimpor AIAgent langsung dari [sumber resmi](https://github.com/NousResearch/hermes-agent/releases/tag/v1.1.2). Identitas tag dipatok untuk pengulangan pengujian. build.sh mengambil arsip sumber, memeriksa SHA-256 dan memasang sumber secara editable. Jangan menjalankan pip install hermes-agent sebagai pengganti. Nomor metadata Python di arsip rilis ini berbeda dari nama tag. Verifikasi memakai tag GitHub, checksum dan uji_mesin.py.

## Coba tanpa mengganggu bot Live

1. Ekstrak ZIP. Di GitHub buat repo privat baru untuk uji. Unggah **isi** ZIP ke root repo. Jangan timpa main.py bot yang sudah Live. File utama untuk Render adalah main.py, engine.py, build.sh, requirements.txt dan uji_mesin.py. Sertakan juga render.yaml. Untuk CI, masukkan cek.py dan .github/workflows/hermes-ci.yml. GitHub web bisa melewatkan berkas bertitik. Gunakan Add file → Create new file untuk menulis path tersebut jika diperlukan.
2. Di Render pilih New → Blueprint, hubungkan repo uji dan pilih render.yaml. Periksa rencana sebelum membuat layanan baru. Jika free tidak tersedia, jangan memilih paket berbayar tanpa mempertimbangkan biayanya. Mode preview tidak memerlukan token atau Supabase. Setiap sinkronisasi Blueprint dapat mengembalikan XIAOKAI_MODE ke preview.
3. Alternatif konfigurasi manual melalui New → Web Service, Python 3. Gunakan PYTHON_VERSION=3.14.10 dan XIAOKAI_MODE=preview. Build Command dan Start Command ada di bawah. Health Check Path /health. Gunakan hanya satu instance dan satu worker.

Build Command

    bash build.sh && python uji_mesin.py

Start Command

    python -m uvicorn main:app --host 0.0.0.0 --port $PORT --workers 1

4. Di log build cari PASS NousResearch/hermes-agent@v1.1.2. Buka /health. Pastikan engine memuat NousResearch/hermes-agent@v1.1.2 dan mode preview. Pada tahap ini webhook mengembalikan 503 dengan sengaja. Belum ada pengujian gateway atau akun nyata. Jika server gagal menghubungi localhost saat build, cek log sebelum mengubah konfigurasi.
5. Render Free bisa tidur, memiliki memori terbatas dan tidak menyimpan disk lokal secara permanen. Arsip instalasi sekitar 117 MB. Build dan awal pemrosesan bisa lama. Tes lokal belum membuktikan kapasitas Render Free untuk seluruh beban. Pantau memori dan kejadian restart.

## Uji Telegram terpisah

Gunakan bot uji dari BotFather, akun Telegram Anda dan database PostgreSQL uji kosong. Jangan memakai token bot produksi atau bot lokal. Satu token hanya bisa menunjuk satu webhook. DATABASE_URL produksi dapat mencampur data percobaan dengan data lama.

Isi variabel berikut di Render, tanpa tanda kutip. Simpan rahasia di Environment saja.

- TELEGRAM_TOKEN untuk bot uji
- ALLOWED_USER_ID berupa ID angka akun Telegram pemilik
- DATABASE_URL berupa URI PostgreSQL Supabase Session Pooler dengan TLS dan password yang di-URL-encode
- LLM_BASE_URL berupa URL HTTPS gateway kompatibel OpenAI sampai /v1
- LLM_API_KEY berupa kunci gateway
- LLM_MODEL berupa ID model yang benar-benar mendukung Chat Completions, streaming SSE, tool calling dan konteks minimal 64.000 token
- XIAOKAI_MODE diubah menjadi telegram setelah variabel di atas siap. Render mengisi RENDER_EXTERNAL_URL secara otomatis. Jika tidak tersedia, berikan PUBLIC_URL milik layanan uji.

Pilih Save and Deploy. Jika memakai Blueprint, ubah mode pada blueprint repo uji juga sebelum sinkronisasi berikutnya. Periksa /health menampilkan telegram. Kirim satu per satu.

    Cek mesin
    Hai Hermes, saya ingin brainstorming proyek baru. Ajukan satu pertanyaan.
    Sebutkan dua ide berdasarkan pembicaraan tadi.

Cek mesin memeriksa identitas integrasi saja. Pertanyaan kedua menguji model sungguhan dan memerlukan kuota. Jika gagal, periksa kapabilitas gateway dan model. Tidak ada pengalihan diam-diam ke mesin lain. Jangan mengirim kredensial melalui chat.

## Arsitektur dan batasan

- Mesin resmi menjalankan percakapan, arahan, draf dan audit melalui run_conversation. Tahapan tugas menggunakan beberapa panggilan, dengan maksimum lima iterasi per tahap. Orkestrasi tugas tetap milik aplikasi Xiaokai.
- FastAPI menangani Telegram, proyek, Supabase, lampiran dan perintah pengembangan. Berkas FITUR.md menjelaskan izin opsional. Untuk repo uji, arahkan GITHUB_REPO dan RENDER_SERVICE_ID ke layanan uji. Batasi DEV_FILES. Sumber yang dipilih dapat dikirim ke model.
- Alat yang didaftarkan ke AIAgent hanya xiaokai_read untuk status baca. Terminal, browser, alat tulis bawaan dan pembelajaran latar Hermes tidak diaktifkan. Pembuatan PR dan deploy tetap memerlukan persetujuan melalui kode aplikasi. Sub-agent lokal Anda terpisah.
- Profil lokal sementara. Memori jangka panjang, preferensi, percakapan dan instruksi skill tetap dikelola di Supabase. Tidak ada migrasi otomatis ke format skill bawaan. Kode khusus juga menangani pemrosesan gambar, ekstraksi dokumen dan pembuatan diff melalui API yang ada.
- Sebelum memindahkan bot utama, cadangkan database, catat commit dan pengaturan lama, uji di layanan baru lalu matikan proses lama yang mendaftarkan webhook. Jalankan hanya satu layanan dengan token utama. Untuk kembali, hentikan layanan baru dan restart layanan lama agar webhook kembali terdaftar. Paket ini tidak melakukan perpindahan tersebut.
