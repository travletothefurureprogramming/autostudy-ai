import fitz
import os
from pathlib import Path

def extract_text(pdf_path):
    """
    Extract text from PDF file with error handling.
    
    Args:
        pdf_path (str): Path to PDF file
        
    Returns:
        str: Extracted text
        
    Raises:
        FileNotFoundError: If PDF doesn't exist
        ValueError: If PDF is corrupted
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    if not pdf_path.lower().endswith(".pdf"):
        raise ValueError("File must be a PDF")
    
    try:
        doc = fitz.open(pdf_path)
        text = ""
        
        # Extract text from all pages
        for page_num, page in enumerate(doc):
            try:
                text += f"\n--- Page {page_num + 1} ---\n"
                text += page.get_text()
            except Exception as e:
                text += f"\n[Error extracting page {page_num + 1}: {str(e)}]\n"
        
        doc.close()
        
        if not text.strip():
            raise ValueError("PDF appears to be empty or unreadable")
        
        return text
        
    except fitz.FileError:
        raise ValueError("PDF file is corrupted or invalid")
    except Exception as e:
        raise ValueError(f"Error processing PDF: {str(e)}")

def get_pdf_info(pdf_path):
    """
    Get PDF metadata and statistics.
    
    Args:
        pdf_path (str): Path to PDF file
        
    Returns:
        dict: PDF metadata
    """
    try:
        doc = fitz.open(pdf_path)
        
        info = {
            "pages": len(doc),
            "title": doc.metadata().get("title", ""),
            "author": doc.metadata().get("author", ""),
            "subject": doc.metadata().get("subject", ""),
            "file_size_kb": os.path.getsize(pdf_path) / 1024,
            "is_encrypted": doc.is_encrypted,
        }
        
        doc.close()
        return info
        
    except Exception as e:
        return {"error": str(e)}

def extract_text_by_pages(pdf_path, max_pages=None):
    """
    Extract text from PDF organized by pages.
    Useful for processing large PDFs in chunks.
    
    Args:
        pdf_path (str): Path to PDF file
        max_pages (int): Maximum pages to extract (None = all)
        
    Returns:
        list: List of dicts with page number and text
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    try:
        doc = fitz.open(pdf_path)
        pages_data = []
        
        for page_num, page in enumerate(doc):
            if max_pages and page_num >= max_pages:
                break
            
            pages_data.append({
                "page": page_num + 1,
                "text": page.get_text()
            })
        
        doc.close()
        return pages_data
        
    except Exception as e:
        raise ValueError(f"Error processing PDF: {str(e)}")