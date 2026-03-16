from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException
import time
import schedule
import datetime

# --------------------------- CONFIGURATION ----------------------------------- #
# TIME TO START THE SCRIPT (24-hour format HH:MM:SS)
EXECUTION_TIME = "15:59:55"

# GOLF BOOKING DETAILS
target_date = "" # Enter the date you want
target_time = ""  # The earliest time you are willing to play
players_needed = 4 # Minimum slots needed (including you)
want_18_holes = True
want_cart = False

# List of buddies to add AFTER you book yourself.
buddies_to_add = ["","",""]


# ----------------------------------------------------------------------------- #

def job():
    print(f"--- STARTING BOOKING JOB AT {datetime.datetime.now()} ---")

    service = Service(executable_path="chromedriver.exe")
    driver = webdriver.Chrome(service=service)
    driver.maximize_window()

    try:
        print("--- STEP 1: LOGGING IN ---")
        driver.get("https://teesheet.co.za/")

        # Wait for page to load
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "Club")))

        # Find and enter login details
        input_ClubId = driver.find_element(By.ID, "Club")
        input_ClubId.send_keys("") # Input your Club

        input_Id = driver.find_element(By.ID, "MemberID")
        input_Id.send_keys("") # Input your Member ID

        input_Password = driver.find_element(By.ID, "pwd")
        input_Password.send_keys("") # Input your password

        # Submit login page
        link = driver.find_element(By.ID, "loginbutton")
        link.submit()

        print("--- STEP 2: NAVIGATING TO TEE SHEET ---")

        # Find Tee Sheet button
        teesheet_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'View Club Tee Sheet')]"))
        )
        driver.execute_script("arguments[0].click();", teesheet_btn)

        # Wait for the date input to appear
        tee_date = WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.ID, "txtCalendar"))
        )

        # Enter the date and trigger the update
        tee_date.clear()
        tee_date.send_keys(target_date)
        driver.execute_script("viewTeesheet();")

        print(f"--- STEP 3: SEARCHING FOR SLOT AT {target_time} ---")

        # Wait for table reload
        time.sleep(3)

        rows = driver.find_elements(By.XPATH, "//table[@id='teesheet']/tbody/tr")
        found_slot = False
        booked_time_actual = ""

        for row in rows:
            cells = row.find_elements(By.TAG_NAME, "td")

            # Skip header rows
            if len(cells) < 5:
                continue

            # Extract and Clean the Time
            time_text_raw = cells[0].text.strip()
            time_text = time_text_raw.split(" ")[0]

            # Check availability
            if time_text >= target_time:
                available_slots = []
                for cell in cells[1:]:
                    class_name = cell.get_attribute("class")
                    if "available" in class_name:
                        available_slots.append(cell)

                if len(available_slots) >= players_needed:
                    print(f"Success! Found a slot at {time_text} with {len(available_slots)} openings.")

                    booked_time_actual = time_text  # Save this for the buddy loop

                    # Click the first available slot to trigger the booking
                    available_slots[0].click()
                    found_slot = True
                    break

        if not found_slot:
            print("No slots found matching your criteria.")
            driver.quit()
            return  # Exit the function cleanly

        print("--- STEP 4: CONFIRMING MAIN BOOKING ---")

        # Wait for the "Booking Options" form
        confirm_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//input[@value='Yes']"))
        )

        # Select Holes
        if want_18_holes:
            holes_18 = driver.find_element(By.XPATH, "//input[@name='holes' and @value='18']")
            if holes_18.is_enabled():
                holes_18.click()
            else:
                print("18 Holes unavailable. Aborting to avoid booking 9 holes.")
                driver.quit()
                return
        # else:
           # driver.find_element(By.XPATH, "//input[@name='holes' and @value='9']").click()

        # Select Cart
        cart_checkbox = driver.find_element(By.ID, "car")
        if want_cart and not cart_checkbox.is_selected():
            cart_checkbox.click()
        elif not want_cart and cart_checkbox.is_selected():
            cart_checkbox.click()

        # Confirm
        driver.execute_script("arguments[0].click();", confirm_btn)
        print("Main player booking confirmed!")

        # Wait for page reload after booking
        time.sleep(5)

        # --------------------------- BUDDY BOOKING LOOP --------------------------- #
        if buddies_to_add:
            print("--- STEP 5: ADDING BUDDIES ---")

            for buddy_name in buddies_to_add:
                print(f"Attempting to add: {buddy_name}...")

                try:
                    # 1. Re-find the row
                    row_xpath = f"//table[@id='teesheet']/tbody/tr[td[contains(., '{booked_time_actual}')]]"

                    target_row = WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, row_xpath))
                    )

                    # 2. Find the next available slot and click it
                    next_slot = target_row.find_element(By.CLASS_NAME, "available")
                    next_slot.click()

                    # 3. Wait for Buddy List to appear
                    buddy_table = WebDriverWait(driver, 10).until(
                        EC.visibility_of_element_located((By.ID, "buddyres"))
                    )

                    # 4. Robust Name Search
                    name_parts = buddy_name.split()
                    xpath_conditions = " and ".join([f"contains(., '{part}')" for part in name_parts])
                    buddy_row_xpath = f".//tr[{xpath_conditions}]"

                    buddy_row = WebDriverWait(buddy_table, 5).until(
                        EC.presence_of_element_located((By.XPATH, buddy_row_xpath))
                    )

                    # Click the first cell (Number) to trigger the booking
                    click_target = buddy_row.find_elements(By.TAG_NAME, "td")[0]
                    click_target.click()
                    print(f"Selected {buddy_name}")

                    # 5. Handle the Confirmation Popup (Browser Alert)
                    try:
                        WebDriverWait(driver, 5).until(EC.alert_is_present())
                        alert = driver.switch_to.alert
                        alert.accept()
                    except:
                        pass

                    # 6. Wait for table reload before next buddy
                    time.sleep(5)

                except Exception as e:
                    print(f"Could not book {buddy_name}. Error: {e}")
                    # Recovery: Click 'Go Back' if stuck
                    try:
                        go_back = driver.find_element(By.ID, "cancelbookbutton")
                        if go_back.is_displayed():
                            go_back.click()
                        time.sleep(3)
                    except:
                        pass

        print("--- PROCESS COMPLETE ---")

        # Stop the schedule after a successful run so it doesn't run again tomorrow
        return schedule.CancelJob

    except Exception as e:
        print(f"An unexpected error occurred: {e}")

    finally:
        time.sleep(10)
        driver.quit()


# --------------------------- SCHEDULER LOOP ----------------------------------- #
print(f"Script is running. Waiting for {EXECUTION_TIME}...")

# Schedule the job
schedule.every().day.at(EXECUTION_TIME).do(job)

while True:
    schedule.run_pending()
    time.sleep(1)