import fitz  # PyMuPDF
import docx
import re
import io

def remove_references_and_noise(text: str) -> str:
    """
    Memotong bagian 'References' atau metadata yang berulang agar tidak masuk ke ringkasan.
    """
    # 1. Potong teks mulai dari bagian References / Daftar Pustaka
    # Biasanya ada di akhir jurnal, didahului dengan newline.
    ref_match = re.search(r'\n\s*(?:References|Daftar Pustaka|Bibliography)\s*\n', text, re.IGNORECASE)
    if ref_match:
        text = text[:ref_match.start()]
    
    # 2. Hapus alamat email
    text = re.sub(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', '', text)
    
    # 3. Hapus format penomoran halaman (contoh: Page | 19, Page 12)
    text = re.sub(r'(?i)page\s*\|?\s*\d+', '', text)
    
    # 4. Hapus header jurnal (contoh: Volume I- Issue III)
    text = re.sub(r'(?i)Volume\s+[A-Z0-9-]+\s*Issue\s+[A-Z0-9-]+(?:\s*\(\d{4}\))?', '', text)
    
    # 5. Hapus nama jurnal spesifik yang sering berulang di header PDF yang kamu upload
    text = re.sub(r'(?i)Meta\s*Vision Journal of[\s\w]+(?:studies|MVJMS\))?', '', text)
    
    return text

def clean_text(text: str) -> str:
    """
    Membersihkan teks dari karakter aneh, spasi berlebih, dan format yang rusak.
    """
    # Bersihkan noise sebelum merapikan newline
    text = remove_references_and_noise(text)
    
    # Hapus multiple newline (enter)
    text = re.sub(r'\n+', '\n ', text)
    # Hapus karakter whitespace berlebih (spasi ganda, tab)
    text = re.sub(r'\s+', ' ', text)
    # Hapus tautan (URL) karena tidak berguna untuk LLM membuat soal
    text = re.sub(r'http[s]?://\S+', '', text)
    
    return text.strip()

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Ekstrak teks dari file PDF menggunakan PyMuPDF (fitz).
    """
    text = ""
    try:
        pdf_document = fitz.open(stream=file_bytes, filetype="pdf")
        # Batasi ke maksimal 15 halaman untuk menghindari timeout dan Out Of Memory
        max_pages = min(15, len(pdf_document))
        for page_num in range(max_pages):
            page = pdf_document.load_page(page_num)
            text += page.get_text("text") + " "
    except Exception as e:
        raise ValueError(f"Gagal mengekstrak teks dari PDF: {str(e)}")
    
    return clean_text(text)

def extract_text_from_docx(file_bytes: bytes) -> str:
    """
    Ekstrak teks dari file Word (.docx).
    """
    text = ""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        for para in doc.paragraphs:
            text += para.text + " "
    except Exception as e:
        raise ValueError(f"Gagal mengekstrak teks dari DOCX: {str(e)}")
    
    return clean_text(text)

def extract_text_from_txt(file_bytes: bytes) -> str:
    """
    Ekstrak teks dari file TXT biasa.
    """
    try:
        text = file_bytes.decode('utf-8')
    except UnicodeDecodeError:
        # Fallback jika encoding bukan utf-8 (misal format windows lawas)
        text = file_bytes.decode('latin-1')
        
    return clean_text(text)

def process_document(file_bytes: bytes, filename: str) -> str:
    """
    Fungsi utama untuk menerima file dari API, mendeteksi ekstensi, 
    mengekstrak teks, dan membersihkannya.
    """
    filename_lower = filename.lower()
    
    if filename_lower.endswith('.pdf'):
        return extract_text_from_pdf(file_bytes)
    elif filename_lower.endswith('.docx'):
        return extract_text_from_docx(file_bytes)
    elif filename_lower.endswith('.txt'):
        return extract_text_from_txt(file_bytes)
    else:
        raise ValueError("Format file tidak didukung. Harap upload PDF, DOCX, atau TXT.")
