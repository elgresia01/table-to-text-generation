# 📊 Table-to-Text Generator

**Aplikasi Web untuk Menghasilkan Deskripsi Otomatis dari Tabel (CSV/XLSX)**  
Dikembangkan sebagai artefak skripsi oleh **Elgresia Egita Br Perangin-angin** (222112010)  
Program Studi: **Komputasi Statistik**, Politeknik Statistika STIS

---

## 🎯 **Deskripsi Proyek**

Aplikasi ini dirancang untuk **menghasilkan deskripsi otomatis dari data tabel** dalam format CSV atau XLSX. Proyek ini bertujuan untuk meningkatkan efisiensi penyajian data statistik, khususnya untuk instansi seperti **Badan Pusat Statistik (BPS)**.

Dengan memanfaatkan tiga model NLG, aplikasi ini mampu mengubah tabel menjadi paragraf deskriptif yang informatif dan mudah dipahami oleh pembaca non-teknis.

---

## 🔗 **Akses Aplikasi**

🌐 **Website**: [https://ds.stis.ac.id/tabletotext-api/](https://ds.stis.ac.id/tabletotext)  
📄 **Dokumentasi API**: [https://ds.stis.ac.id/tabletotext-api/docs](https://ds.stis.ac.id/tabletotext-api/docs)

---

## 🛠️ **Teknologi yang Digunakan**

| Komponen | Teknologi |
|--------|----------|
| **Frontend** | HTML, CSS, JavaScript (Vanilla) |
| **Styling** | Bootstrap Icons, Responsive Design |
| **Parsing File** | PapaParse (CSV), SheetJS (XLSX) |
| **Backend** | FastAPI (Python) |
| **Server** | Uvicorn |
| **Model AI** | PyTorch, Transformers, PEFT |
| **Cloud AI** | OpenAI API (GPT-4.1) |
| **Reverse Proxy** | Nginx |
| **Service Manager** | systemd |

---

## 🌐 **Fitur Utama**

- ✅ Upload file CSV/XLSX (drag & drop)
- ✅ Preview tabel langsung di browser
- ✅ Pemilihan model AI:
  - `idT5-BPS`: Model lokal hasil fine-tuning (cepat, ringan)
  - `TableGPT2`: Model lokal 7B parameter
  - `GPT-4.1`: Model cloud OpenAI (kualitas tinggi)
- ✅ Input judul tabel (opsional)
- ✅ Hasil deskripsi otomatis
- ✅ Salin ke clipboard & download sebagai `.txt`
- ✅ App responsif
- ✅ Validasi: format, ukuran (max 10MB), jumlah file (1)

---
