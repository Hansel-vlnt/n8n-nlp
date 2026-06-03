from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from app.utils.document_parser import process_document
from app.services.summarizer import generate_summary
from app.services.validator import validate_answer
from app.schemas.responses.summarize_res import SummarizeResponse
from app.schemas.requests.validate_req import ValidateRequest
from app.schemas.responses.validate_res import ValidateResponse
from app.schemas.requests.save_questions_req import SaveQuestionsRequest
from app.utils.memory import save_summary, get_session_data, save_questions
from app.utils.question_parser import extract_chosen_option

router = APIRouter()

@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_document(
    file: UploadFile = File(...),
    chat_id: str = Form(...)
):
    """
    Endpoint utama untuk menerima file dokumen dan chat_id Telegram, 
    mengekstrak teks, dan merangkumnya menggunakan BART.
    Ringkasan kemudian otomatis disimpan di memori lokal.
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

        # 3. Simpan Ringkasan ke Database Memori Lokal
        save_summary(chat_id, summary_text)

        # 4. Kembalikan Response JSON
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

@router.post("/save_questions")
async def save_generated_questions(req: SaveQuestionsRequest):
    try:
        save_questions(req.chat_id, req.questions_text)
        return {"status": "success", "message": "Soal berhasil disimpan ke memori."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validate", response_model=ValidateResponse)
async def validate_user_answer(req: ValidateRequest):
    """
    Endpoint untuk memvalidasi jawaban user (Hypothesis).
    """
    try:
        if not req.chat_id or not req.user_answer_text:
            raise ValueError("chat_id dan user_answer_text tidak boleh kosong.")
            
        # Ambil data dari memori
        session_data = get_session_data(req.chat_id)
        summary_text = session_data.get("summary_text")
        questions_text = session_data.get("questions_text")
        
        if not summary_text or not questions_text:
            return ValidateResponse(
                status="error",
                is_correct=False,
                confidence_score=0.0,
                message="Sesi habis atau soal belum dibuat. Tolong kirim ulang file PDF-nya."
            )
            
        # Ekstrak kalimat dari opsi jawaban user (misal: "1. A")
        extracted_text = extract_chosen_option(questions_text, req.user_answer_text)
        
        if not extracted_text:
            return ValidateResponse(
                status="error",
                is_correct=False,
                confidence_score=0.0,
                message=f"Format tidak dikenali atau opsi tidak ditemukan. Pastikan mengetik dengan format '1. A' atau '2. C'. Teks yang diterima: {req.user_answer_text}"
            )
            
        # Validasi kalimat yang terekstrak dengan NLI (summary vs extracted_text)
        result = validate_answer(summary_text, extracted_text)
        
        # Tambahkan teks asli yang diekstrak ke message agar bisa dibaca n8n jika salah
        final_message = result["message"]
        if not result["is_correct"]:
            final_message = f"[Extracted: {extracted_text}] {final_message}"
        
        return ValidateResponse(
            status="success",
            is_correct=result["is_correct"],
            confidence_score=result["confidence_score"],
            message=final_message
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
