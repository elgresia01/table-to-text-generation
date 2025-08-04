# models/idT5_model.py

import os
import torch
import pandas as pd
from transformers import T5Tokenizer, T5ForConditionalGeneration
from peft import get_peft_model, LoraConfig


# Global variables
tokenizer = None
model = None
device = "cuda" if torch.cuda.is_available() else "cpu"

# Load tokenizer and model once at startup
def load_model_idt5():
    global tokenizer, model

    if tokenizer is not None and model is not None:
        return  # Already loaded

    print(f"🔹 Memuat model idT5 di {device.upper()}...")

    try:
        # Load tokenizer with legacy=False
        tokenizer = T5Tokenizer.from_pretrained('muchad/idt5-base', legacy=False)
        tokenizer.add_special_tokens({
            'additional_special_tokens': [
                '<title>', '</title>',
                '<table>', '</table>',
                '<cell>', '</cell>',
                '<row>', '</row>',
                '<col_header>', '</col_header>'
            ]
        })

        # Load base model
        model = T5ForConditionalGeneration.from_pretrained("muchad/idt5-base")
        model.resize_token_embeddings(len(tokenizer))

        # Apply LoRA configuration
        peft_config = LoraConfig(
            task_type="SEQ_2_SEQ_LM",
            r=8,
            lora_alpha=32,
            target_modules=["q", "v"],
            lora_dropout=0.01,
        )
        model = get_peft_model(model, peft_config)

        # Load trained weights
        model_path = '/opt/elgres/FINE TUNING/modelBPS/best_model_final/idT5-base_LoRA_best.pth'
        model.load_state_dict(torch.load(model_path))
        model.to(device)
        model.eval()

        print("✅ Model idT5 berhasil dimuat!")

    except Exception as e:
        raise RuntimeError(f"Gagal memuat model idT5: {str(e)}")


# Helper: Convert DataFrame to table string in desired format
# def dataframe_to_table_string(df):
#     """
#     Konversi DataFrame menjadi format string seperti:
#     Kecamatan: Kedungkandang | Jumlah Industri: 96 | ...
#     """
#     title = df.columns[1].strip() if len(df.columns) > 1 else "Tabel Tanpa Judul"
#     rows = []
#     for _, row in df.iterrows():
#         for col in df.columns:
#             cell_value = str(row[col]).strip()
#             rows.append(f"{col}: {cell_value}")
#     return " | ".join(rows)


def generate_with_idt5(file_path, table_string=None):
    """
    Generate deskripsi otomatis dari file CSV/XLSX menggunakan model idT5.
    Jika table_string tersedia, gunakan sebagai input langsung.
    """

    global tokenizer, model

    if tokenizer is None or model is None:
        load_model_idt5()

    try:
        if table_string is None:
            _, ext = os.path.splitext(file_path)
            if ext == '.csv':
                df = pd.read_csv(file_path)
            elif ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                raise ValueError("Format file tidak didukung")

            df.columns = [str(col).strip() for col in df.columns]
            df.dropna(how='all', inplace=True)

            title = extract_title_from_df(df)
            # 🔁 Buat format XML seperti di script.js
            xml_str = f"<title>{title}</title><table><col_headers>"
            for col in df.columns:
                xml_str += f"<col_header>{col}</col_header>"
            xml_str += "</col_headers>"

            for _, row in df.iterrows():
                xml_str += "<row>"
                for col in df.columns:
                    cell_value = str(row[col]).strip()
                    xml_str += f"<cell>{cell_value}</cell>"
                xml_str += "</row>"

            xml_str += "</table>"
            input_text = xml_str
        else:
            input_text = table_string

        inputs = tokenizer(input_text, return_tensors="pt").to(device)
        outputs = model.generate(
            **inputs,
            max_new_tokens=256,
            num_beams=5,
            early_stopping=True,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id
        )

        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True).strip()
        return generated_text

    except Exception as e:
        raise Exception(f"Error saat memproses file {file_path}: {str(e)}")


def extract_title_from_df(df):
    """
    Ambil judul dari baris pertama, kolom kedua.
    """
    try:
        return str(df.iloc[0, 1]).strip() if len(df.columns) > 1 else "Judul tidak tersedia"
    except Exception as e:
        return "Judul tidak tersedia"