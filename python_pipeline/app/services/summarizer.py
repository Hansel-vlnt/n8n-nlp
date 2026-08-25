import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Inisialisasi model dan tokenizer secara global
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Loading BART model on {device}...")

# Load tokenizer dan model (tanpa menggunakan pipeline karena di Transformers versi baru kadang pipeline summarization dialiaskan)
tokenizer = AutoTokenizer.from_pretrained("facebook/bart-large-cnn")
model = AutoModelForSeq2SeqLM.from_pretrained("facebook/bart-large-cnn").to(device)

def chunk_text(text: str, chunk_size: int = 600) -> list:
    """
    Memecah teks panjang menjadi beberapa blok yang lebih kecil.
    BART memiliki batasan token, jadi kita pecah teks menjadi chunk.
    """
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    return chunks

def generate_summary(text: str) -> str:
    """
    Fungsi untuk merangkum teks.
    Jika teks sangat panjang, pecah menjadi beberapa blok, rangkum masing-masing, lalu gabungkan.
    """
    if not text or len(text.split()) < 50:
        return text

    # Karena sekarang menggunakan NVIDIA GPU (CUDA), kita bisa memproses semua chunk dengan sangat cepat
    chunks = chunk_text(text, chunk_size=600)
    final_summary_parts = []

    for chunk in chunks:
        chunk_word_count = len(chunk.split())
        
        # Dinamis mengatur panjang rangkuman
        max_len = min(350, int(chunk_word_count * 0.8))
        min_len = min(150, int(chunk_word_count * 0.4))
        
        if max_len < 50:
            final_summary_parts.append(chunk)
            continue
            
        try:
            # Tokenisasi input
            inputs = tokenizer(chunk, max_length=1024, return_tensors="pt", truncation=True).to(device)
            
            # Gunakan torch.no_grad() untuk menghemat RAM dan mempercepat proses secara drastis
            with torch.no_grad():
                # Generate summary dengan model (kurangi num_beams menjadi 2 agar 2x lebih cepat)
                summary_ids = model.generate(
                    inputs["input_ids"], 
                    max_length=max_len, 
                    min_length=min_len, 
                    length_penalty=2.0, 
                    num_beams=2, 
                    early_stopping=True
                )
            
            # Decode kembali ke teks
            summary_text = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
            final_summary_parts.append(summary_text)
            
        except Exception as e:
            print(f"Error pada saat meringkas blok teks: {e}")
            final_summary_parts.append(chunk[:1000] + "...") 

    final_summary = " ".join(final_summary_parts)
    return final_summary
