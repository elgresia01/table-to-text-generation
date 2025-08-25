# main.py
from dotenv import load_dotenv
import os
import time  # ⏱️ Untuk menghitung durasi
load_dotenv()  # Baca dari .env jika ada
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
import shutil
import pandas as pd  # Untuk "pd"
import traceback  # Untuk "traceback"

# Import fungsi model
from models.idT5_model import generate_with_idt5
from services.cloud_models import generate_with_tablegpt2, generate_with_gpt4

app = FastAPI(title="Table-to-Text API", description="API untuk Table-to-Text", root_path="/tabletotext-api")

# Middleware CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def extract_title_from_df(df):
    """
    Mengambil judul tabel dari baris pertama, kolom kedua.
    Jika tidak ada judul, kembalikan "Tabel Tanpa Judul".
    """
    try:
        title = df.columns[1].strip() if len(df.columns) > 1 else "Tabel Tanpa Judul"
        return title
    except Exception as e:
        print(f"⚠️ Gagal ekstrak judul tabel: {str(e)}")
        return "Judul tidak tersedia"
    

@app.get("/")
def home():
    return {"message": "Selamat datang di backend API"}

@app.post("/api/generate-description")
async def generate_description(
    model: str = Form(...),
    file: UploadFile = File(...),
    title: str = Form(""), 
    # xml_input: UploadFile = File(None)
    xml_input: UploadFile = Body(None, include_in_schema=False)  # Sembunyikan dari /docs
):
    print("📥 Model dipilih:", model)
    print("📁 Nama file:", file.filename)
    print("🔖 Judul tabel:", title or "(tidak ada)")

    # Validasi format file
    content_type_ok = file.content_type in [
        "text/csv",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    ]
    file_extension_ok = file.filename.lower().endswith(('.csv', '.xlsx', '.xls'))

    if not content_type_ok and not file_extension_ok:
        raise HTTPException(status_code=400, detail="Format file tidak didukung")

    # Simpan file sementara
    file_location = f"uploads/temp/{file.filename}"
    os.makedirs("uploads/temp", exist_ok=True)

    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    start_time = time.time()
    print(f"⏱️ Waktu mulai: {time.strftime('%Y-%m-%d %H:%M:%S')}")

    try:
        _, ext = os.path.splitext(file_location)
        df = None

        if ext == ".csv":
            df = pd.read_csv(file_location)
        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(file_location)
        else:
            raise ValueError("Format file tidak bisa dibaca.")

        df.columns = [str(col).strip() for col in df.columns]
        df.dropna(how='all', inplace=True)

        final_title = ""
        input_for_model = ""

        # if model == "idT5":
        #     # Gunakan XML-like jika tersedia
        #     if xml_input:
        #         contents = await xml_input.read()
        #         decoded_xml = contents.decode("utf-8").strip()
        #         if decoded_xml.startswith("<title>") and "<table>" in decoded_xml:
        #             input_for_model = decoded_xml
        #         else:
        #             input_for_model = f"<title>{title or extract_title_from_df(df)}</title><table>{' | '.join([f'{col}: {val}' for _, row in df.iterrows() for col, val in row.items()])}</table>"
        #     else:
        #         input_for_model = f"<title>{title or extract_title_from_df(df)}</title><table>{' | '.join([f'{col}: {val}' for _, row in df.iterrows() for col, val in row.items()])}</table>"
        # else:
        #     # Hanya gunakan title dari form untuk model lain
        #     # final_title = title
        #     # input_table_str = ""
        #     # for _, row in df.iterrows():
        #     #     for col in df.columns:
        #     #         cell_value = str(row[col]).strip()
        #     #         input_table_str += f"{col}: {cell_value} | "
        #     # input_table_str = input_table_str.rstrip(" | ")
        #     # input_for_model = f"<title>{final_title}</title><table>{input_table_str}</table>"
        #     input_for_model =""

        if model == "idT5":
            if xml_input:
                contents = await xml_input.read()
                decoded_xml = contents.decode("utf-8").strip()
                if decoded_xml.startswith("<title>") and "<table>" in decoded_xml:
                    input_for_model = decoded_xml
                else:
                    # fallback: buat format XML seperti di script.js
                    title = title or extract_title_from_df(df)
                    xml_str = f"<title>{title}</title><table><col_headers>"
                    for col in df.columns:
                        xml_str += f"<col_header>{col.strip()}</col_header>"
                    xml_str += "</col_headers>"
                    for _, row in df.iterrows():
                        xml_str += "<row>"
                        for col in df.columns:
                            cell_value = str(row[col]).strip()
                            xml_str += f"<cell>{cell_value}</cell>"
                        xml_str += "</row>"
                    xml_str += "</table>"
                    input_for_model = xml_str
            else:
                # Tidak ada xml_input → buat dari awal
                title = title or extract_title_from_df(df)
                xml_str = f"<title>{title}</title><table><col_headers>"
                for col in df.columns:
                    xml_str += f"<col_header>{col.strip()}</col_header>"
                xml_str += "</col_headers>"
                for _, row in df.iterrows():
                    xml_str += "<row>"
                    for col in df.columns:
                        cell_value = str(row[col]).strip()
                        xml_str += f"<cell>{cell_value}</cell>"
                    xml_str += "</row>"
                xml_str += "</table>"
                input_for_model = xml_str
        else:
            # Hanya gunakan title dari form untuk model lain
            # final_title = title
            # input_table_str = ""
            # for _, row in df.iterrows():
            #     for col in df.columns:
            #         cell_value = str(row[col]).strip()
            #         input_table_str += f"{col}: {cell_value} | "
            # input_table_str = input_table_str.rstrip(" | ")
            # input_for_model = f"<title>{final_title}</title><table>{input_table_str}</table>"
            input_for_model =""

        # Panggil model sesuai pilihan
        if model == "idT5":
            result = generate_with_idt5(file_location, table_string=input_for_model)
        elif model == "TableGPT2":
            result = await generate_with_tablegpt2(file_location, title=title)
        elif model == "GPT4.1":
            result = await generate_with_gpt4(file_location, title=title)
        else:
            raise HTTPException(status_code=400, detail="Model tidak dikenali.")

        end_time = time.time()
        duration = round(end_time - start_time, 2)
        print(f"✅ Hasil deskripsi dari {model}:\n{result}")
        print(f"⏱️ Durasi: {duration} detik")

        return {"description": result}

    except Exception as e:
        print("❌ Error saat memproses ", str(e))
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Error saat memproses data: {str(e)}")

    finally:
        if os.path.exists(file_location):
            os.remove(file_location)


@app.post("/api/test")
async def test_endpoint(model: str = Form(...), file: UploadFile = File(...)):
    return {
        "message": "File diterima via /api/test",
        "filename": file.filename,
        "content_type": file.content_type,
        "model": model
    }

# Jalankan server secara langsung (untuk development/testing)
# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=5503)