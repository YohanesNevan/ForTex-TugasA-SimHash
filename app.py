#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Antarmuka Web (Flask) untuk Tugas Pemrograman Akhir ForTex (IT9443) - Tugas A
Deteksi Duplikat / Hampir Duplikat Dokumen dengan SimHash + Hamming Distance

Cara menjalankan:
  python app.py
Lalu buka browser ke: http://127.0.0.1:5000
"""
import csv
import glob
import io
import itertools
import os
from flask import Flask, jsonify, render_template, request, Response

import simhash_dup as sh

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KORPUS_DIR = os.path.join(BASE_DIR, "korpus")

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB


def daftar_korpus():
    """Ambil daftar file .txt yang tersedia di folder korpus/."""
    if not os.path.isdir(KORPUS_DIR):
        return []
    paths = sorted(glob.glob(os.path.join(KORPUS_DIR, "*.txt")))
    hasil = []
    for p in paths:
        nama = os.path.basename(p)
        try:
            with open(p, encoding="utf-8") as f:
                teks = f.read()
            jml_kal = len(sh.segmentasi_kalimat(sh.normalisasi(teks), "D"))
        except Exception:
            jml_kal = 0
        hasil.append({"nama": nama, "kalimat": jml_kal})
    return hasil


def baca_bytes_teks(raw_bytes):
    """Decode bytes file teks UTF-8 dengan fallback latin-1."""
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            return raw_bytes.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw_bytes.decode("utf-8", errors="replace")


def serialisasi_dokumen(D, b):
    """Ubah struktur dokumen dari simhash_dup menjadi dict siap JSON."""
    out = []
    for k in D:
        out.append({
            "id": k["id"],
            "teks": k["teks"],
            "tokens": k["tokens"],
            "tf": dict(k["tf"]),
            "V": k["V"],
            "fp_bin": sh.ke_biner(k["fp"], b),
            "fp_dec": str(k["fp"]),
        })
    return out


def buat_penjelasan_keputusan(na, nb, r, b, T, T_min, ambang_dok):
    """Susun penjelasan langkah perhitungan & alasan keputusan yang mudah dipahami."""
    persen_m = round(r["persen_mirip"] * 100, 1)
    persen_min = round(r["persen_minimal"] * 100, 1)
    bit_sim = round(r["kemiripan_bit"] * 100, 1)
    total_kal = r["nA"] + r["nB"]
    tot_mirip = r["mirip_A"] + r["mirip_B"]
    min_A = sum(1 for d in r["dA"] if d <= T_min)
    min_B = sum(1 for d in r["dB"] if d <= T_min)
    tot_min = min_A + min_B
    sum_d = sum(r["dA"]) + sum(r["dB"])

    if r["label"] == "DUPLIKAT (identik)":
        alasan = (
            f"Seluruh kalimat pada {na} dan {nb} memiliki jarak Hamming terdekat = 0 bit "
            f"(sidik jari 100% sama persis), sehingga diklasifikasikan sebagai DUPLIKAT (identik)."
        )
    elif r["label"] == "HAMPIR DUPLIKAT":
        alasan = (
            f"Persentase kalimat mirip ({persen_m}%) mencapai/melebihi ambang dokumen "
            f"{ambang_dok*100:.0f}%, namun tidak semua jaraknya 0 bit (ada modifikasi kata/sinonim), "
            f"sehingga diklasifikasikan sebagai HAMPIR DUPLIKAT."
        )
    elif r["label"].startswith("SEBAGIAN MIRIP"):
        alasan = (
            f"Persentase kalimat mirip ({persen_m}%) berada pada rentang 40% - {ambang_dok*100:.0f}%. "
            f"Sebagian kalimat terdeteksi disalin (termasuk jika urutannya diacak), sehingga diklasifikasikan sebagai SEBAGIAN MIRIP."
        )
    else:
        alasan = (
            f"Persentase kalimat mirip ({persen_m}%) di bawah 40%. "
            f"Catatan: kemiripan bit rata-rata {bit_sim}% adalah hal wajar pada dua teks berbeda "
            f"karena dua rangkaian bit acak secara probabilitas memang sekitar 50%-63% cocok secara kebetulan."
        )

    return {
        "rumus_mirip": f"({r['mirip_A']} + {r['mirip_B']}) / ({r['nA']} + {r['nB']}) = {tot_mirip} / {total_kal} = {persen_m}%",
        "rumus_bonus_minimal": f"({min_A} + {min_B}) / ({r['nA']} + {r['nB']}) = {tot_min} / {total_kal} = {persen_min}%",
        "rumus_kemiripan_bit": f"1 - ({sum_d} / ({b} × {total_kal})) = {bit_sim}%",
        "min_A": min_A,
        "min_B": min_B,
        "sum_jarak_terdekat": sum_d,
        "alasan": alasan,
    }


@app.route("/")
def index():
    return render_template("index.html", korpus_list=daftar_korpus())


@app.route("/api/korpus")
def api_korpus():
    return jsonify({"korpus": daftar_korpus()})


@app.route("/api/compare", methods=["POST"])
def api_compare():
    mode = request.form.get("mode", "upload_pair")

    # Baca & validasi parameter
    try:
        bits = int(request.form.get("bits", 64))
        shingle = int(request.form.get("shingle", 1))
        threshold = int(request.form.get("threshold", 12))
        min_threshold = int(request.form.get("min_threshold", 2))
        doc_threshold = float(request.form.get("doc_threshold", 0.8))
        rot_step = int(request.form.get("rot_step", 2))
        iterations = int(request.form.get("iterations", 3))
        window = int(request.form.get("window", 3))
    except ValueError:
        return jsonify({"error": "Parameter numerik tidak valid."}), 400

    bits = max(8, min(128, bits))
    shingle = max(1, min(5, shingle))
    threshold = max(0, min(bits, threshold))
    min_threshold = max(0, min(bits, min_threshold))
    doc_threshold = max(0.1, min(1.0, doc_threshold))
    rot_step = max(1, min(bits, rot_step))
    iterations = max(1, min(max(1, bits // rot_step), iterations))
    window = max(1, min(10, window))

    # Kumpulkan daftar (nama_dokumen, teks_mentah)
    dok_mentah = []

    if mode == "upload_pair":
        file_a = request.files.get("file_a")
        file_b = request.files.get("file_b")
        if not file_a or not file_a.filename or not file_b or not file_b.filename:
            return jsonify({"error": "Silakan unggah kedua file (.txt): Dokumen A dan Dokumen B."}), 400
        nama_a = os.path.basename(file_a.filename)
        nama_b = os.path.basename(file_b.filename)
        if nama_a == nama_b:
            nama_a = f"[A] {nama_a}"
            nama_b = f"[B] {nama_b}"
        dok_mentah.append((nama_a, baca_bytes_teks(file_a.read())))
        dok_mentah.append((nama_b, baca_bytes_teks(file_b.read())))

    elif mode == "upload_multi":
        files = request.files.getlist("files")
        valid_files = [f for f in files if f and f.filename]
        if len(valid_files) < 2:
            return jsonify({"error": "Silakan unggah minimal 2 file teks (.txt) untuk dibandingkan."}), 400
        seen = {}
        for f in valid_files:
            base = os.path.basename(f.filename)
            if base in seen:
                seen[base] += 1
                nama = f"{base} ({seen[base]})"
            else:
                seen[base] = 1
                nama = base
            dok_mentah.append((nama, baca_bytes_teks(f.read())))

    elif mode == "korpus":
        selected = request.form.getlist("korpus_files")
        if len(selected) < 2:
            return jsonify({"error": "Pilih minimal 2 dokumen dari folder korpus/."}), 400
        for nama in selected:
            safe_name = os.path.basename(nama)
            path = os.path.join(KORPUS_DIR, safe_name)
            if not os.path.isfile(path):
                return jsonify({"error": f"File korpus '{safe_name}' tidak ditemukan."}), 404
            with open(path, encoding="utf-8") as f:
                dok_mentah.append((safe_name, f.read()))
    else:
        return jsonify({"error": "Mode perbandingan tidak dikenal."}), 400

    # Proses tiap dokumen menjadi kalimat + fingerprint
    dok_diproses = {}
    urutan_nama = []
    for idx, (nama, mentah) in enumerate(dok_mentah, start=1):
        kalimat_list = sh.proses_teks(mentah, f"D{idx}", bits, shingle)
        if not kalimat_list:
            return jsonify({
                "error": f"Dokumen '{nama}' kosong atau tidak memiliki kalimat yang dapat diproses."
            }), 400
        dok_diproses[nama] = kalimat_list
        urutan_nama.append(nama)

    # Bandingkan semua kombinasi pasangan
    hasil_pasangan = []
    for pair_idx, (na, nb) in enumerate(itertools.combinations(urutan_nama, 2), start=1):
        A = dok_diproses[na]
        B = dok_diproses[nb]
        r = sh.bandingkan(
            A, B, bits, threshold, min_threshold,
            rot_step, window, doc_threshold, max_iter=iterations
        )

        cover = len(r["kand"] & r["pasangan"])
        total_bf = len(r["pasangan"])
        cakupan = round((cover / total_bf * 100), 1) if total_bf else 100.0

        pasangan_mirip_detail = []
        for i, j in sorted(r["pasangan"]):
            pasangan_mirip_detail.append({
                "id_a": A[i]["id"],
                "id_b": B[j]["id"],
                "teks_a": A[i]["teks"],
                "teks_b": B[j]["teks"],
                "jarak": r["M"][i][j],
            })

        # Konversi desimal besar ke string agar aman dari presisi 53-bit integer di JavaScript
        iterasi_json = []
        for it in r["detail_iterasi"]:
            daftar_urut_str = []
            for row in it["daftar_urut"]:
                daftar_urut_str.append({
                    **row,
                    "desimal_rot": str(row["desimal_rot"]),
                })
            iterasi_json.append({
                **it,
                "daftar_urut": daftar_urut_str,
            })

        hasil_pasangan.append({
            "pair_id": pair_idx,
            "dokumen_a": na,
            "dokumen_b": nb,
            "nA": r["nA"],
            "nB": r["nB"],
            "mirip_A": r["mirip_A"],
            "mirip_B": r["mirip_B"],
            "persen_mirip": round(r["persen_mirip"] * 100, 1),
            "persen_minimal": round(r["persen_minimal"] * 100, 1),
            "kemiripan_bit": round(r["kemiripan_bit"] * 100, 1),
            "label": r["label"],
            "jumlah_iterasi": r["jumlah_iterasi"],
            "cover_rotasi": cover,
            "total_brute_force": total_bf,
            "cakupan_rotasi": cakupan,
            "matriks": r["M"],
            "dA": r["dA"],
            "dB": r["dB"],
            "kalimat_a": serialisasi_dokumen(A, bits),
            "kalimat_b": serialisasi_dokumen(B, bits),
            "pasangan_mirip": pasangan_mirip_detail,
            "detail_iterasi": iterasi_json,
            "penjelasan": buat_penjelasan_keputusan(
                na, nb, r, bits, threshold, min_threshold, doc_threshold
            ),
        })

    return jsonify({
        "parameter": {
            "bits": bits,
            "shingle": shingle,
            "threshold": threshold,
            "min_threshold": min_threshold,
            "doc_threshold": round(doc_threshold * 100, 1),
            "rot_step": rot_step,
            "iterations": iterations,
            "window": window,
        },
        "jumlah_dokumen": len(urutan_nama),
        "jumlah_pasangan": len(hasil_pasangan),
        "hasil": hasil_pasangan,
    })


@app.route("/api/export-csv", methods=["POST"])
def api_export_csv():
    """Ekspor ringkasan hasil perbandingan menjadi file CSV unduhan."""
    payload = request.get_json(silent=True) or {}
    hasil = payload.get("hasil", [])

    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow([
        "dokumen_A", "dokumen_B", "kalimat_A", "kalimat_B",
        "mirip_A", "mirip_B", "persen_kalimat_mirip",
        "persen_jarak_minimal", "kemiripan_bit_rata2",
        "iterasi_rotasi", "cakupan_rotasi_persen", "kesimpulan",
    ])
    for h in hasil:
        w.writerow([
            h.get("dokumen_a", ""), h.get("dokumen_b", ""),
            h.get("nA", 0), h.get("nB", 0),
            h.get("mirip_A", 0), h.get("mirip_B", 0),
            h.get("persen_mirip", 0), h.get("persen_minimal", 0),
            h.get("kemiripan_bit", 0), h.get("jumlah_iterasi", 3),
            h.get("cakupan_rotasi", 100), h.get("label", ""),
        ])

    return Response(
        buf.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=hasil_deteksi_simhash.csv"},
    )


if __name__ == "__main__":
    print("Menjalankan Antarmuka Web SimHash di http://127.0.0.1:5000")
    app.run(debug=True, host="127.0.0.1", port=5000)
