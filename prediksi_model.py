from pathlib import Path
import pandas as pd
import joblib

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model" / "random_forest_pembelajaran_adaptif.joblib"

paket = joblib.load(MODEL_PATH)
model = paket["model"]
fitur = paket["feature_columns"]


def prediksi_kategori(
    pretest_organ,
    pretest_urutan_pencernaan,
    pretest_mekanisme_pencernaan,
    pretest_kesehatan_pencernaan,
    nilai_latihan
):
    data_baru = pd.DataFrame([{
        "pretest_organ": pretest_organ,
        "pretest_urutan_pencernaan": pretest_urutan_pencernaan,
        "pretest_mekanisme_pencernaan": pretest_mekanisme_pencernaan,
        "pretest_kesehatan_pencernaan": pretest_kesehatan_pencernaan,
        "nilai_latihan": nilai_latihan
    }])

    data_baru = data_baru[fitur]

    hasil = model.predict(data_baru)[0]
    probabilitas = model.predict_proba(data_baru).max()

    return hasil, round(float(probabilitas) * 100, 2)