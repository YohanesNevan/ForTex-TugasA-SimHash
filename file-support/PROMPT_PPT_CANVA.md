# Prompt Detail untuk Claude + Plugin Canva (Pembuatan PPT Presentasi)

Salin seluruh teks di dalam kotak blok kode di bawah ini (`--- MULAI COPY ---` sampai `--- SELESAI COPY ---`) lalu tempel langsung ke Claude yang terhubung dengan plugin Canva.

> **Tips:** Isi bagian `[ISI NAMA & NIM ANGGOTA KELOMPOK]` di Slide 1 sebelum dikirim ke Claude, atau edit langsung di Canva setelah slide jadi.

---

```text
Tolong buatkan desain presentasi PowerPoint/Canva profesional sebanyak 12 slide (rasio 16:9) menggunakan plugin Canva dalam Bahasa Indonesia untuk presentasi purwarupa tugas kuliah berikut.

==================================================
1. KONTEKS & IDENTITAS PRESENTASI
==================================================
- Mata Kuliah   : Forensic Text (IT9443)
- Jenis Tugas   : Tugas Pemrograman Akhir — Pilihan Tugas A (Presentasi Purwarupa Pertemuan ke-15)
- Judul         : Deteksi Duplikat & Hampir Duplikat Dokumen dengan SimHash dan Hamming Distance
- Program       : simhash_dup.py (Python 3 murni, tanpa library eksternal)
- Dosen Pengampu: Dr. phil. Lucia D. Krisnawati
- Institusi     : Prodi Informatika, Fakultas Teknologi Informasi, Universitas Kristen Duta Wacana (UKDW)
- Kelompok      : [ISI NAMA & NIM ANGGOTA KELOMPOK]

==================================================
2. ARAHAN DESAIN VISUAL CANVA (WAJIB DIIKUTI)
==================================================
- Gaya Desain   : Modern Academic Tech, bersih, rapi, minimalis, mudah dibaca di proyektor kelas.
- Palet Warna   :
  * Background utama : Putih bersih (#FFFFFF) / Abu-abu sangat muda (#F8FAFC)
  * Warna Primer     : Hijau Emerald / Forest Green (#145A32) — selaras dengan identitas UKDW
  * Warna Sekunder   : Navy Slate (#1B4F72) untuk aksen teknis & kode
  * Warna Aksen      : Kuning Emas (#D4AC0D) untuk highlight angka penting / badge bonus
  * Kotak Highlight  : Biru/Hijau pastel lembut (#EBF5FB / #EAFAF1)
  * Teks Utama       : Abu gelap (#1E293B) — jangan hitam pekat agar nyaman di mata
- Tipografi     : Font sans-serif modern (Poppins / Montserrat untuk judul, Inter / Open Sans untuk isi, Roboto Mono / Consolas untuk potongan kode & perintah terminal).
- Aturan Layout :
  * DILARANG menaruh paragraf panjang / tembok teks. Gunakan bullet pendek (maksimal 1–2 baris per poin), kartu visual (cards), diagram alur dengan panah, tabel ringkas, dan badge angka besar (KPI highlight).
  * Sisakan whitespace lega di setiap slide.
  * Gunakan ikon/ilustrasi minimal yang relevan (dokumen, sidik jari/fingerprint, kaca pembesar, kode, grafik/matriks).

==================================================
3. RINCIAN KONTEN PER SLIDE (12 SLIDE)
==================================================

--- SLIDE 1: COVER / JUDUL ---
- Layout: Cover modern dengan aksen geometris hijau emerald & emas, ikon sidik jari dokumen.
- Judul Utama : Deteksi Duplikat & Hampir Duplikat Dokumen dengan SimHash & Hamming Distance
- Subjudul    : Purwarupa Tugas Pemrograman Akhir (Pilihan A) — Pertemuan ke-15
- Metadata    :
  * Mata Kuliah: Forensic Text (IT9443) | Dosen: Dr. phil. Lucia D. Krisnawati
  * Prodi Informatika — Fakultas Teknologi Informasi, UKDW
  * Disusun oleh: [ISI NAMA & NIM ANGGOTA KELOMPOK]

--- SLIDE 2: LATAR BELAKANG & MENGAPA SIMHASH? ---
- Layout: Perbandingan 2 kolom berdampingan (Kartu Kiri bertanda silang merah vs Kartu Kanan bertanda centang hijau).
- Judul: Mengapa Tidak Pakai Hash Biasa?
- Kolom Kiri — Hash Kriptografi Biasa (MD5 / SHA-256):
  * Sangat sensitif (avalanche effect): ganti 1 kata atau 1 koma -> hash berubah total 100%.
  * Hanya bisa mendeteksi duplikat persis (exact duplicate).
  * Gagal mendeteksi berita/dokumen yang diedit ringan (ganti sinonim / hapus kata).
- Kolom Kanan — SimHash (Locality-Preserving Hashing):
  * Mengubah setiap kalimat menjadi sidik jari (fingerprint) biner 64-bit.
  * Kalimat yang mirip menghasilkan fingerprint yang mirip (selisih bit sangat kecil).
  * Cepat, ringkas, dan efektif untuk mendeteksi duplikat maupun hampir duplikat (digunakan Google untuk web crawling).

--- SLIDE 3: WORKFLOW SISTEM END-TO-END ---
- Layout: Diagram alur horizontal/bertingkat (flowchart) 5 fase berwarna kontras dengan panah jelas dari kiri ke kanan / atas ke bawah.
- Judul: Workflow Sistem (Mengikuti 17 Langkah Tugas A)
- Alur 5 Fase:
  1. Preprocessing: Baca .txt -> Normalisasi (lowercase & rapikan spasi) -> Segmentasi kalimat + ID unik (D1-S1, D1-S2, ...).
  2. Ekstraksi Fitur: Tokenisasi (hapus tanda baca) -> Bentuk Shingle (default unigram, support bigram) -> Hitung bobot TF.
  3. Sidik Jari SimHash: Hash tiap kata dengan SHA-256 (potong 64-bit) -> Voting bobot ke Vektor V (64 dimensi) -> Fingerprint 64-bit.
  4. Perbandingan (2 Jalur): Hitung Matriks Jarak Hamming (XOR + popcount) & Optimasi Rotasi 2-bit -> Sortir Desimal -> Cek 3 Tetangga.
  5. Keputusan & Output: Evaluasi ambang <= 12 bit -> Hitung Bonus 5% (jarak <= 2 bit) -> Klasifikasi 4 label + Ekspor hasil_deteksi.csv.

--- SLIDE 4: INTI ALGORITMA SIMHASH & VALIDASI MANUAL 8-BIT (--demo) ---
- Layout: 2 kolom — Kiri menjelaskan mekanisme "Voting Kotak Suara" Vektor V; Kanan menampilkan hasil validasi contoh manual "Malam lebaran" (Slide 20).
- Judul: Inti SimHash: Voting Vektor V & Validasi 8-Bit (--demo)
- Kolom Kiri — Analogi Voting (64 Kotak Suara):
  * Siapkan Vektor V berisi b kotak bernilai 0.
  * Tiap kata voting sesuai bit hash-nya: Bit 1 -> tambah +tf | Bit 0 -> kurangi -tf.
  * Hasil akhir: V[i] > 0 -> bit 1 | V[i] <= 0 (nol/negatif) -> bit 0.
  * Kata mirip -> arah voting mayoritas sama -> sedikit bit yang berbalik.
- Kolom Kanan — Validasi "Malam lebaran" (8-bit, 8 unigram):
  * Perintah: python simhash_dup.py --demo
  * Vektor V    : [-10, 10, 0, -4, 0, -2, 2, 4]
  * Fingerprint : 01000011 (desimal 67) — V[2]=0 & V[4]=0 jadi bit 0.
  * Rotasi kiri 2-bit: 67 -> 13 -> 52 -> 208.

--- SLIDE 5: JARAK HAMMING & OPTIMASI ROTASI-SORTIR ---
- Layout: 2 kartu vertikal/horizontal dengan highlight angka dan alur singkat.
- Judul: Jarak Hamming & Optimasi Rotasi-Sortir
- Kartu Kiri — Jarak Hamming (XOR + Popcount):
  * Membandingkan 2 fingerprint 64-bit: bin(x ^ y).count("1").
  * Jarak 0 bit      : Kalimat identik.
  * Jarak 1–12 bit   : Hampir mirip (kemiripan bit >= 81,25%, sesuai standar Web Crawling 80–85%).
  * Jarak ~32 bit    : Tidak berhubungan (acak, ~50% bit berbeda).
- Kartu Kanan — Optimasi Rotasi + Sortir (Skalabilitas):
  * Brute force semua pasangan butuh O(n^2) — lambat untuk jutaan dokumen.
  * Solusi: Gabung fingerprint A & B -> Rotasi melingkar kiri 2-bit -> Sortir nilai desimal -> Cek 3 tetangga terdekat (32 putaran).
  * Rotasi melingkar TIDAK mengubah jarak Hamming, tetapi membuat pasangan mirip yang berbeda di bit kiri menjadi bersebelahan setelah disortir.

--- SLIDE 6: KORPUS UJI PURWARUPA (7 DOKUMEN .TXT) ---
- Layout: Tabel rapi / 4 grup kartu kategori korpus + kotak catatan kecil di bawah.
- Judul: Korpus Uji Purwarupa (Folder korpus/ — 7 Dokumen)
- Daftar Dokumen:
  * doc1_asli.txt (7 kal) — Berita bank sampah digital (acuan utama).
  * doc2_salinan_persis.txt (7 kal) — Copy-paste 100% identik dari doc1 (uji DUPLIKAT).
  * doc3_hampir_duplikat.txt (7 kal) — Ubah sinonim & hapus kata ringan ("untuk"->"bagi", "melalui"->"lewat", "dapat"->"bisa", hapus "hari"/"secara").
  * doc4_sebagian_dipakai.txt (7 kal) — 4 kalimat doc1 disalin & URUTAN DIACAK + 3 kalimat baru (uji SEBAGIAN MIRIP).
  * doc5_banjir_asli.txt (6 kal) & doc7_banjir_hampir_duplikat.txt (6 kal) — Topik banjir, doc7 ganti 2 sinonim ("wilayah"->"kawasan", "hingga"->"sampai").
  * doc6_belajar_pemrograman.txt (5 kal) — Topik belajar Python (uji BERBEDA).
- Kotak Catatan (Callout): Korpus saat ini adalah teks uji purwarupa untuk memvalidasi semua skenario. Untuk final UAS akan diganti >= 5 artikel berita asli dari web beserta daftar URL sumber.

--- SLIDE 7: ARSITEKTUR KODE PROGRAM (simhash_dup.py) ---
- Layout: 5 kartu modul bernomor (grid 2+3 atau 5 baris ikon kode) + badge "Python 3 Standard Library Only (0 Dependency)".
- Judul: Arsitektur Kode Program — simhash_dup.py
- 5 Modul Utama:
  1. Preprocessing (L39–72): normalisasi(), segmentasi_kalimat(), tokenisasi(), buat_shingle() (support unigram & bigram).
  2. Hashing Stabil (L78–89): hash_shingle() memakai SHA-256 potong 64-bit — deterministik & unik (bukan hash() Python yang acak tiap run).
  3. Inti SimHash (L95–115): simhash_dari_bobot() & fingerprint_kalimat() — hitung TF, voting Vektor V, bentuk fingerprint.
  4. Jarak & Optimasi (L133–180): hamming(), matriks_hamming(), rotasi_kiri(), kandidat_rotasi().
  5. Keputusan & CLI (L186–356): bandingkan() & main() — parameter fleksibel via CLI (--bits, --shingle, --threshold, --min-threshold, --detail, --demo) + ekspor CSV.

--- SLIDE 8: HASIL OUTPUT DETAIL 1 — HAMPIR DUPLIKAT (doc1 vs doc3) ---
- Layout: Kiri menampilkan tabel Matriks Jarak Hamming 7x7 yang di-highlight warna hijau pada diagonalnya; Kanan menampilkan 4 KPI badge hasil.
- Judul: Output Detail 1: Kasus HAMPIR DUPLIKAT (doc1 vs doc3)
- Perintah: python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --detail
- Matriks Jarak Hamming (Sorot Diagonal):
  * Diagonal (kalimat berpasangan S1..S7): 10, 7, 4, 0, 0, 8, 12 (semua <= 12 bit; S4 & S5 identik = 0).
  * Non-diagonal (kalimat berbeda): 17 sampai 37 bit — pemisahan sangat tegas!
- KPI & Ringkasan Kanan:
  * Kalimat Mirip (<= 12 bit) : 100,0% (A=7/7, B=7/7)
  * Cakupan Rotasi-Sortir     : 7 dari 7 (100%) tertangkap di putaran 0–1
  * [BONUS] Jarak <= 2 bit    : 28,6% (2 kalimat identik: S4 & S5)
  * [BONUS] Kemiripan Bit     : 90,8%
  * KESIMPULAN                : HAMPIR DUPLIKAT

--- SLIDE 9: HASIL OUTPUT DETAIL 2 — KASUS BERBEDA (doc6 vs doc7) ---
- Layout: 3 blok visual terstruktur (1. Contoh Vektor V -> Fingerprint, 2. Ringkasan Matriks & Rotasi-Sortir, 3. Penjelasan Angka 58,9%).
- Judul: Output Detail 2: Kasus BERBEDA (doc6 Pemrograman vs doc7 Banjir)
- Perintah: python simhash_dup.py korpus/doc6_belajar_pemrograman.txt korpus/doc7_banjir_hampir_duplikat.txt --detail
- Blok 1 — Proses Kalimat D1-S1:
  * 7 nilai awal Vektor V: [-2, 0, -2, 0, 2, 2, 2, ...]
  * Aturan (>0 -> 1, <=0 -> 0) -> 7 bit awal Fingerprint: 0000111... (desimal 1067442204344060064).
- Blok 2 — Matriks Hamming (5x6) & Rotasi-Sortir:
  * Seluruh jarak sel berada di 25–42 bit (contoh D1-S1 vs D2-S1 = 36 bit) -> jauh di atas ambang 12.
  * Pasangan mirip: (tidak ada).
  * Rotasi-Sortir (putaran 0–31): 0 dari 0 pasangan brute force (100% konsisten, tanpa false positive).
- Blok 3 — Ringkasan & Mengapa Kemiripan Bit 58,9%?
  * Kalimat Mirip: 0,0% | [BONUS] Jarak <= 2: 0,0% | KESIMPULAN: BERBEDA.
  * Catatan Cerdas: Angka 58,9% wajar untuk dokumen berbeda total, karena dua bit acak (0/1) secara probabilitas ~50% sama secara kebetulan, lalu rumus mengambil jarak minimum terhadap 5–6 kalimat lawan (rata-rata 26,3 bit beda).

--- SLIDE 10: REKAP 21 PASANGAN (hasil_deteksi.csv) & UJI PARAMETER ---
- Layout: Tabel hasil bersih dengan badge warna per kesimpulan + kotak kecil "Uji Sensitivitas Parameter" di bawah.
- Judul: Rekap Pengujian 21 Pasangan Korpus & Sensitivitas Ambang
- Aturan Label: Semua d=0 -> DUPLIKAT | >=80% -> HAMPIR DUPLIKAT | 40–79,9% -> SEBAGIAN MIRIP | <40% -> BERBEDA.
- Tabel Ringkasan Kunci:
  | Pasangan Dokumen | % Mirip (<=12) | Bonus (<=2) | Bit Rata2 | Kesimpulan |
  | doc1 vs doc2 (salinan persis) | 100,0% | 100,0% | 100,0% | DUPLIKAT (identik) |
  | doc1 vs doc3 (sinonim/hapus kata) | 100,0% | 28,6% | 90,8% | HAMPIR DUPLIKAT |
  | doc5 vs doc7 (banjir, 2 sinonim) | 100,0% | 66,7% | 96,9% | HAMPIR DUPLIKAT |
  | doc1 vs doc4 (4 kal diacak) | 57,1% | 57,1% | 84,5% | SEBAGIAN MIRIP |
  | doc1 vs doc5/6/7 & doc6 vs doc7 | 0,0% | 0,0% | 58,9–63,3% | BERBEDA |
- Highlight Box Bawah:
  * Tahan Urutan Acak: doc1 vs doc4 tetap terdeteksi tepat 4 kalimat meski urutan diacak.
  * Sensitivitas Ambang: Pada doc1 vs doc3, --threshold 12 = 100% (HAMPIR DUPLIKAT) -> jika diperketat ke --threshold 8 turun jadi 71,4% (SEBAGIAN MIRIP).

--- SLIDE 11: KETERBATASAN & RENCANA FINALISASI MENUJU UAS ---
- Layout: 2 kolom — Kiri (Evaluasi / Keterbatasan Purwarupa) & Kanan (Rencana Finalisasi UAS).
- Judul: Evaluasi Keterbatasan & Rencana Finalisasi
- Kolom Kiri — Keterbatasan Purwarupa Saat Ini:
  * Segmentasi kalimat berbasis tanda baca sederhana (. ! ?) — dapat terpecah pada singkatan seperti "dr." atau "No.".
  * Belum menerapkan stopword removal dan stemming (kata umum seperti "yang" dan "di" ikut dihitung).
  * Berbasis kemiripan token leksikal — parafrase total dengan kosakata berbeda total berada di ranah semantic embedding.
- Kolom Kanan — Rencana Finalisasi Menuju Pengumpulan UAS:
  * Mengganti korpus uji dengan minimal 5 artikel berita asli dari situs web (duplikat / hampir mirip) + dokumentasi URL sumber.
  * Melengkapi biodata (NIM & Nama anggota) di ReadMe.txt.
  * Mengarsipkan seluruh berkas .py, korpus, dan ReadMe.txt (.zip/.rar) sesuai panduan tugas.

--- SLIDE 12: PENUTUP & SESI LIVE DEMO ---
- Layout: Slide penutup elegan dengan warna background hijau emerald gelap, teks putih & aksen emas, plus kotak kecil perintah demo terminal.
- Judul: Terima Kasih — Sesi Live Demo & Tanya Jawab
- Subjudul: Siap mendemonstrasikan program secara langsung di terminal
- Perintah Demo Singkat (tampil rapi dalam kotak kode gelap):
  * python simhash_dup.py --demo
  * python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --detail
  * python simhash_dup.py korpus/doc6_belajar_pemrograman.txt korpus/doc7_banjir_hampir_duplikat.txt --detail
  * python simhash_dup.py

==================================================
INSTRUKSI TAMBAHAN UNTUK CLAUDE + CANVA
==================================================
1. Langsung buat desain presentasinya di Canva berdasarkan 12 slide di atas dengan tata letak visual yang bervariasi antar slide (jangan semua slide berupa bullet list monoton).
2. Pastikan teks tidak terpotong (overflow) dan ukuran font isi minimal 14–16pt agar jelas saat dipresentasikan.
3. Setelah desain dibuat di Canva, berikan tautan desainnya agar saya bisa meninjau dan mengunduhnya sebagai PPTX/PDF.
```
