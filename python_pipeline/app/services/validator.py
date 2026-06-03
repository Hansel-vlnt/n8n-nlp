import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Loading NLI Validator model on {device}...")

# Model NLI berakurasi tinggi: cross-encoder/nli-deberta-v3-base
MODEL_NAME = "cross-encoder/nli-deberta-v3-base"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME).to(device)

def validate_multiple_choice(summary_text: str, question_string: str, options: dict, chosen_letter: str) -> dict:
    """
    Memvalidasi jawaban user secara komparatif dengan model NLI.
    Mengevaluasi semua opsi (A, B, C, D) dan mencari skor Entailment tertinggi.
    """
    if not options or chosen_letter not in options:
        return {
            "is_correct": False,
            "confidence_score": 0.0,
            "message": "Format tidak dikenali atau opsi tidak ditemukan dalam memori."
        }
        
    try:
        best_letter = None
        max_entailment = -1.0
        scores_dict = {}
        
        # Evaluasi setiap opsi menggunakan NLI
        for letter, option_text in options.items():
            # Gabungkan pertanyaan dan opsi jawaban menjadi satu kalimat utuh
            hypothesis = f"Question: {question_string} Answer: {option_text}"
            
            features = tokenizer(
                summary_text, 
                hypothesis, 
                padding=True, 
                truncation="only_first",
                max_length=512, 
                return_tensors="pt"
            ).to(device)
            
            with torch.no_grad():
                scores = model(**features).logits
                
            probs = torch.nn.functional.softmax(scores, dim=1)[0].cpu().tolist()
            score_entailment = probs[1]
            scores_dict[letter] = score_entailment
            
            if score_entailment > max_entailment:
                max_entailment = score_entailment
                best_letter = letter
                
        user_score = scores_dict.get(chosen_letter, 0.0)
        is_correct = (chosen_letter == best_letter)
        
        if is_correct:
            message = f"Jawaban Tepat! Opsi {chosen_letter} memiliki skor kesesuaian fakta tertinggi ({user_score:.1%})."
        else:
            message = f"Jawaban Salah! Opsi yang paling sesuai fakta adalah {best_letter} ({max_entailment:.1%}). Kamu memilih {chosen_letter} ({user_score:.1%}). [Extracted: {options[chosen_letter]}]"
            
        return {
            "is_correct": bool(is_correct),
            "confidence_score": float(user_score),
            "message": message,
            "best_letter": best_letter
        }
        
    except Exception as e:
        print(f"Error pada saat validasi NLI: {e}")
        return {
            "is_correct": False,
            "confidence_score": 0.0,
            "message": f"Error dalam proses NLP: {str(e)}",
            "best_letter": None
        }
