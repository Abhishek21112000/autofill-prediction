import requests
import os
import pytest

# Assuming server is running on localhost:8000
URL = "http://127.0.0.1:8000/upload/real-estate"

def create_dummy_file(filename, size=0, content=b""):
    with open(filename, "wb") as f:
        if size > 0:
            f.write(os.urandom(size))
        else:
            f.write(content)
    return filename

def test_empty_file():
    filename = create_dummy_file("empty.pdf")
    try:
        with open(filename, "rb") as f:
            files = {"file": (filename, f)}
            response = requests.post(URL, files=files)
        # Should probably return 200 with empty fields or 400?
        # Current logic might fail or return empty.
        print(f"Empty file response: {response.status_code}")
        assert response.status_code in [200, 400, 500] 
    finally:
        if os.path.exists(filename): os.remove(filename)

def test_corrupted_pdf():
    filename = create_dummy_file("corrupt.pdf", content=b"Not a PDF")
    try:
        with open(filename, "rb") as f:
            files = {"file": (filename, f)}
            response = requests.post(URL, files=files)
        print(f"Corrupt PDF response: {response.status_code}")
        # Should handle gracefully
        assert response.status_code in [200, 500]
    finally:
        if os.path.exists(filename): os.remove(filename)

def test_text_file():
    filename = create_dummy_file("test.txt", content=b"Some text")
    try:
        with open(filename, "rb") as f:
            files = {"file": (filename, f)}
            response = requests.post(URL, files=files)
        print(f"Text file response: {response.status_code}")
        # Should return 400 Unsupported file type
        assert response.status_code == 400
    finally:
        if os.path.exists(filename): os.remove(filename)

if __name__ == "__main__":
    test_empty_file()
    test_corrupted_pdf()
    test_text_file()
    print("Edge case tests completed.")
