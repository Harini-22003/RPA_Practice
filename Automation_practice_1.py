import os
import time
import openpyxl
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager


# Load Excel file
wb = openpyxl.load_workbook("config.xlsx")
sheet = wb["Login"]

# Setup Selenium
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.maximize_window()
driver.get("https://practicetestautomation.com/practice-test-login/")

# Create ErrorLogs folder if not exists
ERROR_FOLDER = "ErrorLogs"
if not os.path.exists(ERROR_FOLDER):
    os.makedirs(ERROR_FOLDER)

# Path for error file
error_file_path = os.path.join(ERROR_FOLDER, "login_errors.xlsx")


def log_error(username, password, error_message):
    """Append error details into the error log file"""
    with open(error_file_path, "a") as f:
        f.write(f"Username: {username}, Password: {password}, Error: {error_message}\n")


def loginFunctionality(driver):
    for row in range(2, sheet.max_row + 1):
        username_from_excel = sheet.cell(row=row, column=1).value
        password_from_excel = sheet.cell(row=row, column=2).value

        try:
            wait = WebDriverWait(driver, 10)

            username_field = wait.until(EC.presence_of_element_located((By.ID, "username")))
            username_field.clear()
            username_field.send_keys(username_from_excel)

            password_field = wait.until(EC.presence_of_element_located((By.ID, "password")))
            password_field.clear()
            password_field.send_keys(password_from_excel)

            driver.find_element(By.ID, "submit").click()
            driver.find_element(By.XPATH, '//*[@id="loop-container"]/div/article/div[2]/div/div/div/a').click()


            try:
                error_msg = wait.until(EC.presence_of_element_located((By.ID, "error"))).text
                print(f"Login failed for {username_from_excel}: {error_msg}")
                log_error(username_from_excel, password_from_excel, error_msg)
                continue
            except:
                pass  # No error element → login successful

            driver.find_element(By.XPATH, '//*[@id="loop-container"]/div/article/div[2]/div/div/div/a').click()
            print(f"Logged in successfully with: {username_from_excel}")

        except Exception as e:
            print(f"Login failed for {username_from_excel}: {str(e)}")
            log_error(username_from_excel, password_from_excel, str(e))
            continue


# Call function
loginFunctionality(driver)

time.sleep(5)
# driver.quit()
