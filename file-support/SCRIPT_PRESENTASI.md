# Script Presentasi Purwarupa — Tugas Akhir ForTex (IT9443)
**Topik:** Tugas A — Deteksi Duplikat dan Hampir Duplikat Dokumen dengan SimHash & Hamming Distance  
**Estimasi Durasi:** 10–12 menit (Presentasi Purwarupa Pertemuan ke-15)  
**Program:** `simhash_dup.py`

> **Tips sebelum tampil:**  
> - Buka terminal sudah berada di folder `TugasA_SimHash`.  
> - Perbesar ukuran font terminal agar matriks Hamming dan output terbaca jelas oleh dosen & audiens.  
> - Jika presentasi berkelompok, tinggal bagi per bagian (misal: Pembicara 1 = Bagian 1–2, Pembicara 2 = Bagian 3–4, Pembicara 3 = Bagian 5–7).  
> - Teks di dalam tanda kutip (`> "..."`) adalah **naskah yang bisa langsung diucapkan** dengan bahasa natural.

---

## Bagian 1 — Pembukaan & Latar Belakang Masalah (~1 menit)

**Visual di layar:** Slide Judul + Perbandingan Hash Biasa (MD5/SHA) vs SimHash.

> "Selamat pagi/siang Ibu Lucia dan teman-teman semua. Hari ini kami dari kelompok *[sebutkan nama/nomor kelompok]* akan mempresentasikan purwarupa Tugas Akhir Forensic Text pilihan **Tugas A**, yaitu **Deteksi Duplikat dan Hampir Duplikat Dokumen menggunakan Algoritma SimHash dan Jarak Hamming**.
>
> Latar belakang dari program ini sederhana: di dunia web maupun forensik teks, banyak dokumen yang bukan cuma hasil salinan persis (*exact duplicate*), tapi juga hasil modifikasi ringan—misalnya berita yang di-copy lalu diganti beberapa sinonimnya, atau disalin sebagian kalimatnya saja.
>
> Kalau kita pakai fungsi hash kriptografi biasa seperti MD5 atau SHA-256 langsung ke seluruh teks, mengganti satu kata atau satu tanda koma saja akan mengubah hasil hash secara total. Jadi hash biasa tidak bisa mendeteksi dokumen yang *hampir* mirip.
>
> Karena itu, kita menggunakan **SimHash**, yang bersifat *locality-preserving*: dokumen atau kalimat yang isinya mirip akan menghasilkan sidik jari (*fingerprint*) biner yang juga mirip, dengan selisih bit yang sangat kecil."

---

## Bagian 2 — Workflow / Alur Kerja Sistem (~2,5 menit)

**Visual di layar:** Diagram alur (workflow) dari input `.txt` sampai output kesimpulan & CSV.

```text
[1] Input Dokumen (.txt)
         |
         v
[2] Normalisasi Teks (lowercase + rapikan spasi)
         |
         v
[3] Segmentasi Kalimat + Pemberian ID (D1-S1, D1-S2, ...)
         |
         v
[4] Tokenisasi -> Shingle (default unigram / bisa bigram) -> Hitung TF (bobot)
         |
         v
[5] Hash Unik Tiap Shingle (SHA-256 dipotong b=64 bit -> desimal & biner)
         |
         v
[6] Pembentukan Vektor V (64 dimensi):
    bit 1 -> +tf  |  bit 0 -> -tf
         |
         v
[7] Fingerprint Kalimat 64-bit:
    V[i] > 0 -> 1  |  V[i] <= 0 -> 0
         |
         v
[8] Perbandingan A vs B:
    - Hitung Matriks Jarak Hamming (XOR + popcount)
    - Optimasi Rotasi Bit (geser 2 bit) -> Sortir Desimal -> Cek Tetangga
         |
         v
[9] Evaluasi Ambang (threshold <= 12 bit) + Bonus 5%
         |
         v
[10] Output: Klasifikasi Dokumen (Terminal) + Rekap hasil_deteksi.csv
```

> "Sekarang saya jelaskan **workflow** sistem yang kami bangun, yang mengikuti langsung 17 langkah teknis pada panduan Tugas A:
>
> 1. **Pertama, Normalisasi dan Segmentasi.** Program membaca berkas `.txt`, mengubah seluruh huruf menjadi huruf kecil (*lowercase*), lalu memecah teks menjadi kalimat berdasarkan tanda titik, tanda tanya, atau tanda seru. Setiap kalimat diberi ID unik seperti `D1-S1` untuk Dokumen 1 Kalimat 1, supaya hasil pencocokannya mudah dilacak.
> 2. **Kedua, Pembentukan Shingle dan Bobot TF.** Setiap kalimat dibersihkan tanda bacanya menjadi token. Secara default program menggunakan **unigram** (1 kata) sesuai langkah 6 soal, tetapi kami juga menyediakan parameter `--shingle 2` untuk **bigram**. Lalu kita hitung *term frequency* (`tf`) tiap kata sebagai bobot.
> 3. **Ketiga, Hashing Tiap Shingle.** Setiap token di-hash menjadi bilangan `b` bit—default-nya **64 bit**—menggunakan **SHA-256** yang diambil 64 bit terendahnya. Di sini kami sengaja **tidak memakai fungsi `hash()` bawaan Python**, karena `hash()` Python diacak setiap kali program dijalankan (*hash randomization*). Dengan SHA-256, nilai hash unik sekaligus selalu konsisten antar-eksekusi.
> 4. **Keempat, Inti SimHash yaitu Vektor `V` dan Fingerprint.** Bayangkan kita punya 64 kotak suara yang awalnya bernilai `0`. Untuk setiap kata, kita cek 64 bit hash-nya: jika bit-nya `1`, kotak ditambah `+tf`; jika bit-nya `0`, kotak dikurangi `-tf`. Setelah semua kata dalam kalimat selesai dijumlahkan, setiap kotak yang nilainya positif (`> 0`) diubah menjadi bit `1`, sedangkan negatif atau `0` menjadi bit `0`. Hasil 64 bit inilah **fingerprint kalimat**.
> 5. **Kelima, Jarak Hamming dan Rotasi-Sortir.** Untuk membandingkan Dokumen A dan B, kita hitung **jarak Hamming** antar fingerprint kalimat dengan operasi **XOR** lalu menghitung jumlah bit `1`-nya—itulah jumlah bit yang berbeda. Selain menghitung matriks lengkap (*brute force*), program juga menjalankan metode **rotasi bit, sortir desimal, dan cek tetangga** agar pada data berskala besar kita tidak perlu membandingkan semua pasangan secara $O(n^2)$.
> 6. **Terakhir, Keputusan Dokumen dan Bonus 5%.** Dari jarak terdekat tiap kalimat terhadap ambang batas (default **12 bit** dari 64 bit, setara kemiripan bit ≥ 81%), program menghitung persentase kalimat mirip, mengklasifikasikan dokumen ke 4 kategori—**DUPLIKAT**, **HAMPIR DUPLIKAT**, **SEBAGIAN MIRIP**, atau **BERBEDA**—serta menghitung metrik bonus berupa persentase kalimat berjarak Hamming sangat minimal (`<= 2` bit) dan menyimpan ringkasannya ke `hasil_deteksi.csv`."

---

## Bagian 3 — Penjelasan Struktur Program `simhash_dup.py` (~1,5 menit)

**Visual di layar:** Buka `simhash_dup.py` (tunjukkan sebentar bagian fungsi inti, tidak perlu baca semua baris).

> "Secara teknis, seluruh program kami tulis dalam satu file Python standar yaitu `simhash_dup.py` tanpa perlu instalasi library eksternal—hanya memakai pustaka bawaan seperti `hashlib`, `re`, `collections`, `csv`, dan `argparse`.
>
> Ada 4 fungsi inti di dalam kode:
> - `simhash_dari_bobot()` — menjalankan voting vektor `V` dan mengubahnya menjadi fingerprint `b`-bit.
> - `hamming()` — menghitung jarak Hamming cukup satu baris dengan `bin(x ^ y).count('1')`.
> - `kandidat_rotasi()` — menggabungkan fingerprint dokumen A dan B, memutar bit sebesar 2 bit secara melingkar (`rotasi_kiri`), mengurutkan nilai desimalnya, lalu mengecek 3 tetangga terdekat. Rotasi melingkar dipilih karena tidak membuang bit sehingga jarak Hamming tetap terjaga, sementara pasangan mirip yang tadinya berbeda di bit kiri akan berpindah menjadi bersebelahan setelah disortir.
> - `bandingkan()` — menggabungkan hasil matriks Hamming, evaluasi ambang batas, metrik bonus 5%, dan pencocokan cakupan rotasi-sortir terhadap *brute force*.
>
> Semua parameter utama—seperti jumlah bit (`--bits`), ukuran shingle (`--shingle`), ambang kalimat (`--threshold`), dan ambang bonus (`--min-threshold`)—dibuat fleksibel lewat argumen CLI sehingga mudah diuji."

---

## Bagian 4 — Live Demo 1: Validasi Hitung Manual 8-bit (`--demo`) (~1 menit)

**Perintah yang dijalankan di terminal:**
```bash
python simhash_dup.py --demo
```

> "Sekarang kita masuk ke demonstrasi program. Pertama, untuk memvalidasi bahwa logika SimHash kami benar, kami menambahkan mode `--demo` yang menjalankan contoh hitung manual 8-bit **'Malam lebaran'** dari slide kuliah minggu ke-5."

*(Jalankan perintah, tunjuk output di layar)*

> "Bisa dilihat di layar: dengan 8 kata beserta bobot `tf` dan nilai hash dari slide—seperti `malam` hash 75 dan `bulan` bobot 2 hash 70—program menghasilkan:
> - **Vektor V** = `[-10, 10, 0, -4, 0, -2, 2, 4]`.
> - Perhatikan posisi indeks ke-2 dan ke-4 yang nilainya **0**: sesuai aturan soal bahwa positif jadi `1`, negatif dan `0` jadi `0`, keduanya dikonversi menjadi bit `0`.
> - Sehingga terbentuk **fingerprint 8-bit** `01000011` atau desimal **67**.
> - Di bawahnya juga terlihat hasil **rotasi kiri 2 bit berulang**: dari `67` berubah jadi `13`, lalu `52`, lalu `208`. Nilai desimalnya berubah untuk keperluan sortir, tapi komposisi bit-nya tetap sama."

---

## Bagian 5 — Live Demo 2: Penjelasan Detail Output `doc1` vs `doc3` (~2,5 menit)

**Perintah yang dijalankan di terminal:**
```bash
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --detail
```

> "Berikutnya kita uji perbandingan dua dokumen secara rinci menggunakan mode `--detail`, yaitu `doc1_asli.txt` (berita tentang bank sampah digital) melawan `doc3_hampir_duplikat.txt`, yang isinya sama namun beberapa kata diganti sinonim atau dihapus—misalnya *'untuk'* diganti *'bagi'*, *'melalui'* jadi *'lewat'*, *'dapat'* jadi *'bisa'*, dan kata *'hari'* serta *'secara'* dihapus."

*(Scroll perlahan di layar sambil menjelaskan 4 bagian outputnya)*

> **1. Output Detail Per Kalimat:**
> "Di bagian atas, program menampilkan setiap kalimat lengkap dengan ID (`D1-S1` sampai `D1-S7` dan `D2-S1` sampai `D2-S7`), daftar token, bobot `tf`, isi vektor `V` 64 dimensi, serta fingerprint biner 64-bit dan nilai desimalnya."
>
> **2. Output Matriks Jarak Hamming:**
> "Nah, bagian yang paling menarik adalah **Matriks Jarak Hamming** ini. Baris adalah kalimat Dokumen 1, kolom adalah kalimat Dokumen 2.
> - Lihat **garis diagonalnya**: `10, 7, 4, 0, 0, 8, 12`.
>   - Kalimat 4 dan 5 jaraknya **0** karena tidak diubah sama sekali.
>   - Kalimat 3 hanya ganti satu kata (*dapat → bisa*) sehingga jaraknya cuma **4 bit** dari 64 bit.
>   - Kalimat 1, 2, 6, 7 yang mengalami pengurangan atau penggantian kata jaraknya antara **7 sampai 12 bit**.
> - Bandingkan dengan angka **di luar diagonal** (kalimat yang tidak berpasangan): jaraknya melonjak jauh di kisaran **17 sampai 37 bit**.
> Pemisahan yang sangat tegas antara diagonal dan non-diagonal inilah bukti SimHash bekerja dengan baik."
>
> **3. Output Tabel Rotasi + Sortir + Cek Tetangga:**
> "Di bawah matriks ada tabel hasil **rotasi-sortir** sebanyak 32 putaran (geser 2 bit tiap putaran untuk 64 bit).
> - Pada **putaran 0** (belum digeser, hanya sortir awal), 6 pasangan mirip sudah langsung bertetangga dan tertangkap.
> - Pada **putaran 1** (geser 2 bit), 1 pasangan tersisa langsung ketemu sehingga total menjadi 7.
> - Di baris bawah tertulis: **7 dari 7 pasangan hasil brute force (100%)** berhasil ditemukan tanpa perlu membandingkan semua pasangan."
>
> **4. Output Ringkasan & Bonus 5%:**
> "Di bagian paling bawah adalah keputusannya:
> - Dengan ambang kalimat `<= 12` bit, seluruh 7 kalimat di A dan 7 kalimat di B punya pasangan mirip, sehingga persentase kalimat mirip **100,0%**.
> - Untuk **fitur BONUS 5%**, kita menghitung persentase fingerprint dengan jarak Hamming sangat minimal (`<= 2` bit): hasilnya **28,6%**, yaitu tepat 2 kalimat identik (S4 dan S5) dari 7 kalimat. Jadi kita bisa tahu bahwa dokumen ini memang 100% mirip, tapi bukan salinan mentah 100%—hanya 28,6% yang benar-benar nyaris identik.
> - Kemiripan bit rata-ratanya **90,8%**, sehingga kesimpulannya: **HAMPIR DUPLIKAT**."

---

## Bagian 6 — Live Demo 3: Uji Semua Pasangan Korpus & Output CSV (~1,5 menit)

**Perintah yang dijalankan di terminal:**
```bash
python simhash_dup.py
```

> "Terakhir, jika dijalankan tanpa argumen file, program otomatis membandingkan **seluruh kombinasi pasangan** di dalam folder `korpus/`. Karena saat ini ada 7 dokumen uji, program memproses 21 pasangan sekaligus dan menyimpan tabel lengkapnya ke `hasil_deteksi.csv`."

*(Tunjuk 4 contoh skenario kunci dari output terminal atau file `hasil_deteksi.csv`)*

> "Dari 21 pasangan tersebut, terlihat keempat kategori keputusan berjalan konsisten:
> 1. **DUPLIKAT (identik)** — `doc1` vs `doc2` (salinan persis): kalimat mirip **100%**, bonus jarak `<= 2` juga **100%**, kemiripan bit **100%**.
> 2. **HAMPIR DUPLIKAT** — `doc1` vs `doc3` (100% mirip, bonus 28,6%) dan `doc5` vs `doc7` tentang berita banjir yang ditulis ulang sedikit (100% mirip, bonus **66,7%**, kemiripan bit **96,9%**).
> 3. **SEBAGIAN MIRIP** — `doc1` vs `doc4`: di sini kami sengaja mengambil 4 dari 7 kalimat `doc1` lalu **mengacak urutannya** dan menyelipkan 3 kalimat baru. Program tetap mendeteksi tepat 4 kalimat yang disalin (**57,1%**, bonus **57,1%**) karena perbandingan level kalimat tidak bergantung pada urutan paragraf.
> 4. **BERBEDA** — misalnya `doc1` (bank sampah) vs `doc5` (banjir) atau `doc6` (belajar pemrograman): kalimat mirip **0%**, bonus **0%**, dan kemiripan bit berada di kisaran ~59–63%."

*(Opsional jika masih ada 30 detik, tunjukkan fleksibilitas parameter)*
```bash
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --threshold 8
```
> "Sebagai tambahan, kita juga bisa melihat pengaruh ambang batas secara langsung: jika `--threshold` diperketat dari 12 menjadi 8, persentase mirip `doc1` vs `doc3` turun dari 100% menjadi 71,4% (SEBAGIAN MIRIP), karena kalimat pendek lebih sensitif saat 1–2 kata diubah."

---

## Bagian 7 — Keterbatasan, Rencana Finalisasi, & Penutup (~1 menit)

**Visual di layar:** Slide Keterbatasan & Rencana Pengembangan menuju pengumpulan UAS.

> "Sebagai evaluasi jujur terhadap purwarupa saat ini, ada beberapa keterbatasan yang kami catat:
> 1. Segmentasi kalimat masih berbasis tanda baca sederhana (`. ! ?`), sehingga bisa keliru jika ada singkatan seperti *'dr.'* atau *'No.'*.
> 2. Belum ada *stopword removal* maupun *stemming*, sehingga kata umum seperti *'yang'* dan *'di'* masih ikut memberi bobot.
> 3. SimHash bekerja di level leksikal (token), sehingga parafrase total yang mengganti hampir seluruh kosakata berada di luar jangkauan SimHash (ranah *embedding* semantik).
>
> Untuk pengumpulan final saat UAS nanti, kami juga akan mengganti korpus uji purwarupa ini dengan minimal 5 artikel berita asli dari situs web beserta daftar URL sumbernya dan melengkapi `ReadMe.txt` sesuai ketentuan panduan.
>
> Sekian presentasi purwarupa dari kelompok kami. Terima kasih atas perhatiannya, kami persilakan apabila ada pertanyaan atau masukan dari Ibu Lucia maupun teman-teman."

---

## Lampiran 1 — Cheat Sheet Perintah Demo (Urutan Copy-Paste)

```bash
# 1. Validasi hitung manual 8-bit ("Malam lebaran" dari slide 20)
python simhash_dup.py --demo

# 2. Kasus Duplikat Persis (semua jarak = 0)
python simhash_dup.py korpus/doc1_asli.txt korpus/doc2_salinan_persis.txt

# 3. Kasus Hampir Duplikat + tampilkan semua langkah, matriks Hamming & rotasi-sortir
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --detail

# 4. Kasus Beda Topik (jarak jauh ~32 bit, 0% mirip)
python simhash_dup.py korpus/doc1_asli.txt korpus/doc5_banjir_asli.txt

# 5. Jalankan semua pasangan korpus sekaligus + ekspor hasil_deteksi.csv
python simhash_dup.py

# 6. (Opsional jika diminta dosen) Uji ganti ambang atau ganti ke bigram
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --threshold 8
python simhash_dup.py korpus/doc1_asli.txt korpus/doc3_hampir_duplikat.txt --shingle 2
```

---

## Lampiran 2 — Script Jawaban Cepat Q&A Dosen

1. **Kenapa langkah 14 di PDF tertulis `2 >> B` (shift kanan), tapi di kode pakai rotasi kiri?**
   > "Kami merujuk ke ilustrasi Slide 17 (*shifting to the left & replace lowest bit by largest bit*), Bu. Yang terpenting secara algoritma adalah **rotasi sirkular** agar tidak ada bit yang terbuang sehingga jarak Hamming tetap konstan. Secara matematis, rotasi kiri maupun rotasi kanan sama-sama memindahkan bit signifikan agar pasangan mirip bisa bertetangga saat disortir."

2. **Kenapa ambang batasnya 12 bit untuk 64 bit?**
   > "12 bit berbeda dari 64 bit artinya minimal 52 bit sama, atau kemiripan bit sekitar **81,25%**. Angka ini selaras dengan rentang standar *web crawling* di Slide 4 yaitu 80%–85%. Selain itu, karena kalimat berita pendek lebih sensitif saat satu kata diganti, ambang 12 cukup seimbang dan tetap bisa diubah lewat `--threshold`."

3. **Kenapa tidak pakai `hash()` bawaan Python?**
   > "Karena `hash()` Python memakai *random seed* setiap kali program dijalankan ulang, sehingga hasil fingerprint tidak konsisten. Dengan SHA-256 yang diambil 64 bit terakhir, hash-nya unik, terdistribusi merata, dan deterministik."

4. **Mengapa rotasi-sortir tetap dibuat padahal sudah ada matriks brute force?**
   > "Pada 2 dokumen kecil, *brute force* memang sudah cepat. Kami tetap menjalankan keduanya agar matriks *brute force* menjadi *ground truth*, lalu tabel rotasi-sortir membuktikan bahwa metode optimasi SimHash mampu menemukan 100% pasangan yang sama dengan kompleksitas lebih rendah dari $O(n^2)$ untuk skala data besar."

5. **Bagaimana cara perhitungan Bonus 5% di program kalian?**
   > "Kami mengambil jarak Hamming terdekat setiap kalimat di dokumen A dan B. Lalu kami hitung berapa persen kalimat yang jaraknya sangat minimal, yaitu `<= 2` bit (`--min-threshold 2`), dibagi total kalimat A + B. Selain itu kami juga menampilkan kemiripan bit rata-rata sebagai pembanding."

6. **Bagaimana kalau dokumennya menggunakan bigram, bukan unigram?**
   > "Fungsi `buat_shingle()` sudah mendukung n-gram umum, Bu. Tinggal tambahkan flag `--shingle 2` saat dijalankan, maka sistem akan membentuk bigram sehingga urutan kata ikut diperhitungkan."
