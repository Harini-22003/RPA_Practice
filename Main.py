import os
import time
import zipfile
import pandas as pd
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

RESULTS_DIR = "results"
ARCHIVE_DIR = "archive"
LOG_FILE = "logs/log.txt"
INPUT_FILE = "products.xlsx"

os.makedirs(RESULTS_DIR, exist_ok=True)
os.makedirs(ARCHIVE_DIR, exist_ok=True)
os.makedirs("logs", exist_ok=True)



def log_message(message):
    """Write logs with timestamp."""
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")
    print(message)

def archive_old_results():
    for file in os.listdir(RESULTS_DIR):
        filepath = os.path.join(RESULTS_DIR, file)
        if file.endswith(".xlsx"):
            zipname = os.path.join(ARCHIVE_DIR, f"{file}.zip")
            with zipfile.ZipFile(zipname, "w", zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(filepath, arcname=file)
            os.remove(filepath)
            log_message(f"Archived {file}")



def scrape_product(driver, product, url=None):
    """Scrape product details using Selenium."""
    try:
        if url and str(url).startswith("http"):
            driver.get(url)
        else:
            # Flipkart search (adjust if you prefer Amazon)
            driver.get("https://www.flipkart.com/")
            search_box = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, "q"))
            )
            search_box.clear()
            search_box.send_keys(product)
            search_box.submit()

        time.sleep(3)  # wait for page load

        # Try selectors for Flipkart first
        try:
            title = driver.find_element(By.CSS_SELECTOR, "span.B_NuCI").text
            price = driver.find_element(By.CSS_SELECTOR, "div._30jeq3._16Jk6d").text
            rating = driver.find_element(By.CSS_SELECTOR, "div._3LWZlK").text
        except:
            # Try Amazon selectors
            title = driver.find_element(By.ID, "productTitle").text
            price = driver.find_element(By.CSS_SELECTOR, "span.a-price-whole").text
            rating = driver.find_element(By.CSS_SELECTOR, "span.a-icon-alt").text

        # Clean price string
        price = int(price.replace("₹", "").replace(",", "").strip())

        return {
            "Product": product,
            "Title": title,
            "Price": price,
            "Rating": rating,
            "Availability": "Available",
            "Scraped On": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }

    except Exception as e:
        log_message(f"ERROR scraping {product}: {e}")
        return {
            "Product": product,
            "Title": None,
            "Price": None,
            "Rating": None,
            "Availability": "Not Found",
            "Scraped On": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }


 
def main():
    log_message("Starting E-commerce Scraper")

    # Archive old results
    archive_old_results()

    # Load input file
    df_input = pd.read_excel(INPUT_FILE)
    results = []

    # Setup Selenium
    driver = webdriver.Chrome()

    for _, row in df_input.iterrows():
        product = row["Product Name"]
        url = row["URL"] if "URL" in row and not pd.isna(row["URL"]) else None
        data = scrape_product(driver, product, url)
        results.append(data)

    driver.quit()

    # Save results
    df_out = pd.DataFrame(results)
    filename = f"results_{datetime.now().strftime('%Y-%m-%d')}.xlsx"
    filepath = os.path.join(RESULTS_DIR, filename)
    df_out.to_excel(filepath, index=False)
    log_message(f"Saved results to {filepath}")

    # Basic analytics
    if not df_out.empty and df_out["Price"].notna().any():
        log_message(f"Average price: {df_out['Price'].mean():.2f}")
        log_message(f"Highest price item: {df_out.loc[df_out['Price'].idxmax()]['Title']}")
        log_message(f"Lowest price item: {df_out.loc[df_out['Price'].idxmin()]['Title']}")

    log_message(" Scraper Finished")


if __name__ == "__main__":
    main()
