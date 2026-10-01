from playwright.sync_api import sync_playwright

def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)  # headless=False 讓你看到瀏覽器跳出來
        page = browser.new_page()
        page.goto('https://example.com')
        title = page.title()
        print(f'頁面標題: {title}')
        page.screenshot(path='example.png')
        browser.close()

if __name__ == '__main__':
    main()