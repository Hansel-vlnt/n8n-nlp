import re

def extract_chosen_option(questions_text: str, user_answer: str) -> str:
    """
    Mengekstrak kalimat penuh dari opsi jawaban (A/B/C/D) pada nomor soal tertentu.
    Misalnya: user_answer="1. A" akan mencari opsi A pada pertanyaan 1 di questions_text.
    Mengembalikan teks kalimat opsinya, atau None jika gagal.
    """
    user_answer = user_answer.strip()
    
    # Deteksi pola jawaban user (contoh: "1. A", "1 a", "1A")
    # match.group(1) = Nomor soal, match.group(2) = Huruf opsi
    match = re.search(r"(\d+)\s*[.\-\)]?\s*([a-dA-D])", user_answer)
    if not match:
        return None
        
    question_num = match.group(1)
    option_letter = match.group(2).upper()
    
    # Potong teks mulai dari "1." sampai "2." untuk mengisolasi blok soal yang dituju
    # Cari indeks dimulainya soal "1." atau "1)" 
    q_pattern = re.compile(rf"^\s*{question_num}[\.\)]", re.MULTILINE)
    q_match = q_pattern.search(questions_text)
    
    if not q_match:
        return None
        
    start_idx = q_match.start()
    
    # Cari permulaan soal berikutnya untuk membatasi ruang pencarian
    next_q_num = int(question_num) + 1
    next_q_pattern = re.compile(rf"^\s*{next_q_num}[\.\)]", re.MULTILINE)
    next_q_match = next_q_pattern.search(questions_text, start_idx)
    
    end_idx = next_q_match.start() if next_q_match else len(questions_text)
    
    # Blok teks khusus untuk soal nomor X
    question_block = questions_text[start_idx:end_idx]
    
    # Cari opsi yang dimaksud (contoh: "A." atau "A)") di dalam blok tersebut
    # Izinkan adanya spasi kosong (indentasi) sebelum huruf opsi
    opt_pattern = re.compile(rf"^\s*{option_letter}[\.\)]\s*(.+)$", re.MULTILINE)
    opt_match = opt_pattern.search(question_block)
    
    if opt_match:
        return opt_match.group(1).strip()
        
    return None
