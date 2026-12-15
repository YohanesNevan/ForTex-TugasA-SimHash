TUGAS PEMROGRAMAN AKHIR FORTEX (IT9443)
TUGAS A: DETEKSI DUPLIKAT / HAMPIR DUPLIKAT DENGAN SIMHASH
==========================================================

ANGGOTA KELOMPOK
----------------
NIM  : 71230973    Nama : Efrant Emmanuel Gunawan
NIM  : 71230989    Nama : Yohanes Nevan Adventus Wibawa

ISI FOLDER
----------
app.py                      antarmuka web berbasis Flask (upload & detail iterasi)
templates/index.html        tampilan antarmuka web Flask
simhash_dup.py              program inti algoritma SimHash & CLI
korpus/                     korpus mini (7 berkas berita web asli .txt)
SUMBER_KORPUS.md            daftar media, judul, dan URL sumber 7 artikel web
ReadMe.txt                  berkas ini


KEBUTUHAN
---------
- Python 3.8 atau lebih baru
- Untuk CLI (`simhash_dup.py`): hanya pustaka standar Python (tanpa instalasi tambahan)
- Untuk antarmuka web (`app.py`): Flask (`pip install flask`)


CARA MENJALANKAN
----------------
Buka terminal/CMD di folder ini:

A. Antarmuka Web (Flask) — DISARANKAN
   1) Jalankan server Flask:
        python app.py
   2) Buka browser lalu akses:
        http://127.0.0.1:5000
   3) Unggah 2 file .txt (atau banyak file .txt sekaligus, atau pilih dari
      folder korpus/), klik "Bandingkan Dokumen", lalu klik
      "Lihat Detail & Proses Iterasi" pada hasil untuk melihat rincian
      3 iterasi rotasi-sortir, matriks Hamming, Vektor V, dan metrik kemiripan.

B. Mode Terminal / CLI
   1) Bandingkan SEMUA pasangan dokumen di folder korpus/
        python simhash_dup.py

   2) Bandingkan DUA dokumen tertentu, dengan semua langkah ditampilkan
      (fingerprint tiap kalimat, matriks jarak Hamming, 3 iterasi rotasi + sortir):
        python simhash_dup.py korpus/berita1_bumn_antara.txt korpus/berita2_bumn_dinamikasultra.txt --detail

   3) Contoh hitung manual "Malam lebaran" (8 bit) dari slide:
        python simhash_dup.py --demo

Pilihan tambahan CLI (opsional):
   --bits N            panjang fingerprint b (default 64)
   --shingle N         1 = unigram (default), 2 = bigram
   --threshold N       ambang jarak Hamming kalimat mirip (default 12)
   --min-threshold N   jarak "sangat minimal" (default 2)
   --doc-threshold X   ambang persen kalimat mirip untuk "hampir duplikat" (default 0.8)
   --rot-step N        besar geser rotasi per iterasi (default 2 bit)
   --iterations N      jumlah iterasi rotasi-sortir (default 3)
   --korpus FOLDER     folder korpus lain
   --csv NAMA          nama berkas CSV hasil (default hasil_deteksi.csv)

Menambah dokumen sendiri: letakkan berkas .txt (UTF-8) di folder korpus/,
lalu jalankan perintah 1).


KELUARAN
--------
- Ringkasan tiap pasangan dokumen di layar + berkas hasil_deteksi.csv
- Kesimpulan: DUPLIKAT (identik) / HAMPIR DUPLIKAT / SEBAGIAN MIRIP / BERBEDA
- Persentase fingerprint kalimat dengan jarak Hamming sangat minimal
  dan kemiripan bit rata-rata


CATATAN
-------
- Segmentasi kalimat memakai batas tanda . ! ? yang diikuti spasi, sehingga
  singkatan seperti "dr." atau "No." dapat terpecah. Hindari di korpus.
- Korpus di folder korpus/ berisi 7 artikel berita asli dari situs web berita
  Indonesia (ANTARA News, Dinamika Sultra, MetroTV News, NTVNews.id, CNN Indonesia).
  Daftar lengkap URL sumber tercatat pada berkas SUMBER_KORPUS.md.
