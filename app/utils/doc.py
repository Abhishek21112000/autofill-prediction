def extract_text_from_docx(path: str) -> str:
    from docx import Document

    doc = Document(path)
    parts = []
    # paragraphs
    parts.extend([p.text for p in doc.paragraphs if p.text and p.text.strip()])
    # tables (often emails/fields are placed in tables)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text and cell.text.strip():
                    parts.append(cell.text)

    return "\n".join(parts)


def extract_text_from_doc(path: str) -> str:
    """
    Extract text from legacy .doc files using Word COM automation.
    Requires Microsoft Word to be installed.
    """
    try:
        import win32com.client
        import pythoncom
        
        # Initialize COM for this thread
        pythoncom.CoInitialize()
        
        word = None
        doc = None
        text = ""
        try:
            word = win32com.client.Dispatch("Word.Application")
            word.Visible = False
            # Open the document
            doc = word.Documents.Open(path)
            # Extract text
            text = doc.Content.Text
        except Exception as e:
            text = f"Error extracting text from .doc: {e}"
        finally:
            if doc:
                try: doc.Close(False)
                except: pass
            if word:
                try: word.Quit()
                except: pass
            pythoncom.CoUninitialize()
            
        return text
    except Exception:
        return ""
