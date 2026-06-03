import re

def parse_user_answer(user_answer: str):
    """
    Mengambil nomor soal dan huruf jawaban dari input user.
    """
    match = re.search(r"(\d+)\s*[.\-\)]?\s*([a-dA-D])", user_answer.strip())
    if not match:
        return None, None
    return match.group(1), match.group(2).upper()

def extract_all_options(questions_text: str, question_num: str):
    """
    Mengekstrak teks pertanyaan dan seluruh teks opsi A, B, C, D.
    Mengembalikan tuple: (question_string, {"A": "teks A", ...})
    """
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
