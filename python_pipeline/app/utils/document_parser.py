import fitz  # PyMuPDF
import docx
import re
import io

def clean_text(text: str) -> str:
    """
    Membersihkan teks dari karakter aneh, spasi berlebih, dan format yang rusak.
    """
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
        for page_num in range(len(pdf_document)):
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
