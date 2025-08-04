# services/cloud_models.py

import os
import pandas as pd
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import asyncio
from openai import OpenAI

# =======================
# TableGPT2 - Model Lokal
# =======================

# Muat model sekali saja saat server mulai
model_name_tablegpt = "tablegpt/TableGPT2-7B"
tokenizer_tablegpt = AutoTokenizer.from_pretrained(model_name_tablegpt)
device_tablegpt = "cuda" if torch.cuda.is_available() else "cpu"
dtype_tablegpt = torch.float16 if torch.cuda.is_available() else torch.float32
model_tablegpt = None



def dataframe_to_table_prompt(df):
    return "<tab>\n" + df.to_string(index=False) + "\n</tab>"

prompt_template = """
Berikut adalah contoh data tabel dan deskripsi deskriptifnya:

Tabel 1:
<tab>
Jenis Akomodasi  Jumlah Hotel dan Akomodasi Lainnya (Unit) pada Tahun 2016 
Bintang 1                                      4
Bintang 2                                      8
Bintang 3                                     16
Bintang 4                                      8
Bintang 5                                      3
Bintang                                        39
Akomodasi Lainnya                              138
Seluruh Akomodasi                              177
</tab>

Deskripsi 1:
Pada tahun 2016, jumlah hotel bintang 1 sebanyak 4 unit, hotel bintang 2 sebanyak 8 unit, hotel bintang 3 sebanyak 16 unit, hotel bintang 4 sebanyak 8 unit, hotel bintang 5 sebanyak 3 unit, hotel bintang sebanyak 39 unit, dan akomodasi lainnya sebanyak 138 unit. Dengan demikian, seluruh akomodasi pada tahun 2016 sebanyak 177 unit.

Tabel 2:
<tab>
Kota             Indeks Pembangunan Manusia Tahun 2022
KOTA SIBOLGA                                      74,74
KOTA TANJUNG BALAI                                69,86
KOTA PEMATANGSIANTAR                              79,70
KOTA TEBING TINGGI                                76,17
KOTA MEDAN                                        81,76
KOTA BINJAI                                       76,95
KOTA PADANGSIDIMPUAN                              76,05
KOTA GUNUNGSITOLI                                 70,23
</tab>

Deskripsi 2:
Pada tahun 2022, Indeks Pembangunan Manusia (IPM) di Kota Sibolga sebesar 74,74, di Kota Tanjung Balai sebesar 69,86, di Kota Pematangsiantar sebesar 79,70, di Kota Tebing Tinggi sebesar 76,17, di Kota Medan sebesar 81,76, di Kota Binjai sebesar 76,95, di Kota Padangsidimpuan sebesar 76,05, dan di Kota Gunungsitoli sebesar 70,23.

Tabel 3:
<tab>
Media Mengakses Internet           Persentase Rumah Tangga yang Pernah Mengakses Internet dalam 3 Bulan Terakhir Menurut Media Akses Tahun 2023
Komputer                                                 3,86
Laptop                                                   13,94
Telepon Seluler                                          99,32
Lainnya                                                  0,49
</tab>

Deskripsi 3:
Pada tahun 2023, persentase rumah tangga yang pernah mengakses internet melalui komputer sebesar 3,86%, laptop sebesar 13,94%, telepon seluler sebesar 99,32%, dan media lainnya sebesar 0,49%.

---

Sekarang, diberikan data tabel berikut:

{table_info}

{title_section}

Question: {user_question}
"""

question = "Berikan deskripsi deskriptif dari setiap data pada tabel dalam bentuk satu paragraf yang efektif. Jangan lakukan perbandingan dan jangan lakukan analisis tambahan"


# =============================
# Fungsi generate_with_tablegpt2
# =============================

def load_model_tablegpt2():
    """
    Muat model TableGPT2 jika belum dimuat.
    Sekarang hanya memuat sekali selama lifecycle aplikasi.
    """
    global model_tablegpt, tokenizer_tablegpt

    if model_tablegpt is not None and tokenizer_tablegpt is not None:
        return  # Sudah dimuat, tidak perlu muat lagi

    print(f"🔹 Memuat model TableGPT2 di {device_tablegpt.upper()}...")

    try:
        tokenizer_tablegpt = AutoTokenizer.from_pretrained(model_name_tablegpt)
        model_tablegpt = AutoModelForCausalLM.from_pretrained(
            model_name_tablegpt,
            torch_dtype=dtype_tablegpt,
            device_map="auto"
        )
        print("✅ Model TableGPT2 berhasil dimuat!")
    except Exception as e:
        raise RuntimeError(f"Gagal memuat model TableGPT2: {str(e)}")


async def generate_with_tablegpt2(file_path, title=""):
    """
    Generate deskripsi otomatis menggunakan model lokal TableGPT2.
    Jika title diisi, masukkan ke dalam prompt.
    """
    load_model_tablegpt2()  # Sekarang hanya memuat sekali

    try:
        _, ext = os.path.splitext(file_path)

        # Baca file sesuai ekstensinya
        if ext.lower() == ".csv":
            df = pd.read_csv(file_path).head(20)
        elif ext.lower() in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path).head(20)
        else:
            raise ValueError("Format file tidak didukung")

        table_info = dataframe_to_table_prompt(df)
        title_section = f"dengan judul tabel: {title}" if title.strip() else ""


        full_prompt = prompt_template.format(
            table_info=table_info,
            title_section=title_section,
            user_question=question
        )

        messages = [
            {"role": "system", "content": "You are an expert in generating textual descriptions from tables."},
            {"role": "user", "content": full_prompt},
        ]

        text = tokenizer_tablegpt.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        model_inputs = tokenizer_tablegpt([text], return_tensors="pt").to(model_tablegpt.device)

        generated_ids = model_tablegpt.generate(
            **model_inputs,
            max_new_tokens=256,
            temperature=0.7,
            top_k=50,
            top_p=0.9,
            do_sample=True
        )

        generated_ids = [
            output_ids[len(input_ids):]
            for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
        ]
        generated_text = tokenizer_tablegpt.batch_decode(generated_ids, skip_special_tokens=True)[0]
        #print("✅ Hasil deskripsi dari TableGPT2:", generated_text)
        return generated_text.strip()

    except Exception as e:
        raise Exception(f"Error saat memproses dengan TableGPT2: {str(e)}")


# =============================
# Fungsi generate_with_gpt4
# =============================

client_openai = None

def init_openai_client():
    """
    Inisiasi client OpenAI.
    Membaca API key dari environment variable.
    """
    global client_openai
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY belum diset")
    client_openai = OpenAI(api_key=api_key)


async def generate_with_gpt4(file_path, title=""):
    """
    Generate deskripsi otomatis menggunakan OpenAI GPT-4.1.
    Jika title diisi, masukkan ke dalam prompt.
    """
    global client_openai
    if client_openai is None:
        init_openai_client()

    try:
        _, ext = os.path.splitext(file_path)

        # Baca file CSV/XLSX
        if ext.lower() == ".csv":
            df = pd.read_csv(file_path).head(20)
        elif ext.lower() in [".xlsx", ".xls"]:
            df = pd.read_excel(file_path).head(20)
        else:
            raise ValueError("Format file tidak didukung")

        table_info = dataframe_to_table_prompt(df)

        # Gunakan title dari form jika tersedia
        title_section = ""
        if title.strip():
            title_section = f"\n\nTabel ini adalah '{title}'."

        full_prompt = prompt_template.format(
            table_info=table_info,
            title_section=title_section,
            user_question=question
        )

        print("🧠 Mengirim ke OpenAI...")
        response = client_openai.chat.completions.create(
            model="gpt-4.1",
            messages=[
                {"role": "system", "content": "You are an expert in generating textual descriptions from tables."},
                {"role": "user", "content": full_prompt},
            ],
            temperature=0.7,
            max_tokens=300
        )

        generated_text = response.choices[0].message.content.strip()
        return generated_text

    except Exception as e:
        print(f"❌ Error saat generate deskripsi dari GPT-4.1: {str(e)}")
        return f"Gagal menghasilkan deskripsi: {str(e)}"