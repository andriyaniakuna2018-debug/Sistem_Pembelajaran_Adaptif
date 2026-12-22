from pathlib import Path
import numpy as np
import pandas as pd

# ==========================================
# 1. PENGATURAN DATASET
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dataset"
DATA_DIR.mkdir(exist_ok=True)

JUMLAH_SISWA = 500
np.random.seed(42)

# ==========================================
# 2. MEMBUAT DATA PRETEST DAN LATIHAN
# ==========================================

data = pd.DataFrame({
    "id_siswa_simulasi": [
        f"S{i:03d}" for i in range(1, JUMLAH_SISWA + 1)
    ],
    "pretest_organ": np.random.randint(0, 101, JUMLAH_SISWA),
    "pretest_urutan_pencernaan": np.random.randint(0, 101, JUMLAH_SISWA),
    "pretest_mekanisme_pencernaan": np.random.randint(0, 101, JUMLAH_SISWA),
    "pretest_kesehatan_pencernaan": np.random.randint(0, 101, JUMLAH_SISWA),
    "nilai_latihan": np.random.randint(0, 101, JUMLAH_SISWA),
    "jumlah_percobaan_latihan": np.random.randint(1, 6, JUMLAH_SISWA),
    "durasi_pengerjaan_detik": np.random.randint(180, 1201, JUMLAH_SISWA)
})

# ==========================================
# 3. MENGHITUNG NILAI POSTTEST SIMULASI
# ==========================================

# Nilai posttest dibentuk dari kombinasi nilai
# pretest dan latihan, ditambah variasi simulasi.

nilai_dasar = (
    0.15 * data["pretest_organ"]
    + 0.10 * data["pretest_urutan_pencernaan"]
    + 0.10 * data["pretest_mekanisme_pencernaan"]
    + 0.15 * data["pretest_kesehatan_pencernaan"]
    + 0.50 * data["nilai_latihan"]
)

variasi = np.random.normal(0, 7, JUMLAH_SISWA)

data["nilai_posttest_simulasi"] = np.clip(
    np.round(nilai_dasar + variasi),
    0,
    100
).astype(int)

# ==========================================
# 4. MENENTUKAN KATEGORI PENGUASAAN
# ==========================================

def tentukan_kategori(nilai):
    if nilai <= 25:
        return "Butuh Pendampingan Khusus"
    elif nilai <= 50:
        return "Berkembang"
    elif nilai <= 75:
        return "Cakap"
    else:
        return "Mahir"

data["kategori_penguasaan"] = (
    data["nilai_posttest_simulasi"].apply(tentukan_kategori)
)

# ==========================================
# 5. MENYIMPAN DATASET BARU
# ==========================================

DATA_PATH = DATA_DIR / "dataset_simulasi_500_baru.csv"
data.to_csv(DATA_PATH, index=False)

# ==========================================
# 6. PEMERIKSAAN DATASET
# ==========================================

print("=== DATASET SIMULASI BARU ===")
print("Jumlah data:", len(data))
print("\n5 Data Pertama:")
print(data.head().to_string(index=False))

print("\nJumlah Data Setiap Kategori:")
print(data["kategori_penguasaan"].value_counts())

print("\nStatistik Nilai Posttest:")
print(data["nilai_posttest_simulasi"].describe())

print("\nDataset berhasil dibuat!")
print("Lokasi penyimpanan:", DATA_PATH)
print("\nCatatan: Seluruh data merupakan data simulasi.")