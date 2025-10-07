import pprint
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json
import playsound as ps
# --- Configuration (YOU NEED TO FILL THESE IN) ---
DMV_APPOINTMENT_URL = "https://www.dmv.ca.gov/portal/appointments/select-appointment-type/" # Example URL, verify

with open("info.json", "r") as f:
    info = json.load(f)

YOUR_DL_NUMBER = info["dl_number"]
YOUR_BIRTHDATE = info["birthdate"]
PREFERRED_DMV_OFFICE_NAME = info["preferred_dmv_office_name"]

# YOUR_DL_NUMBER = 
# YOUR_BIRTHDATE = 
# PREFERRED_DMV_OFFICE_NAME = ["Redwood City", "Santa Clara"]


def find_earliest_dmv_appointment(driver: webdriver.Chrome, dl_number: str, birthdate: str, office_name: str):
    # Set up Selenium WebDriver (e.g., Chrome)
    # Make sure you have the corresponding WebDriver executable in your PATH or specify its path
    # Example: service = webdriver.chrome.service.Service(executable_path="/path/to/chromedriver")
    # driver = webdriver.Chrome(service=service)

    waiting_time = 0.5


    try:
        driver.refresh()
        driver.get(DMV_APPOINTMENT_URL)
        # print("Navigated to DMV appointment page.")

        # --- IMPORTANT: These selectors are placeholders. You MUST inspect the DMV website ---
        # --- and find the correct IDs, names, or XPaths for the elements. ---

        # 1. Select "Behind-the-Wheel Drive Test"
        # Example: Find a button or link that says "Schedule a Behind-the-Wheel Drive Test"
        try:
            # Wait for the service selection to be visible/clickable
            label_element = WebDriverWait(driver, 10).until(
                    EC.element_to_be_clickable((By.XPATH, "//label[contains(., 'Automobile')]"))
                )
            label_element.click()
            time.sleep(waiting_time)
            # print("Selected Behind-the-Wheel Drive Test.")
        except Exception as e:
            print(f"Could not select drive test type: {e}")
            return None

        # 2. Enter DL Number and Birthdate (if required on initial page)
        # Assuming there are input fields for these
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "dlNumber"))).send_keys(dl_number)
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "dob"))).send_keys(birthdate)

            WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Make an Appointment')]"))).click()
            time.sleep(waiting_time)
            # print("Entered personal info and clicked continue.")
        except Exception as e:
            print(f"Could not enter personal info or click continue: {e}")
            # This step might not be needed if it's a later step
            pass


        # 3. Select DMV Office (This part is crucial and often involves a dropdown or search)
        try:
            # Wait for office selection elements to load
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "inputKeyWord"))).send_keys(office_name)
            # Sometimes there's an autocomplete or a search button to click after typing
            WebDriverWait(driver, 5).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "#locations-search button[type='submit']"))).click()
            time.sleep(waiting_time)

            office_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, f"//li[contains(@class, 'search-card') and .//h3[contains(text(), '{office_name}')]]//button[contains(@class, 'btn--select-loc')]")))
            office_button.click()
            # print(f"Selected DMV office: {office_name}.")
            time.sleep(waiting_time)
        except Exception as e:
            # print(f"Could not select DMV office: {e}")
            return None

        # 4. Extract Available Dates


        # url = None

        time.sleep(1)


        try:
            # month = driver.find_element(By.ID, "rbc-toolbar-label").text
            available_dates = driver.find_elements(By.CLASS_NAME, "rbc-event-day-num--mobile")
            availablity_types = driver.find_elements(By.CLASS_NAME, "rbc-event-available")
            
            for date, availablity_type in zip(available_dates, availablity_types):
                if availablity_type.text == "Open Times":
                    return date.text
            # print(f"Month: {month}")
            # WebDriverWait(driver, 10).until(EC)
        except Exception as e:
            print(f"Could not find month: {e}")
            return None


        # logs = driver.get_log("performance")
        # for log in logs:
        #     if "dates?services" in log["message"]:
        #         message = json.loads(log["message"])["message"]
        #         # pprint.pprint(message)
        #         if message["method"] == "Network.requestWillBeSent":
        #             url = message["params"]["request"]["url"]
        #             break

        # if url is None:
        #     print("No URL found")
        #     return None

        # driver.get(url)
        # time.sleep(waiting_time)

        # soup = BeautifulSoup(driver.page_source, 'html.parser')

        # # Get the <html><body><pre> content
        # html_content = soup.find("html").find("body").find("pre").text
        # dates = json.loads(html_content)

        # driver.quit()

        # driver

        # return dates[0]["date"].split("T")[0]
        return None


    except Exception as e:
        print(f"An error occurred: {e}")
        return None
    # finally:
    #     driver.quit()

if __name__ == "__main__":

    options = webdriver.ChromeOptions()
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
    # Set window size
    options.add_argument("--window-size=200,600")
    # headers = {
    #     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    # }

    driver = webdriver.Chrome(options=options) # Assumes chromedriver is in PATH or you've configured it
    
    
    while True:

        for office_name in PREFERRED_DMV_OFFICE_NAME:

            earliest_appointment = find_earliest_dmv_appointment(
                driver,
                YOUR_DL_NUMBER,
                YOUR_BIRTHDATE,
                office_name
            )


            if earliest_appointment:
                # if earliest_appointment == "OCTOBER 2025":
                #     ps.playsound("alarm.wav")
                # Parse October 22, 2025
                month, day, year = earliest_appointment.split(" ")
                day = int(day[:-1])
                year = int(year)
                if month == "October" and day < 15:
                    ps.playsound("alarm.wav")


                print(f"{office_name}: {month} {day}, {year}")
                # You would add your notification logic here.
                # For example, send an email if earliest_appointment is earlier than a previously recorded date.
            else:
                print("No appointments found this round.")

            # Wait for some time before checking again to avoid being blocked
            # Adjust this sleep time based on how frequently you want to check and
            # to avoid overwhelming the server.
            time.sleep(15) # Check every 15 seconds