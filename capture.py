from playwright.sync_api import sync_playwright
import time

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        # Splunk
        print("[*] Logging into Splunk...")
        context = browser.new_context(ignore_https_errors=True, viewport={'width': 1920, 'height': 1080})
        page = context.new_page()
        page.goto("http://localhost:8000/en-US/account/login")
        page.fill("input[name='username']", "admin")
        page.fill("input[name='password']", "admin1234!")
        page.click("input[type='submit']")
        page.wait_for_load_state("load")
        time.sleep(2)
        
        print("[*] Running Splunk Search...")
        page.goto("http://localhost:8000/en-US/app/search/search?q=search%20index%3D%22suricata%22%20event_type%3D%22alert%22%20%7C%20stats%20count%20by%20alert.signature&earliest=-24h%40h&latest=now")
        time.sleep(8) # wait for search to complete and render
        page.screenshot(path="images/splunk_alerts.png")
        print("[+] Splunk screenshot saved.")
        
        # MISP
        print("[*] Logging into MISP...")
        page2 = context.new_page()
        page2.goto("https://localhost/users/login")
        page2.fill("input[id='UserEmail']", "admin@lab.local")
        page2.fill("input[id='UserPassword']", "MispAdmin1!")
        page2.click("button[type='submit']")
        page2.wait_for_load_state("load")
        time.sleep(2)
        page2.screenshot(path="images/misp_dashboard.png")
        print("[+] MISP screenshot saved.")

        browser.close()

if __name__ == "__main__":
    run()
