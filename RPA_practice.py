from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager
import time

USERNAME = "hariniroyal22"
PASSWORD = "snapchat143"

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.maximize_window()
driver.get("https://accounts.snapchat.com/v2/login?continue=%2Faccounts%2Fwelcome")

def loginFunctionality(driver):
    try:
        wait = WebDriverWait(driver, 10)

        username = wait.until(EC.presence_of_element_located((By.ID, "username")))
        username.clear()
        username.send_keys(USERNAME)

        driver.find_element(By. TAG_NAME, "button").click()        

        password = wait.until(EC.presence_of_element_located((By.ID, "password")))
        password.clear()
        password.send_keys(PASSWORD)

        driver.find_element(By. TAG_NAME, "button").click()        

        print('Logged in successfully')
        return True
    except Exception as e:
        print(f' Login failed: {e}')
        return False

loginFunctionality(driver)
time.sleep(20)  # Just to see the result
# driver.quit()

