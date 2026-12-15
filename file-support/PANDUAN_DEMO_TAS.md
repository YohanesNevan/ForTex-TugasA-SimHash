# Panduan Lengkap Live Demo & Tanya Jawab TAS — Tugas A (SimHash)

**Mata Kuliah:** Forensic Text (IT9443) — Prodi Informatika, FTI UKDW  
**Dosen Pengampu:** Dr. phil. Lucia D. Krisnawati  
**Kelompok:**
- Efrant Emmanuel Gunawan (`71230973`)
- Yohanes Nevan Adventus Wibawa (`71230989`)

**Aplikasi:** Antarmuka Web Flask (`app.py` + `templates/index.html`) & Core Engine (`simhash_dup.py`)  
**Korpus:** 7 Artikel Berita Web Asli di `korpus/` (sumber lengkap di `SUMBER_KORPUS.md`)  
**Estimasi Durasi Demo:** 5–7 menit

---

## 1. Checklist Persiapan 1 Menit Sebelum Maju

- [ ] Buka terminal di folder `d:\MataKuliah\ForText\TugasA_SimHash`.
- [ ] Jalankan server Flask:
  ```powershell
  python app.py
  ```
- [ ] Buka browser dan akses: `http://127.0.0.1:5000` (pastikan tampil bersih, zoom 100%–110% agar jelas di layar proyektor).
- [ ] Siapkan File Explorer mengarah ke folder `korpus/` (memudahkan saat memilih file untuk demo **Upload 2 Dokumen**).
- [ ] Buka file `SUMBER_KORPUS.md` di tab editor lain (jaga-jaga jika dosen meminta bukti URL sumber 7 artikel berita web).
- [ ] Siapkan satu terminal tambahan (opsional) jika dosen meminta demonstrasi mode CLI atau `--demo`.

---

## 2. Ringkasan Fitur Aplikasi Web Flask (Agar Paham Sebelum Klik)

Sebelum memulai demo, pahami 4 bagian utama di halaman `http://127.0.0.1:5000`:

1. **Tiga Mode Input Dokumen:**
   - **Upload 2 Dokumen (A vs B):** mengunggah 2 file `.txt` langsung dari komputer (klik atau *drag-and-drop*).
   - **Upload Banyak Dokumen (Batch):** mengunggah ≥ 2 file `.txt` sekaligus, lalu sistem otomatis membandingkan semua kombinasi pasangannya.
   - **Pilih dari Folder `korpus/`:** memilih file yang sudah ada di folder `korpus/`, dilengkapi tombol **Pilih Semua (7)** dan **4 tombol Preset** untuk uji cepat.
2. **Pengaturan Parameter (Opsional — Default Siap Pakai):**
   - `Jumlah Iterasi Rotasi = 3` *(revisi dari masukan sebelumnya bahwa 32 iterasi terlalu banyak; default geser 0, 2, 4 bit)*.
   - `Geser Bit per Iterasi = 2 bit` (rotasi kiri melingkar).
   - `Panjang Fingerprint (b) = 64 bit` (bisa diubah ke 32 / 16 bit).
   - `Ukuran Shingle = 1 — Unigram` (bisa diubah ke `2 — Bigram`).
   - `Ambang Kalimat Mirip = 12 bit` (~81,25% kemiripan bit).
   - `Ambang Jarak Minimal = 2 bit` (untuk persentase kalimat nyaris identik).
   - `Ambang Hampir Duplikat = 0.8` (80% kalimat mirip).
   - `Jumlah Tetangga (Window) = 3`.
3. **Kartu Hasil Langsung & Ekspor CSV:**
   - Hasil muncul langsung tanpa reload halaman: badge kesimpulan (`DUPLIKAT`, `HAMPIR DUPLIKAT`, `SEBAGIAN MIRIP`, `BERBEDA`), persentase kalimat mirip, persentase **Jarak Minimal (≤ 2 bit)**, **Kemiripan Bit Rata-rata**, cakupan **3 iterasi**, serta tombol **Unduh Rekap CSV**.
4. **Modal "Lihat Detail & Proses Iterasi →" (4 Tab):**
   - **Tab 1 — Proses Iterasi & Sortir:** rekap 3 iterasi, pasangan baru di tiap iterasi, serta tabel lengkap urutan setelah sortir (*Indeks Baru, ID Kalimat, Asal Dok A/B, Fingerprint Biner Rotasi, Nilai Desimal Baru Terurut, Jarak ke Baris Atas*).
   - **Tab 2 — Matriks Hamming & Pasangan:** matriks jarak `A × B` berwarna (`0` hijau tua, `≤ 12` hijau muda) + tabel teks kalimat A ↔ teks kalimat B yang cocok.
   - **Tab 3 — Preprocessing, Vektor `V`, & Fingerprint:** teks ternormalisasi, daftar token, bobot `tf`, isi Vektor `V` 64 dimensi, dan fingerprint biner/desimal per kalimat.
   - **Tab 4 — Rumus Keputusan & Metrik Kemiripan:** rumus nyata lengkap dengan angka pasangan tersebut beserta penjelasan alasan klasifikasinya.

---

## 3. Langkah-Langkah Live Demo (Urutan Klik + Naskah Penjelasan)

### Langkah 1 — Perkenalan Antarmuka & Parameter Default (±30 detik)

**Aksi di layar:**
1. Tunjukkan halaman utama `http://127.0.0.1:5000`.
2. Arahkan kursor ke 3 tab input (*Upload 2 Dokumen*, *Upload Banyak*, *Pilih dari Folder `korpus/`*).
3. Klik **"Pengaturan Parameter SimHash & Iterasi"** sebentar untuk menunjukkan isi parameternya, lalu tutup kembali.

**Penjelasan siap ucap:**
> *"Selamat pagi/siang Ibu Lucia. Ini adalah antarmuka web berbasis Flask yang kami bangun di atas program `simhash_dup.py`. Pengguna bisa langsung mengunggah 2 file `.txt`, mengunggah banyak file sekaligus secara batch, atau memilih langsung dari korpus berita web yang sudah kami kumpulkan.*
>
> *Sesuai masukan Ibu pada pertemuan sebelumnya, jumlah iterasi rotasi sudah kami ringkas menjadi **3 iterasi** secara default, dengan panjang sidik jari 64 bit, unigram, dan ambang 12 bit. Seluruh parameter ini juga bisa diubah langsung dari menu Pengaturan tanpa menyentuh kode."*

---

### Langkah 2 — Demo Upload 2 Dokumen: Kasus HAMPIR DUPLIKAT (±2 menit)

**Aksi di layar:**
1. Pastikan sedang di tab **Upload 2 Dokumen (A vs B)**.
2. Klik kotak **Unggah Dokumen A** → pilih `korpus/berita1_bumn_antara.txt`.
3. Klik kotak **Unggah Dokumen B** → pilih `korpus/berita2_bumn_dinamikasultra.txt`.
4. Klik tombol **"Bandingkan Dokumen"**.

**Penjelasan pada kartu hasil:**
> *"Di sini kami mengunggah 2 artikel berita asli tentang rencana perampingan BUMN menjadi 70 perusahaan dari **ANTARA News** dan **Dinamika Sultra**. Hasilnya langsung muncul:*
> - *Persentase kalimat mirip: **100,0% (19 dari 19 kalimat)**.*
> - *Jarak Minimal (≤ 2 bit): **94,7%** dan Kemiripan Bit Rata-rata: **99,7%**.*
> - *Kesimpulan: **HAMPIR DUPLIKAT**.*
>
> *Menariknya, kenapa bukan Duplikat (identik)? Karena 18 dari 19 kalimatnya memang identik (jarak Hamming 0 bit), namun kalimat pertamanya berbeda pada bagian dateline media (`Jakarta (ANTARA)` vs `DINAMIKA SULTRA.COM, JAKARTA`). Jadi program menangkap perbedaan kecil itu dengan sangat akurat."*

**Aksi lanjut — Buka Modal Detail (Klik "Lihat Detail & Proses Iterasi →"):**

1. **Tab 1 — Proses Iterasi & Sortir *(bagian paling penting — jelaskan paling tenang dan jelas)*:**
   > *"Saat tombol Detail diklik, yang pertama tampil adalah **Proses 3 Iterasi Rotasi & Sortir**:*
   > - ***Iterasi 1 (geser 0 bit):** kondisi awal, semua fingerprint kalimat A dan B digabung, disortir dari nilai desimal terkecil ke terbesar, lalu dicek 3 tetangga terdekatnya.*
   > - ***Iterasi 2 (geser 2 bit ke kiri melingkar):** nilai desimal diperbarui dan disortir ulang.*
   > - ***Iterasi 3 (geser 4 bit ke kiri melingkar):** nilai desimal diperbarui lagi dan disortir ulang.*
   >
   > *Di setiap iterasi kita bisa melihat tabel **Indeks Baru**, **Fingerprint hasil rotasi**, **Nilai Desimal Baru yang sudah terurut**, dan **Jarak ke Baris Atas**. Baris berwarna hijau menunjukkan pasangan kalimat mirip dari dua dokumen berbeda yang berhasil bersebelahan dan terdeteksi. Rotasi melingkar tidak mengubah jarak Hamming, tetapi mendekatkan pasangan mirip saat disortir."*

2. **Tab 2 — Matriks Hamming & Pasangan:**
   > *"Pada tab kedua terlihat **Matriks Jarak Hamming** hasil operasi XOR. Sel hijau tua bernilai **0** (kalimat identik), dan di bawah matriks langsung ditampilkan daftar pasangan teks kalimat Dokumen A vs Dokumen B beserta jarak bit-nya."*

3. **Tab 3 — Preprocessing, Vektor `V`, & Fingerprint:**
   > *"Di tab ketiga terlihat proses pembentukan sidik jari setiap kalimat secara transparan: teks hasil normalisasi huruf kecil, daftar token, bobot `tf`, isi **Vektor V** 64 dimensi, serta fingerprint biner dan desimalnya—di mana `V[i] > 0` menjadi bit `1`, sedangkan `V[i] ≤ 0` (negatif dan nol) menjadi bit `0`."*

4. **Tab 4 — Rumus Keputusan & Metrik Kemiripan:**
   > *"Terakhir di tab keempat ditampilkan rumus perhitungan nyata untuk persentase kalimat mirip, persentase fingerprint jarak sangat minimal (`≤ 2` bit), kemiripan bit rata-rata, serta alasan klasifikasinya."*

---

### Langkah 3 — Demo Kasus SEBAGIAN MIRIP (±1 menit)

**Aksi di layar:**
1. Tutup modal detail (klik tombol `×` atau tekan `Esc`).
2. Pindah ke tab **Pilih dari Folder `korpus/`**.
3. Klik tombol **"Preset: BUMN ANTARA vs MetroTV"** → klik **"Bandingkan Dokumen"**.

**Penjelasan siap ucap:**
> *"Sekarang kita uji kasus berita yang sama tetapi ditulis ulang oleh redaksi berbeda, yaitu **ANTARA News** melawan **MetroTV News**.*
> *Hasilnya **68,4% kalimat mirip (13/19)**, jarak minimal (`≤ 2` bit) **36,8%**, dan kemiripan bit **85,2%**, sehingga diklasifikasikan **SEBAGIAN MIRIP**.*
> *Hal ini sesuai dengan fakta teksnya: MetroTV mengambil kutipan langsung Presiden yang sama persis, sementara sebagian besar kalimat narasinya diparafrase."*

---

### Langkah 4 — Demo Mode Batch Semua 7 Berita Web (21 Pasangan) + Unduh CSV (±1,5 menit)

**Aksi di layar:**
1. Di tab **Pilih dari Folder `korpus/`**, klik **"Pilih Semua (7)"**.
2. Klik **"Bandingkan Dokumen"**.
3. Scroll perlahan menunjukkan variasi hasil dari **21 pasangan**.
4. Klik tombol **"Unduh Rekap CSV"** di kanan atas bagian hasil.

**Penjelasan siap ucap:**
> *"Sekarang kita bandingkan seluruh **7 artikel berita web asli** sekaligus—terdiri dari 3 berita BUMN (ANTARA, Dinamika Sultra, MetroTV), 2 berita evakuasi helikopter TNI AD di Rancabali (ANTARA dan NTVNews), serta 2 berita pembanding berbeda topik (Piala AFF Futsal Putri dari CNN Indonesia dan Samsung Galaxy Z Fold9 dari ANTARA).*
>
> *Dari **21 pasangan** yang terbentuk:*
> - *Grup BUMN: ANTARA vs Dinamika Sultra terdeteksi **HAMPIR DUPLIKAT (100%)**, sedangkan vs MetroTV terdeteksi **SEBAGIAN MIRIP (68,4%)**.*
> - *Grup Helikopter: ANTARA vs NTVNews terdeteksi **SEBAGIAN MIRIP (53,3%, kemiripan bit 84,4%)**.*
> - *Seluruh **17 pasangan berbeda topik** hasilnya konsisten **0,0% kalimat mirip → BERBEDA**, jadi **tidak ada satu pun false positive**.*
> - *Rekap seluruh 21 pasangan juga bisa langsung diekspor ke file CSV lewat tombol **Unduh Rekap CSV**."*

---

### Langkah 5 — Demo Opsional (Jika Diminta Dosen Saat Sesi Uji)

1. **Uji Ganti Parameter di Web (Bigram / Ambang / Jumlah Iterasi):**
   - Buka **"Pengaturan Parameter SimHash & Iterasi"**, lalu ubah:
     - **Ukuran Shingle** → `2 — Bigram`, atau
     - **Ambang Kalimat Mirip** → `8` (lebih ketat) atau `16` (lebih longgar), atau
     - **Jumlah Iterasi Rotasi** → `1` vs `3`.
   - Klik **"Bandingkan Dokumen"** untuk langsung memperlihatkan perubahannya.
2. **Validasi Hitung Manual 8-Bit dari Slide Kuliah (Mode CLI):**
   ```powershell
   python simhash_dup.py --demo
   ```
   > *"Untuk membuktikan kesesuaian algoritma dengan contoh manual 'Malam lebaran' 8-bit di slide kuliah, mode `--demo` menghasilkan Vektor V `[-10, 10, 0, -4, 0, -2, 2, 4]`, fingerprint `01000011` (desimal `67`), dan rotasi 2-bit `67 → 13 → 52 → 208`."*

---

## 4. Rekap Angka Kunci 7 Berita Web (Contekan Cepat)

| Pasangan Berita | Kalimat Mirip (≤ 12) | Jarak ≤ 2 bit | Bit Rata-rata | Kesimpulan |
|---|---:|---:|---:|---|
| `berita1_bumn_antara` vs `berita2_bumn_dinamikasultra` | **100,0%** (19/19) | **94,7%** | **99,7%** | **HAMPIR DUPLIKAT** |
| `berita1_bumn_antara` vs `berita3_bumn_metrotv` | **68,4%** (13/19) | **36,8%** | **85,2%** | **SEBAGIAN MIRIP** |
| `berita2_bumn_dinamikasultra` vs `berita3_bumn_metrotv` | **68,4%** (13/19) | **36,8%** | **85,2%** | **SEBAGIAN MIRIP** |
| `berita4_heli_antara` vs `berita5_heli_ntvnews` | **53,3%** (8/13 & 8/17) | **40,0%** | **84,4%** | **SEBAGIAN MIRIP** |
| Seluruh **17 pasangan berbeda topik** | **0,0%** | **0,0%** | **59,6%–63,5%** | **BERBEDA** *(0 false positive)* |

---

## 5. Prediksi 10 Pertanyaan Dosen & Contoh Jawaban Tepat

### 1. Kenapa sekarang pakai 3 iterasi? Bagaimana proses di tiap iterasinya?
> *"Sesuai masukan Ibu kemarin bahwa 32 iterasi terlalu banyak, kami ringkas menjadi default **3 iterasi**: Iterasi 1 adalah sortir awal (geser 0 bit), Iterasi 2 rotasi kiri 2 bit lalu sortir ulang, dan Iterasi 3 rotasi kiri 4 bit lalu sortir ulang. Di setiap iterasi, nilai desimal baru diurutkan kecil ke besar lalu 3 tetangga terdekat dicek jarak Hamming-nya. Pada korpus kami, 3 iterasi sudah cukup menangkap pasangan mirip secara efisien, dan jumlah iterasinya tetap bisa disesuaikan di menu Pengaturan."*

### 2. Kenapa `berita1` (ANTARA) vs `berita2` (Dinamika Sultra) hasilnya HAMPIR DUPLIKAT, bukan DUPLIKAT (identik)?
> *"Karena di program kami, syarat label **DUPLIKAT (identik)** adalah seluruh kalimat memiliki jarak Hamming **0 bit**. Pada pasangan ini, 18 dari 19 kalimat memang jaraknya 0 (sehingga jarak minimal ≤ 2 bit mencapai 94,7% dan kemiripan bit 99,7%), tetapi kalimat pertama berbeda di dateline media (`Jakarta (ANTARA)` vs `DINAMIKA SULTRA.COM, JAKARTA`). Jadi klasifikasi **HAMPIR DUPLIKAT** sudah sangat tepat."*

### 3. Kenapa dokumen yang benar-benar BERBEDA (misal Futsal CNN vs Samsung ANTARA) kemiripan bit rata-ratanya masih ~60%, bukan 0%?
> *"Karena bit biner hanya punya dua kemungkinan (`0` atau `1`), dua rangkaian bit acak secara probabilitas rata-rata **50%** bit-nya pasti cocok secara kebetulan (beda ~32 dari 64 bit). Selain itu rumus mengambil jarak Hamming terkecil tiap kalimat terhadap beberapa kalimat di dokumen lawan, sehingga wajar berada di kisaran **59%–63%**. Angka ini terpisah sangat tegas dari dokumen yang berkaitan (**84%–99,7%**)."*

### 4. Bagaimana aturan mengubah Vektor `V` menjadi bit fingerprint kalau nilainya tepat 0?
> *"Sesuai Langkah 11 panduan tugas dan Slide 13, hanya bilangan **positif (`V[i] > 0`)** yang dikonversi menjadi bit **`1`**, sedangkan bilangan **negatif dan nol (`V[i] ≤ 0`)** menjadi bit **`0`**."*

### 5. Di soal langkah 14 tertulis shift kanan (`2 >> B`), kenapa kode memakai `rotasi_kiri`?
> *"Kami merujuk contoh numerik di Slide 17 (*shifting to the left & replace lowest bit by largest bit*). Inti algoritmanya adalah **rotasi melingkar (circular rotation)** agar tidak ada bit yang terbuang sehingga jarak Hamming tetap terjaga; secara matematis rotasi kiri maupun kanan sama-sama berfungsi menggeser bit agar pasangan mirip menjadi bersebelahan saat disortir."*

### 6. Kenapa untuk hash shingle (langkah 7) pakai SHA-256, bukan `hash()` bawaan Python?
> *"Karena fungsi `hash()` bawaan Python menggunakan random seed (`PYTHONHASHSEED`) sehingga hasilnya berubah setiap kali program dijalankan ulang. Dengan **SHA-256** yang diambil 64 bit terendahnya (`& ((1 << b) - 1)`), nilai hash unik, tersebar merata, dan selalu konsisten antar-eksekusi."*

### 7. Dari mana 7 artikel di folder `korpus/` diambil? Apakah benar dari web?
> *"Benar Bu, ketujuh artikel diambil langsung dari 5 portal berita Indonesia pada 14 Desember 2026: **ANTARA News, Dinamika Sultra, MetroTV News, NTVNews.id, dan CNN Indonesia**. Daftar lengkap judul dan tautan URL aslinya kami dokumentasikan di file `SUMBER_KORPUS.md`."*

### 8. Bagian mana yang memenuhi langkah 17 (persentase kemiripan dari fingerprint berjarak Hamming sangat minimal)?
> *"Ditampilkan langsung di kartu hasil sebagai **Jarak Minimal (≤ 2 bit)** serta rincian rumusnya di **Tab 4 (Rumus Keputusan & Metrik Kemiripan)**, yaitu persentase kalimat dari kedua dokumen yang jarak Hamming terdekatnya sangat minimal (`≤ 2` bit), dilengkapi juga dengan **Kemiripan Bit Rata-rata**."*

### 9. Bagaimana jika urutan kalimat antar dokumen diacak, apakah tetap terdeteksi?
> *"Tetap terdeteksi, Bu. Karena perbandingan dilakukan di level matriks semua kalimat Dokumen A terhadap semua kalimat Dokumen B (dan di rotasi-sortir seluruh fingerprint kalimat digabung bersama), sehingga urutan atau posisi kalimat dalam paragraf tidak memengaruhi hasil."*

### 10. Apa keterbatasan dari program yang kalian buat ini?
> *"Ada tiga keterbatasan yang kami catat:*
> 1. *Segmentasi kalimat berbasis tanda baca sederhana (`. ! ?`) sehingga singkatan seperti `dr.` atau `No.` berpotensi memecah kalimat.*
> 2. *Belum menerapkan stopword removal dan stemming sehingga kata umum seperti `yang` dan `di` ikut memberi bobot.*
> 3. *SimHash bekerja pada kesamaan kata (leksikal), sehingga parafrase total yang mengganti seluruh kosakata berada di ranah pendekatan semantik (embedding)."*
