from fastapi import APIRouter, File, UploadFile, HTTPException, Body
from fastapi.responses import JSONResponse
from app.utils.document_parser import process_document
from app.services.summarizer import generate_summary
from app.services.validator import validate_answer
from app.schemas.responses.summarize_res import SummarizeResponse
from app.schemas.requests.validate_req import ValidateRequest
from app.schemas.responses.validate_res import ValidateResponse

router = APIRouter()

@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_document(file: UploadFile = File(...)):
    """
    Endpoint utama untuk menerima file dokumen, mengekstrak teks, dan merangkumnya menggunakan BART.
    """
    filename = file.filename.lower()
    if not (filename.endswith('.pdf') or filename.endswith('.docx') or filename.endswith('.txt')):
        raise HTTPException(status_code=400, detail="Format file tidak didukung. Harap upload PDF, DOCX, atau TXT.")

    try:
        # 1. Ekstrak Teks
        file_bytes = await file.read()
        extracted_text = process_document(file_bytes, filename)
        original_len = len(extracted_text.split())

        if original_len < 10:
             raise ValueError("Teks di dalam dokumen terlalu pendek atau tidak terbaca.")

        # 2. Proses Summarization menggunakan BART
        summary_text = generate_summary(extracted_text)
        summary_len = len(summary_text.split())

        # 3. Kembalikan Response JSON
        return SummarizeResponse(
            status="success",
            message="Dokumen berhasil dirangkum secara mendetail.",
            filename=file.filename,
            original_text_length=original_len,
            summary_text_length=summary_len,
            summary_text=summary_text
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validate", response_model=ValidateResponse)
async def validate_user_answer(req: ValidateRequest):
    """
    Endpoint untuk memvalidasi jawaban user (Hypothesis) terhadap ringkasan (Premise).
    Digunakan oleh n8n setelah user memilih opsi jawaban di Telegram.
    """
    try:
        if not req.summary_text or not req.user_answer_text:
            raise ValueError("summary_text dan user_answer_text tidak boleh kosong.")
            
        result = validate_answer(req.summary_text, req.user_answer_text)
        
        return ValidateResponse(
            status="success",
            is_correct=result["is_correct"],
            confidence_score=result["confidence_score"],
            message=result["message"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
