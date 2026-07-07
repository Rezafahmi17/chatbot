# EduMeta AI

EduMeta AI adalah chatbot pendamping belajar interaktif berbasis LLM yang dirancang khusus untuk mahasiswa dan calon Data Scientist. Dibangun menggunakan **Streamlit** dan didukung oleh **Google Gemini API**, EduMeta AI menawarkan pengalaman belajar yang personal, cerdas, dan responsif.

## Fitur Utama

- **Pendamping Belajar Spesifik**: Fokus pada topik Data Science, Python Programming, SQL & Database, Machine Learning, dan penyusunan Final Project.
- **Persona yang Dapat Disesuaikan**: Atur gaya bahasa chatbot (Santai, Formal Akademik, atau Langsung Praktik) dan format jawaban sesuai kenyamanan Anda.
- **Konfigurasi Parameter LLM**: Kontrol penuh atas parameter LLM seperti *Temperature*, *Top-p*, dan *Max Output Tokens* untuk menyesuaikan tingkat kreativitas dan panjang jawaban.
- **Fitur Memory & Rekomendasi**: Chatbot dapat mengingat konteks percakapan sebelumnya dan memberikan saran/rekomendasi langkah belajar selanjutnya.
- **Export Percakapan**: Unduh riwayat percakapan dalam format JSON untuk referensi belajar di masa mendatang.
- **RAG-lite Terintegrasi**: Memanfaatkan _knowledge base_ lokal sederhana (`data/knowledge_base.txt`) untuk memberikan jawaban yang lebih relevan dengan konteks materi yang disiapkan.

## Teknologi yang Digunakan

- **[Streamlit](https://streamlit.io/)**: Framework Python untuk membangun antarmuka web interaktif dengan cepat dan menarik.
- **[Google GenAI SDK](https://ai.google.dev/)**: Menghubungkan aplikasi dengan model bahasa besar (LLM) canggih dari Google (Gemini).
- **[Python-dotenv](https://pypi.org/project/python-dotenv/)**: Untuk mengelola _environment variables_ dan API Key dengan aman.

## Cara Menjalankan Proyek Secara Lokal

Ikuti langkah-langkah di bawah ini untuk menjalankan EduMate AI di perangkat Anda:

### 1. Prasyarat
Pastikan Anda sudah menginstal [Python](https://www.python.org/) (disarankan versi 3.9 ke atas).

### 2. Kloning Repositori
```bash
git clone https://github.com/Rezafahmi17/chatbot.git
cd chatbot
```

### 3. Buat Virtual Environment (Disarankan)
Sangat disarankan untuk menggunakan _virtual environment_ agar _dependencies_ proyek tidak bentrok.
```bash
python -m venv venv

# Aktivasi di Windows:
venv\Scripts\activate

# Aktivasi di Mac/Linux:
source venv/bin/activate
```

### 4. Instal Dependensi
Instal semua _library_ yang dibutuhkan melalui file `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 5. Konfigurasi API Key
Anda memerlukan **Gemini API Key** yang bisa didapatkan dari [Google AI Studio](https://aistudio.google.com/). 
- Buat sebuah file bernama `.env` di _root_ direktori proyek (sejajar dengan `app.py`).
- Tambahkan API Key Anda ke dalam file `.env` dengan format berikut:
  ```env
  GEMINI_API_KEY=masukkan_api_key_anda_di_sini
  ```

### 6. Jalankan Aplikasi
Jalankan aplikasi web Streamlit dengan perintah berikut:
```bash
streamlit run app.py
```
Aplikasi akan secara otomatis terbuka di _browser_ utama Anda (biasanya di `http://localhost:8501`).

## Struktur Direktori
```text
chatbot/
├── app.py                 # File skrip utama aplikasi Streamlit
├── requirements.txt       # Daftar library/dependensi Python
├── .env                   # Menyimpan secret API Key (harus dibuat manual)
├── .gitignore             # Konfigurasi pengabaian file untuk Git
└── data/
    └── knowledge_base.txt # Knowledge base untuk sistem RAG-lite
```

## Catatan
Proyek ini dikembangkan sebagai bagian dari _Final Project: LLM-Based Tools & Gemini API Integration_.
