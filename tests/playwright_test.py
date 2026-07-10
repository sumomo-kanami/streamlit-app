from playwright.sync_api import sync_playwright
import os
import json
import sys

URL = "http://127.0.0.1:8501"


def main():
    cwd = os.getcwd()
    save_path = os.path.join(cwd, "data", "test_playwright.json")
    upload_file = os.path.join(cwd, "tests", "upload.json")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL, timeout=60000)

        # Wait for main input to appear (use role-based locator)
        textbox = page.get_by_role("textbox").first
        textbox.wait_for(timeout=60000)

        # Add a task
        textbox.fill("自動テストタスク")
        page.get_by_text("追加").click()
        # Allow a short delay for Streamlit to process the addition
        page.wait_for_timeout(1000)

        # Set save path and click save
        page.get_by_label("保存先ファイルパス").fill(save_path)
        page.get_by_text("保存（ファイルへ）").click()

        # Wait for success message
        try:
            page.wait_for_selector(f"text=データを {save_path} に保存しました", timeout=5000)
        except Exception:
            # Allow alternative small delay
            page.wait_for_timeout(1000)

        # Verify saved file exists and contains the task
        if not os.path.exists(save_path):
            print("SAVE_FAILED")
            sys.exit(2)
        with open(save_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not any(item.get("task") == "自動テストタスク" for item in data):
            print("SAVE_CONTENT_MISMATCH")
            sys.exit(3)

        # Upload a JSON to test uploader
        locator = page.locator("input[type=file]")
        locator.set_input_files(upload_file)

        # Wait for upload success message
        page.wait_for_selector("text=アップロードされた JSON から読み込みました", timeout=5000)

        # Verify uploaded task appears
        with open(upload_file, "r", encoding="utf-8") as f:
            ud = json.load(f)
        expected_task = ud[0]["task"]
        page.wait_for_selector(f"text={expected_task}", timeout=5000)

        print("OK")
        browser.close()


if __name__ == '__main__':
    main()
