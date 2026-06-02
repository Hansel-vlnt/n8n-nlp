import sys
import os

# Menambahkan root python_pipeline ke path agar bisa import module app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.validator import validate_answer

def main():
    # 1. Baca hasil summary uji coba (PREMISE)
    summary_path = "hasil_summary_uji_coba.txt"
    if not os.path.exists(summary_path):
        print("File summary tidak ditemukan! Pastikan hasil_summary_uji_coba.txt ada.")
        return
        
    with open(summary_path, "r", encoding="utf-8") as f:
        summary_text = f.read()

    print("\n========== UJI COBA JURI NLP (NLI VALIDATOR) ==========\n")
    print(f"Menggunakan {len(summary_text.split())} kata ringkasan jurnal sebagai Fakta (Premise).")
    
    # Skenario 1: Jawaban Benar (Berdasarkan fakta teks)
    # Di dalam ringkasan terdapat teks: "Autonomous orchestration ensures that complex multi-stage processes proceed efficiently..."
    correct_answer = "Autonomous orchestration allows complex processes to run efficiently and adapt to environmental changes."
    print("\n---------------------------------------------------------")
    print("[TEST 1] Menguji Jawaban Benar (Entailment):")
    print(f"Jawaban User: '{correct_answer}'")
    result_1 = validate_answer(summary_text, correct_answer)
    print(f"Hasil Penilaian: {result_1}")
    
    # Skenario 2: Jawaban Salah (Bertentangan dengan fakta)
    wrong_answer = "Deep learning architectures make n8n orchestrator slower and require manual supervision at all times."
    print("\n---------------------------------------------------------")
    print("[TEST 2] Menguji Jawaban Salah (Contradiction):")
    print(f"Jawaban User: '{wrong_answer}'")
    result_2 = validate_answer(summary_text, wrong_answer)
    print(f"Hasil Penilaian: {result_2}")
    
    # Skenario 3: Jawaban Salah (Informasi netral / tidak ada di teks)
    neutral_answer = "The n8n orchestrator was programmed entirely in Python 3.10."
    print("\n---------------------------------------------------------")
    print("[TEST 3] Menguji Jawaban Salah (Neutral/Ngawur):")
    print(f"Jawaban User: '{neutral_answer}'")
    result_3 = validate_answer(summary_text, neutral_answer)
    print(f"Hasil Penilaian: {result_3}")
    print("\n=========================================================")

if __name__ == "__main__":
    main()
