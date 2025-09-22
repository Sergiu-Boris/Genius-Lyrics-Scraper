from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
import csv



# THIS CODE IS DEPRECATED BECAUSE THE SITE CHANGED STRUCTURE IN THE MEANTIME (the timing huh...)
def fimi_scraper(year):
    # Set up Chrome WebDriver
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

    try:
        # Navigate to the FIMI charts page
        url = f"https://www.fimi.it/top-of-the-music/classifiche.kl#/charts/11/{year}/0"
        driver.get(url)
        
        # Wait for page to load completely
        time.sleep(5)  # Important - the page takes time to initialize

        #Section to bypass the cookie selection screen
        driver.find_element(By.ID, "CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll").click();

        # Selects the "Singoli" tab
        singoli_tab_click = driver.find_element(By.LINK_TEXT, "Singoli").click()

        # Stores the artist name and song title contained in the c2 class and stores them into a list
        elements = driver.find_elements(By.CSS_SELECTOR, ".c2")
        content_list = [el.text for el in elements]
        #print(content_list)


        time.sleep(5)
    finally:
        # Close the browser
        driver.quit()


        # List Polishing:
        # I need to remove all the empty values that are shown as '' plus the entry "TITOLO ARTISTA", also the name of the song and the artists are separated by a \n, so I need to address that
        final_list =[item for item in content_list if item!= '' and item != 'TITOLO ARTISTA']
        final_list = [item.split('\n') for item in final_list]
        #print(final_list)

        # Transforming it into a dictionary that has
        dict_list = []
        for item in final_list:
            song = item[0]
            artist = item[1]
            dict_list.append({"song": song, "artist": artist})

        directory = "singles and artists"
        os.makedirs(directory, exist_ok=True)

        filename = f"singles_{year}.csv"
        filepath = os.path.join(directory, filename)

        # Store the data into a text file
        with open(filepath, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=["song", "artist"])
            writer.writeheader()
            for entry in dict_list:
                writer.writerow(entry)
            file.close()

    return #dict_list


for year in range (2002, 2025):
   fimi_scraper(year)
   print(f"Data for {year} has been scraped and saved.")
