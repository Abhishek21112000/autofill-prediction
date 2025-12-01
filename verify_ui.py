from playwright.sync_api import sync_playwright
import time
import os

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("http://127.0.0.1:8000/real-estate")
        
        file_path = r"c:/Users/kanig/OneDrive/Desktop/ariesview/code/autofill/test_real_estate_full.docx"
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return

        print(f"Uploading {file_path}...")
        page.set_input_files('#fileInput', file_path)
        
        print("Clicking upload...")
        page.click('#uploadBtn')
        
        print("Waiting for processing...")
        time.sleep(5)
        
        # Verify
        name = page.locator('[id="basicInformation.name"]').input_value()
        print(f"Extracted Name: {name}")
        
        if name:
            print("SUCCESS: Field populated.")
        else:
            print("FAILURE: Field empty.")
            
        page.screenshot(path="verification_ui.png")
        browser.close()

if __name__ == "__main__":
    run()
