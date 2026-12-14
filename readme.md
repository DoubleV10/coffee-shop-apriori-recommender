# ☕ Sistem Rekomendasi Paket Menu Coffee Shop (Apriori & CRISP-DM)

Aplikasi web interaktif berbasis **Python Streamlit** untuk memberikan rekomendasi paket menu pendamping (*cross-selling* / *bundling*) secara otomatis kepada kasir gerai *Coffee Shop* menggunakan algoritma **Association Rule Mining (Apriori)**.

Proyek ini dikembangkan sebagai bagian dari Tugas Besar Mata Kuliah **Machine Learning** dengan menerapkan tahapan kerangka kerja **Cross-Industry Standard Process for Data Mining (CRISP-DM)** pada dataset publik Kaggle *Coffee Shop Sales*.

---

## 👤 Identitas Pengembang
* **Nama:** Ahmad Thamrin Assya'bani
* **NPM:** 202343501469
* **Program Studi:** Teknik Informatika
* **Institusi:** Universitas Indraprasta PGRI (2026)

---

## 📊 Ringkasan Metodologi & Model

### 1. Dataset & Pra-Pemrosesan (*Data Understanding & Preparation*)
* **Sumber Data:** Kaggle — `Coffee Shop Sales.xlsx` (`149.116` baris transaksi dari 3 cabang gerai).
* **Pembentukan Keranjang (*Basket Grouping*):** Transaksi dikelompokkan berdasarkan kombinasi `transaction_date`, `transaction_time`, dan `store_location`, menghasilkan `116.790` keranjang unik dan `28.973` keranjang multi-item (`>= 2` jenis produk berbeda dari total `29` jenis menu).
* **Validasi Generalisasi:** Data dibagi menjadi **80% Data Latih (`23.178` keranjang)** dan **20% Data Uji (`5.795` keranjang)** menggunakan *One-Hot Encoding* matriks biner.

### 2. Pemodelan & Evaluasi (*Modeling & Goodfit Diagnosis*)
Eksperimen dilakukan di Google Colab menggunakan pustaka `mlxtend` dengan membandingkan algoritma **Apriori** dan **FP-Growth** serta melakukan *hyperparameter tuning* pada `min_support` dan `min_confidence`:

| Skenario Parameter | Min. Support | Min. Confidence | Train Confidence | Test Confidence | Gap (Selisih) | Train Lift | Status Diagnosis |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Skenario 1 (Longgar)** | `0.005` | `0.15` | `0.3902` | `0.3859` | `0.0043` | `1.6415` | *Underfitting / High Noise* |
| **Skenario 2 (Optimal)** | **`0.015`** | **`0.35`** | **`0.4990`** | **`0.4970`** | **`0.0020`** | **`1.6562`** | **Goodfit (Model Terpilih)** |
| **Skenario 3 (Ketat)** | `0.050` | `0.65` | `0.9957` | `0.9922` | `0.0035` | `3.1685` | *Over-pruning* (Terlalu Kaku) |

* **Model Terpilih:** **Apriori (Skenario 2)** dipilih karena memiliki selisih performa terkecil antara data latih dan data uji ($\Delta = 0.0020$), waktu eksekusi sangat cepat ($\approx 0.0\text{ detik}$), serta mampu menangkap aturan *cross-selling* yang seimbang antara minuman dan *pastry* (seperti `Brewed Green tea -> Scone` dan `Regular syrup -> Barista Espresso`).

---

## 📁 Struktur Repositori

```text
coffee-shop-apriori-recommender/
├── app.py                      # Kode utama aplikasi web & User Interface (Streamlit)
├── model_apriori_coffee.pth    # Artefak model terlatih berisi aturan asosiasi & daftar 29 menu
├── requirements.txt            # Daftar dependensi pustaka Python
└── README.md                   # Dokumentasi proyek
```

---

## 🚀 Cara Menjalankan Aplikasi di Lokal

1. **Clone repositori ini atau unduh seluruh file dalam satu folder:**
   ```bash
   git clone https://github.com/username-anda/coffee-shop-apriori-recommender.git
   cd coffee-shop-apriori-recommender
   ```

2. **Instal seluruh dependensi yang dibutuhkan:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan aplikasi Streamlit:**
   ```bash
   python -m streamlit run app.py
   ```

4. **Akses antarmuka aplikasi** melalui browser di alamat `http://localhost:8501`.

---

## 🖥️ Fitur Antarmuka Pengguna (UI)
* **Input Pesanan Interaktif:** Mendukung penambahan dari 29 menu tersedia, dilengkapi panel gulir (*scrollable container*) untuk meninjau dan membatalkan item pesanan secara cepat.
* **Filter Tingkat Aturan:** Opsi untuk menampilkan khusus aturan ketat *Goodfit* (`Confidence >= 35%`) maupun aturan eksplorasi pendamping.
* **Rekomendasi Otomatis Kasir:** Menampilkan saran penawaran utama beserta tabel metrik lengkap (`Confidence (%)`, `Lift Ratio`, dan `Support (%)`).