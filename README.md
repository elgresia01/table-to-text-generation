# 📊 Table-to-Text Generation

Dibangun sebagai artifact skripsi oleh:

<small>
<strong>NIM                 :</strong> 222112010<br>
<strong>Nama                :</strong> Elgresia Egita Br Perangin-angin<br>
<strong>Judul Skripsi       :</strong> Table-to-Text Generation untuk Otomatisasi Tabel Dinamis BPS<br>
<strong>Dosen Pembimbing    :</strong> Dr. Eng. Lya Hulliyyatus Suadaa, S.S.T., M.T.
</small>

---

## 🎯 **Deskripsi**

Aplikasi **Table-to-Text Generation** adalah aplikasi berbasis web yang dirancang untuk **menghasilkan deskripsi otomatis dari tabel** (CSV/XLSX) melalui integrasi tiga model yang dikembangkan, yaitu idT5-BPS, TableGPT2, dan GPT-4.1. Aplikasi ini dibangun dengan frontend HTML, CSS, dan JavaScript, dengan dukungan library seperti PapaParse untuk parsing CSV, XLSX.js untuk file Excel, serta Bootstrap Icons untuk elemen visual. Antarmuka responsif mendukung fitur unggah file, pengisian judul tabel (opsional), pemilihan model deskripsi, preview tabel, dan tampilan hasil generate model. Fitur tambahan meliputi validasi file, indikator loading, scroll otomatis ke hasil, serta fallback deskripsi jika API tidak aktif. Pada sisi backend, aplikasi ini menggunakan FastAPI dengan Uvicorn sebagai ASGI server untuk performa tinggi. Inferensi model dijalankan menggunakan library Transformers dan PEFT, serta terintegrasi dengan OpenAI API untuk memanfaatkan GPT-4.1. Proses deployment memanfaatkan Nginx sebagai reverse proxy dengan dukungan HTTPS dan load balancing, serta systemd agar layanan dapat berjalan otomatis sebagai service. Dengan integrasi teknologi ini, aplikasi Table-to-Text Generation menjadi solusi inovatif untuk menghasilkan deskripsi otomatis dari tabel dinamis BPS, sehingga dapat meningkatkan pemahaman serta efisiensi dalam penyajian data di BPS.

---

## 🔗 **Akses Aplikasi**

🌐 **Website**: [https://ds.stis.ac.id/tabletotext](https://ds.stis.ac.id/tabletotext)  
📄 **Dokumentasi API**: [https://ds.stis.ac.id/tabletotext-api/docs](https://ds.stis.ac.id/tabletotext-api/docs)

---

## 🌐 **Struktur Folder Project**

Berikut adalah struktur folder project beserta penjelasannya:

```plaintext
.
├── assets/                                   # File untuk tampilan ui web
│   └── img/                                  # Gambar-gambar yang digunakan di frontend
│       ├── berakhhlak-melayani-bangsa.png    # Logo
│       └── bps.png                           # Logo Badan Pusat Statistik (BPS)
├── backend/                                  # Backend berbasis FastAPI untuk pemrosesan data dan inferensi
│   ├── __pycache__/                          # File cache Python
│   ├── models/                               # model lokal
│   │   ├── __pycache__/                      # Cache Python
│   │   └── idT5_model.py                     # Generate model idT5-BPS
│   ├── services/                             # Integrasi dengan model eksternal
│   │   ├── __pycache__/                      # Cache Python
│   │   └── cloud_models.py                   # Generate model GPT-4.1 dan TableGPT2
│   ├── uploads/                              # Penyimpanan sementara file yang diunggah
│   │   └── temp/                             # Direktori temp file CSV/XLSX sebelum diproses
│   ├── __init__.py                           # Inisialisasi paket Python
│   ├── .env                                  # File konfigurasi (API key untuk OpenAI)
│   └── main.py                               # File utama FastAPI
├── pembangunan_dataset/                      # Pembangunan dataset
│   ├── automatic_evaluation_parafrasa.csv    # Hasil evaluasi otomatis kualitas parafrase
│   ├── Generate_Deskripsi_Template_Based.ipynb      # Pembuatan deskripsi berbasis template
│   ├── human_evaluation_dataset.xlsx         # Sampel dataset hasil augmentasi dan hasil evaluasinya oleh evaluator
│   ├── Paraphrase_Deskripsi_[FIX].ipynb      # augmentasi data dengan paraphrasing model GPT-4o mini
│   ├── preprocess_dataset.ipynb              # Pembersihan dan rekayasa fitur
│   ├── Preprocessing_Data_Test_Scenario_Case.ipynb  # Preprocessing data scenario testing
│   ├── Ringkasan_Statistik_Dataset.ipynb     # Analisis statistik dataset
│   ├── translate_statista.ipynb              # Translasi dataset Statista
│   └── translate.ipynb                       # Lanjutan Translasi statista 
├── pengembangan_eval_model/                  # Pengembangan, pelatihan, dan evaluasi model
│   ├── custom_tokenizer/                     # Penambahan special token
│   ├── dataset/                              # dataset BPS yang telah dibangun dan hasil generate model TableGPT2 dan GPT-4.1
│   ├── FINE TUNING/                          # Proses fine-tuning model idT5
│   │   ├── generation_text/                  # Hasil teks dari inferensi model idT5 yang di fine-tuning
│   │   ├── modelBPS/                         # Model hasil fine-tuning disimpan di sini
│   │   ├── [fix]_paired_dataset_test_scenario.jsonl  # Dataset untuk scenario testing
│   │   ├── [fix]_test_dataset_BPS.jsonl      # Dataset uji BPS
│   │   ├── [fix]_test_dataset_statista.jsonl # Dataset uji Statista
│   │   ├── [fix]_test_merged.jsonl           # Dataset uji gabungan (BPS + Statista)
│   │   ├── [fix]_train_dataset_BPS.jsonl     # Dataset pelatihan BPS
│   │   ├── [fix]_train_dataset_statista.jsonl      # Dataset pelatihan Statista
│   │   ├── [fix]_train_merged.jsonl          # Dataset pelatihan gabungan
│   │   ├── [fix]_validation_dataset_BPS.jsonl      # Dataset validasi BPS
│   │   ├── [fix]_validation_dataset_statista.jsonl # Dataset validasi Statista
│   │   ├── [fix]_validation_merged.jsonl     # Dataset validasi gabungan
│   │   ├── generation_text.txt               # Hasil generasi model idT5 tanpa fine-tuning
│   │   ├── idT5_base_test_scenario_case.ipynb      # Proses generate scenario testing dengan model idT5-BPS
│   │   ├── idT5_base_merged.ipynb            # Fine-tuning model pada dataset gabungan dan evaluasinya
│   │   ├── idT5_base_statista.ipynb          # Fine-tuning model pada dataset Statista dan evaluasinya
│   │   ├── idT5_base.ipynb                   # Fine-tuning model pada dataset BPS dan evaluasinya
│   │   ├── test_dataset_BPS_parent_only.jl   # Dataset uji BPS (untuk keperluan eval metrik PARENT)
│   │   ├── test_dataset_merged_parent.jl     # Dataset uji gabungan (untuk keperluan eval metrik PARENT)
│   │   ├── test_dataset_statista_parent_only.jl     # Dataset uji Statista (untuk keperluan eval metrik PARENT)
│   │   ├── testing_references_merged.txt     # Referensi ground truth untuk evaluasi (gabungan)
│   │   ├── testing_references_statista.txt   # Referensi ground truth untuk evaluasi (statista)
│   │   └── testing_references.txt            # Referensi ground truth untuk evaluasi (bps)
│   ├── statista/                             # Dataset Statista dan translasinya
│   ├── gpt4_1.ipynb                          # Generate model GPT-4.1 dan evaluasinya
│   ├── tablegpt2.ipynb                       # Generate model TableGPT2 dan evaluasinya
├── Dokumentasi Panduan Penggunaan Artefak.pdf      # Panduan penggunaan
├── index.html                                # Halaman utama aplikasi (frontend)
├── README.md                                 # Dokumentasi project
├── script.js                                 # Logika interaksi frontend
└── styles.css                                # Styling tampilan web (desain responsif)