import sys
import os

# Menambahkan root python_pipeline ke path agar bisa import module app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.utils.document_parser import process_document
from app.services.summarizer import generate_summary

def main():
    pdf_path = "data/uploads/MVJMS+volume+1+isssue+3+2024.pdf"
    
    print(f"1. Membaca file: {pdf_path}")
    if not os.path.exists(pdf_path):
        print("File tidak ditemukan!")
        return

    with open(pdf_path, "rb") as f:
        file_bytes = f.read()

    print("2. Mengekstrak teks dari PDF...")
    extracted_text = process_document(file_bytes, "MVJMS+volume+1+isssue+3+2024.pdf")
    original_len = len(extracted_text.split())
    print(f"   => Selesai. Panjang teks asli: {original_len} kata.")

    print("\n3. Memulai proses Summarization (BART) ... Ini mungkin memakan waktu beberapa saat (terutama jika tanpa GPU)...")
    summary = generate_summary(extracted_text)
    summary_len = len(summary.split())
    
    print(f"\n   => Selesai! Panjang ringkasan: {summary_len} kata.")
    print("\n================ HASIL SUMMARY ================\n")
    print(summary)
    print("\n===============================================")

if __name__ == "__main__":
    main()
