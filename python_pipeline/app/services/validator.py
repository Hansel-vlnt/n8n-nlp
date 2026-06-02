import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Loading NLI Validator model on {device}...")

# Model NLI berakurasi tinggi: cross-encoder/nli-deberta-v3-base
MODEL_NAME = "cross-encoder/nli-deberta-v3-base"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME).to(device)

def validate_answer(summary_text: str, user_answer_text: str) -> dict:
    """
    Memvalidasi jawaban user menggunakan model NLI.
    Label untuk DeBERTa-v3: 0 = Contradiction, 1 = Entailment, 2 = Neutral
    """
    try:
        # DeBERTa-v3 memiliki limit max token sekitar 512. Jika summary_text lebih panjang, 
        # kita harus batasi agar tidak crash, tapi pastikan hypothesis tetap muat.
        features = tokenizer(
            summary_text, 
            user_answer_text, 
            padding=True, 
            truncation="only_first", # Potong summary jika terlalu panjang, pertahankan jawaban user
            max_length=512, 
            return_tensors="pt"
        ).to(device)
        
        with torch.no_grad():
            scores = model(**features).logits
            
        # Menggunakan softmax untuk mendapatkan probabilitas 0-1
        probs = torch.nn.functional.softmax(scores, dim=1)[0].cpu().tolist()
        
        # Mapping index label
        score_contradiction = probs[0]
        score_entailment = probs[1]
        score_neutral = probs[2]
        
        # Keputusan: Benar jika entailment lebih mendominasi dibandingkan yang lain
        is_correct = score_entailment > score_contradiction and score_entailment > score_neutral
        
        if is_correct:
            message = "Jawaban Tepat (Sesuai dengan fakta di dalam dokumen)"
        else:
            if score_contradiction > score_neutral:
                message = "Jawaban Salah (Bertentangan dengan fakta di dalam dokumen)"
            else:
                message = "Jawaban Salah (Informasi tersebut tidak ditemukan atau netral)"
                
        return {
            "is_correct": bool(is_correct),
            "confidence_score": float(score_entailment),
            "message": message
        }
        
    except Exception as e:
        print(f"Error pada saat validasi NLI: {e}")
        return {
            "is_correct": False,
            "confidence_score": 0.0,
            "message": f"Error dalam proses NLP: {str(e)}"
        }
