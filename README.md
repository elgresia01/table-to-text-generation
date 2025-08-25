# 📊 Table-to-Text Generation

Dibangun sebagai artifact skripsi oleh:

<small>
<strong>NIM:</strong> 222112010<br>
<strong>Nama:</strong> Elgresia Egita Br Perangin-angin<br>
<strong>Judul Skripsi:</strong> Table-to-Text Generation untuk Otomatisasi Tabel Dinamis BPS<br>
<strong>Dosen Pembimbing:</strong> Dr. Eng. Lya Hulliyyatus Suadaa, S.S.T., M.T.
</small>

---

## 🎯 **Deskripsi Artifact**

Aplikasi **Table-to-Text Generation** adalah aplikasi berbasis web yang dirancang untuk **menghasilkan deskripsi otomatis dari tabel** (CSV/XLSX) melalui integrasi tiga model yang dikembangkan, yaitu idT5-BPS, TableGPT2, dan GPT-4.1. Aplikasi ini dibangun dengan frontend HTML, CSS, dan JavaScript, dengan dukungan library seperti PapaParse untuk parsing CSV, XLSX.js untuk file Excel, serta Bootstrap Icons untuk elemen visual. Antarmuka responsif mendukung fitur unggah file, pengisian judul tabel (opsional), pemilihan model deskripsi, preview tabel, dan tampilan hasil generate model. Fitur tambahan meliputi validasi file, indikator loading, scroll otomatis ke hasil, serta fallback deskripsi jika API tidak aktif. Pada sisi backend, aplikasi ini menggunakan FastAPI dengan Uvicorn sebagai ASGI server untuk performa tinggi. Inferensi model dijalankan menggunakan library Transformers dan PEFT, serta terintegrasi dengan OpenAI API untuk memanfaatkan GPT-4.1. Proses deployment memanfaatkan Nginx sebagai reverse proxy dengan dukungan HTTPS dan load balancing, serta systemd agar layanan dapat berjalan otomatis sebagai service. Dengan integrasi teknologi ini, aplikasi Table-to-Text Generation menjadi solusi inovatif untuk menghasilkan deskripsi otomatis dari tabel dinamis BPS, sehingga dapat meningkatkan pemahaman serta efisiensi dalam penyajian data di BPS.

---

## 🔗 **Akses Aplikasi**

🌐 **Website**: [https://ds.stis.ac.id/tabletotext](https://ds.stis.ac.id/tabletotext)  
📄 **Dokumentasi API**: [https://ds.stis.ac.id/tabletotext-api/docs](https://ds.stis.ac.id/tabletotext-api/docs)

---

## 🌐 **Struktur Folder Project**


---
