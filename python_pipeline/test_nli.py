import json
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import re

def extract_all_options(questions_text: str, question_num: str):
    q_pattern = re.compile(rf"^\s*{question_num}[\.\)]", re.MULTILINE)
    q_match = q_pattern.search(questions_text)
    
    if not q_match:
        return "", {}
        
    start_idx = q_match.start()
    
    next_q_num = int(question_num) + 1
    next_q_pattern = re.compile(rf"^\s*{next_q_num}[\.\)]", re.MULTILINE)
    next_q_match = next_q_pattern.search(questions_text, start_idx)
    
    end_idx = next_q_match.start() if next_q_match else len(questions_text)
    question_block = questions_text[start_idx:end_idx]
    
    # Ambil teks pertanyaan (sebelum opsi A muncul)
    first_opt_match = re.search(r"^\s*[a-dA-D][\.\)]", question_block, re.MULTILINE)
    if first_opt_match:
        question_string = question_block[:first_opt_match.start()].strip()
    else:
        question_string = question_block.strip()
    
    options = {}
    for letter in ['A', 'B', 'C', 'D']:
        opt_pattern = re.compile(rf"^\s*{letter}[\.\)]\s*(.+)$", re.MULTILINE)
        opt_match = opt_pattern.search(question_block)
        if opt_match:
            options[letter] = opt_match.group(1).strip()
            
    return question_string, options

def main():
    with open("data/database_memori.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    mem = data["7959784734"]
    summary_text = mem["summary_text"]
    questions_text = mem["questions_text"]
    
    q_string, opts = extract_all_options(questions_text, "4")
    print("Parsed Question:", q_string)
    print("Parsed Options:", opts)

    MODEL_NAME = "cross-encoder/nli-deberta-v3-base"
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)

    for letter, option_text in opts.items():
        hypothesis = f"The answer to the question '{q_string}' is '{option_text}'."
        print(f"\nEvaluating Hypothesis {letter}: {hypothesis}")
        
        features = tokenizer(
            summary_text, 
            hypothesis, 
            padding=True, 
            truncation="only_first",
            max_length=512, 
            return_tensors="pt"
        )
        
        with torch.no_grad():
            scores = model(**features).logits
            
        probs = torch.nn.functional.softmax(scores, dim=1)[0].tolist()
        print(f"[{letter}] Contradiction: {probs[0]:.4f}, Entailment: {probs[1]:.4f}, Neutral: {probs[2]:.4f}")

if __name__ == "__main__":
    main()
