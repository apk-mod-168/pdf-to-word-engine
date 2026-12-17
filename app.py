import os
import tempfile
from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pdf2docx import Converter

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def hapus_file_sementara(paths: list):
    for p in paths:
        if os.path.exists(p):
            try:
                os.remove(p)
            except Exception:
                pass

@app.get("/")
def cek_status():
    return {"status": "Engine PDF to Word Aktif & Siap Pakai"}

@app.post("/convert")
async def konversi_pdf_ke_word(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    tmp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    tmp_pdf.write(await file.read())
    tmp_pdf.close()

    docx_path = tmp_pdf.name.replace(".pdf", ".docx")

    cv = Converter(tmp_pdf.name)
    cv.convert(docx_path)
    cv.close()

    background_tasks.add_task(hapus_file_sementara, [tmp_pdf.name, docx_path])

    nama_hasil = (file.filename or "dokumen.pdf").rsplit(".", 1)[0] + ".docx"
    return FileResponse(
        path=docx_path,
        filename=nama_hasil,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
