from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from app.utils.document_parser import process_document
from app.services.summarizer import generate_summary
from app.services.validator import validate_multiple_choice
from app.schemas.responses.summarize_res import SummarizeResponse
from app.schemas.requests.validate_req import ValidateRequest
from app.schemas.responses.validate_res import ValidateResponse
from app.schemas.requests.save_questions_req import SaveQuestionsRequest
from app.utils.memory import save_summary, get_session_data, save_questions, _load_memory
from app.utils.question_parser import extract_all_options, parse_user_answer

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

from app.utils.memory import save_last_wrong_answer
from app.schemas.responses.feedback_res import FeedbackContextResponse

@router.get("/feedback_context/{chat_id}", response_model=FeedbackContextResponse)
async def get_feedback_context(chat_id: str):
    """
    Endpoint untuk n8n mengambil konteks saat user mengetik 'MENGAPA'
    """
    try:
        data = _load_memory()
        chat_str = str(chat_id)
        if chat_str not in data or "last_wrong_answer" not in data[chat_str]:
            raise HTTPException(status_code=404, detail="Tidak ada rekam jejak kesalahan terakhir.")
            
        mem = data[chat_str]
        wrong_info = mem["last_wrong_answer"]
        
        return FeedbackContextResponse(
            status="success",
            summary_text=mem.get("summary_text", ""),
            questions_text=mem.get("questions_text", ""),
            wrong_question_num=wrong_info["question_num"],
            wrong_chosen_letter=wrong_info["chosen_letter"],
            correct_letter=wrong_info["best_letter"],
            wrong_option_text=wrong_info["option_text"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/validate", response_model=ValidateResponse)
async def validate_user_answer(req: ValidateRequest):
    """
    Endpoint untuk memvalidasi jawaban user (Hypothesis).
    Validasi secara komparatif: NLI menilai A, B, C, D dan mencari skor tertinggi.
    """
    try:
        data = _load_memory()
        chat_str = str(req.chat_id)
        if chat_str not in data or "summary_text" not in data[chat_str] or "questions_text" not in data[chat_str]:
            raise HTTPException(status_code=404, detail="Memori tidak ditemukan. Harap upload PDF dan *generate* soal terlebih dahulu.")
            
        summary_text = data[chat_str]["summary_text"]
        questions_text = data[chat_str]["questions_text"]
        
        # Ekstrak nomor soal dan opsi (misal: "1", "C")
        question_num, chosen_letter = parse_user_answer(req.user_answer_text)
        
        if not question_num or not chosen_letter:
            return ValidateResponse(
                status="success",
                is_correct=False,
                confidence_score=0.0,
                message="Format tidak dikenali. Pastikan mengetik dengan format '1. A' atau '2. C'.",
                summary_text=summary_text,
                questions_text=questions_text
            )
            
        # Ambil teks pertanyaan dan keempat teks opsi
        question_string, all_options = extract_all_options(questions_text, question_num)
        
        # Evaluasi komparatif NLI
        result = validate_multiple_choice(summary_text, question_string, all_options, chosen_letter)
        
        if not result["is_correct"]:
            # Simpan data kesalahan ke memori
            save_last_wrong_answer(chat_str, {
                "question_num": question_num,
                "chosen_letter": chosen_letter,
                "best_letter": result["best_letter"],
                "option_text": all_options.get(chosen_letter, "")
            })
            
            # Ubah message menjadi singkat
            result["message"] = f"❌ Jawaban Salah! Opsi yang benar adalah {result['best_letter']}. Ketik 'MENGAPA' jika kamu butuh penjelasan."
        
        return ValidateResponse(
            status="success",
            is_correct=result["is_correct"],
            confidence_score=result["confidence_score"],
            message=result["message"],
            summary_text=summary_text,
            questions_text=questions_text
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
