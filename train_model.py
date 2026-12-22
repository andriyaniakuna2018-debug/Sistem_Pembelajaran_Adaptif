from pathlib import Path
import pandas as pd
import joblib
import json

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# Menentukan folder proyek
BASE_DIR = Path(__file__).resolve().parent

# Membaca dataset
DATA_PATH = BASE_DIR / "dataset" / "dataset_simulasi_500_baru.csv"
data = pd.read_csv(DATA_PATH)

print("\n=== PEMERIKSAAN DATASET ===")

print("\n5 Data Pertama:")
print(data.head())

print("\nStatistik Nilai Posttest:")
print(data["nilai_posttest_simulasi"].describe())

print("\nRata-rata Posttest Berdasarkan Kategori:")
print(data.groupby("kategori_penguasaan")["nilai_posttest_simulasi"].agg(
    ["count", "min", "max", "mean"]
))

# Pemeriksaan hubungan fitur dengan nilai posttest
print("\n=== HUBUNGAN FITUR DENGAN NILAI POSTTEST ===")

kolom_korelasi = [
    "pretest_organ",
    "pretest_urutan_pencernaan",
    "pretest_mekanisme_pencernaan",
    "pretest_kesehatan_pencernaan",
    "nilai_latihan",
    "jumlah_percobaan_latihan",
    "durasi_pengerjaan_detik",
    "nilai_posttest_simulasi"
]

print(
    data[kolom_korelasi]
    .corr()["nilai_posttest_simulasi"]
    .sort_values(ascending=False)
)

# Menentukan fitur dan target
fitur = [
    "pretest_organ",
    "pretest_urutan_pencernaan",
    "pretest_mekanisme_pencernaan",
    "pretest_kesehatan_pencernaan",
    "nilai_latihan"
]

X = data[fitur]
y = data["kategori_penguasaan"]

# Membagi data latih dan data uji
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Membuat dan melatih model Random Forest
model = RandomForestClassifier(
    n_estimators=200,
    max_depth=8,
    min_samples_split=4,
    min_samples_leaf=2,
    class_weight="balanced",
    random_state=42
)

model.fit(X_train, y_train)

# Menguji model
prediksi = model.predict(X_test)
akurasi = accuracy_score(y_test, prediksi)

print("\n=== CLASSIFICATION REPORT ===")
print(classification_report(
    y_test, prediksi, zero_division=0
))

print("\n=== CONFUSION MATRIX ===")
print(confusion_matrix(y_test, prediksi))

# Menyiapkan folder penyimpanan
MODEL_DIR = BASE_DIR / "model"
MODEL_DIR.mkdir(exist_ok=True)

# Menyimpan model dan daftar fitur
joblib.dump(
    {
        "model": model,
        "feature_columns": fitur
    },
    MODEL_DIR / "random_forest_pembelajaran_adaptif.joblib"
)

# Menyimpan laporan evaluasi
hasil = {
    "akurasi": akurasi,
    "classification_report": classification_report(
        y_test, prediksi, output_dict=True, zero_division=0
    ),
    "confusion_matrix": confusion_matrix(
        y_test, prediksi
    ).tolist()
}

with open(MODEL_DIR / "hasil_evaluasi.json", "w") as file:
    json.dump(hasil, file, indent=4)

print("Pelatihan model berhasil!")
print("Jumlah data latih:", len(X_train))
print("Jumlah data uji:", len(X_test))
print("Akurasi model:", round(akurasi * 100, 2), "%")
print("Model tersimpan di folder model.")