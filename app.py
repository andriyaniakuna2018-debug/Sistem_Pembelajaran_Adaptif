import json

from flask import (
    Flask,
    render_template,
    request,
    session,
    redirect,
    url_for
)

from prediksi_model import prediksi_kategori


app = Flask(__name__)

# KUNCI UNTUK MENYIMPAN DATA SEMENTARA PENGGUNA
app.secret_key = "edudigest_secret_key_2026"


# HALAMAN BERANDA
@app.route("/")
def beranda():
    return render_template("index.html")


# HALAMAN DAFTAR MATERI
@app.route("/materi")
def materi():
    return render_template("materi.html")


# HALAMAN MATERI 1
@app.route("/materi/1")
def materi_satu():
    return render_template("materi1.html")


# HALAMAN MATERI 2
@app.route("/materi/2")
def materi_dua():
    return render_template("materi2.html")


# HALAMAN MATERI 3
@app.route("/materi/3")
def materi_tiga():
    return render_template("materi3.html")


# HALAMAN KUIS
@app.route("/kuis")
def kuis():
    return render_template("kuis.html")


# HALAMAN HASIL PREDIKSI
@app.route("/hasil", methods=["GET", "POST"])
def hasil():

    # JIKA SISWA BARU SAJA MENYELESAIKAN KUIS
    if request.method == "POST":

        try:
            # MENGAMBIL DATA NILAI DARI KUIS
            pretest_organ = int(request.form["pretest_organ"])
            pretest_urutan = int(request.form["pretest_urutan"])
            pretest_mekanisme = int(request.form["pretest_mekanisme"])
            pretest_kesehatan = int(request.form["pretest_kesehatan"])

            nilai_latihan = float(request.form["nilai_latihan"])

            # MENGAMBIL RIWAYAT JAWABAN SISWA
            riwayat_jawaban = json.loads(
                request.form["riwayat_jawaban"]
            )

            # VALIDASI JUMLAH RIWAYAT JAWABAN
            if (
                not isinstance(riwayat_jawaban, list)
                or len(riwayat_jawaban) != 10
            ):
                raise ValueError(
                    "Data riwayat jawaban tidak valid."
                )

            # MENYIMPAN RIWAYAT JAWABAN KE SESSION
            session["riwayat_jawaban"] = riwayat_jawaban

            # MELAKUKAN PREDIKSI MENGGUNAKAN RANDOM FOREST
            kategori, probabilitas = prediksi_kategori(
                pretest_organ,
                pretest_urutan,
                pretest_mekanisme,
                pretest_kesehatan,
                nilai_latihan
            )

            # REKOMENDASI MATERI BERDASARKAN KATEGORI
            rekomendasi = {
                "Butuh Pendampingan Khusus": {
                    "pesan": (
                        "Kamu perlu mempelajari kembali materi sistem "
                        "pencernaan manusia secara bertahap agar "
                        "pemahamanmu semakin baik. Mulailah dengan "
                        "mengenal sistem pencernaan, kemudian pelajari "
                        "organ-organ pencernaan, fungsinya, dan urutan "
                        "proses pencernaan. Selanjutnya, pahami proses "
                        "pencernaan mekanik dan kimiawi serta cara "
                        "menjaga kesehatan sistem pencernaan."
                    ),
                    "link": "/materi/1?dari=hasil&jalur=pendamping"
                },

                "Berkembang": {
                    "pesan": (
                        "Kamu sudah mulai memahami materi sistem "
                        "pencernaan manusia. Pelajari kembali "
                        "organ-organ pencernaan beserta fungsinya "
                        "dan urutan proses pencernaan agar "
                        "pemahamanmu semakin baik."
                    ),
                    "link": "/materi/2?dari=hasil"
                },

                "Cakap": {
                    "pesan": (
                        "Kamu telah memahami sebagian besar materi "
                        "sistem pencernaan manusia. Perdalam kembali "
                        "pemahaman mengenai proses pencernaan "
                        "mekanik dan kimiawi."
                    ),
                    "link": "/materi/3?dari=hasil"
                },

                "Mahir": {
                    "pesan": (
                        "Bagus! Kamu telah menunjukkan penguasaan "
                        "yang baik terhadap materi sistem pencernaan "
                        "manusia. Pertahankan pemahamanmu dengan "
                        "mengerjakan kembali kuis sebagai latihan "
                        "untuk memperkuat penguasaan materi."
                    ),
                    "link": "/kuis"
                }
            }

            # MEMASTIKAN KATEGORI PREDIKSI TERSEDIA
            if kategori not in rekomendasi:
                raise ValueError(
                    "Kategori hasil prediksi tidak valid."
                )

            # MENYIMPAN HASIL PREDIKSI KE SESSION
            session["hasil_pembelajaran"] = {
                "kategori": kategori,
                "probabilitas": probabilitas,
                "rekomendasi": rekomendasi[kategori]["pesan"],
                "link_rekomendasi": rekomendasi[kategori]["link"]
            }

        except (
            ValueError,
            KeyError,
            TypeError,
            json.JSONDecodeError
        ) as e:
            return (
                f"Terjadi kesalahan dalam memproses kuis: {e}",
                400
            )

        except Exception as e:
            return f"Terjadi kesalahan: {e}", 400

    # JIKA SISWA MEMBUKA KEMBALI HALAMAN HASIL
    hasil_tersimpan = session.get("hasil_pembelajaran")

    if not hasil_tersimpan:
        return redirect(url_for("kuis"))

    return render_template(
        "hasil.html",
        kategori=hasil_tersimpan["kategori"],
        probabilitas=hasil_tersimpan["probabilitas"],
        rekomendasi=hasil_tersimpan["rekomendasi"],
        link_rekomendasi=hasil_tersimpan["link_rekomendasi"]
    )


# HALAMAN RIWAYAT JAWABAN KUIS
@app.route("/riwayat-jawaban")
def riwayat_jawaban():

    # MENGAMBIL RIWAYAT JAWABAN DARI SESSION
    riwayat = session.get("riwayat_jawaban")

    # JIKA BELUM PERNAH MENGERJAKAN KUIS
    if not riwayat:
        return redirect(url_for("kuis"))

    return render_template(
        "riwayat_jawaban.html",
        riwayat=riwayat
    )

# MENJALANKAN SERVER AGAR DAPAT DIAKSES MELALUI WI-FI
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
