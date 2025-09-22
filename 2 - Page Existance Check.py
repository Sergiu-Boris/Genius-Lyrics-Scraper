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
import requests
import unicodedata


# Genius Page structure
base_url = "https://genius.com/"


def url_existance(url):
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get(url)

    time.sleep(3)
    
    title = driver.title
    driver.quit()

    return title

# Then the artist name follows with a hyphen line (artist name has to be capitalized and each space has to be substituted with a hyphen) ""https://genius.com/Sia-cheap-thrills-lyrics"
# Since I stored the artist name and the song title in a csv file I can access them and modify the names according to my needs:
def song_extractor(filename):
    with open(filename, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
        
            
            # If an artist is featring another artis the "feat" part must be removed since Genius does not recognize it, BUT sometimes the feat is substituted by and
            if 'feat' in row['artist'].lower():
                row['artist'] = row['artist'].lower().split('feat')[0].strip()

            # Sometimes the FIMI website put the artit name in a different format like "X and Y" or "X & Y" or with the featuring, and in the Genius Website it shows as a featured artist
            # I need to verify if the first name of the artist is enough to find the song otherwise i need to remove the second set of names from the artist name
            # Each artist name and song is a string so I can manipulate it in a satisfactory manner

            # Also an issue occurs when there are special characters like å, é, è, etc. that need to be replaced with their English equivalent

            # Another Issue: In fimi sometimes the character / separates 2 artists and on the Genius website the second one is not present https://genius.com/max-pezzali-/-883-lo-strano-percorso-lyrics

            # CLAUSE CHECKING: If the genius page is invalid then a <title> will appear containing the text "Burrr! | Genius", this can be used to perform the additional modification of altering the title to avoid the aforementione d featuring issue
            
            
            # Adding exception for particular spelling cases and one-off artist denominations
            if artist == 'måneskin':
                artist = 'maneskin'
            
            if artist == 'avril':
                artist = 'avril-lavigne'
            
            if artist == 'p!nk':
                artist = 'p-nk'

            
            artist = row['artist'].replace("'",'').replace(':','').replace('_','-').replace(' ', '-').replace('+','').replace('#','').replace('¥','').replace('$','s').replace('?','').replace('!','').replace('.','').replace('$','s').replace('(', '').replace(')', '').replace('[', '').replace(']', '').replace('å', 'a').replace('&', 'and').replace(',', '').replace('\'',' ').replace('/',' ').replace('.', '').replace('é','e').replace('è','e').replace('à','a').replace('ù','u').replace('ò','o').replace('ì','i').lower()
            artist = artist.replace('f**k', 'fuck')
            artist = artist.replace('  ','-').replace('*','').replace('ã','a').replace('á', 'a').replace('ñ','n').replace('ë','e').replace('è','e').replace('é','e').replace('ê','e').replace('à','a').replace('á','a').replace('ù','u').replace('ò','o').replace('ó','o').replace('ì','i').replace('í','i').replace('ú','u').replace('ü','u').replace('¿','').replace('¡','') # failsafe for replacing the accented letters


            song = row['song'].replace("'",'').replace(':','').replace('_','-').replace(' ', '-').replace('+','').replace('.','').replace('#','').replace('¥','').replace('$','s').replace('?','').replace('!','').replace('$','s').replace('(', '').replace(')', '').replace('[', '').replace(']', '').replace('å', 'a').replace('&', 'and').replace(',', '').replace('\'',' ').replace('/',' ').replace('.', '').replace('!', '-').replace('à','a').replace('ù','u').replace('ò','o').replace('ì','i').replace('é','e').replace('è','e').lower()
            song = song.replace('f**k', 'fuck')
            song = song.replace('  ','-').replace('*','').replace('ã','a').replace('á', 'a').replace('ñ','n').replace('ë','e').replace('è','e').replace('é','e').replace('ê','e').replace('à','a').replace('á','a').replace('ù','u').replace('ò','o').replace('ó','o').replace('ì','i').replace('í','i').replace('ú','u').replace('ü','u').replace('¿','').replace('¡','') # failsafe for replacing the accented letters

            genius_url = f"{base_url}{artist}-{song}-lyrics"
            genius_url = genius_url.replace('--', '-')  # used to handle cases where substituted characters at the end of the name collide with the separator '-'

            print(genius_url)

            

            if url_existance(genius_url) == "Burrr! | Genius":
                with open('Problematic songs.csv', 'a', newline = '', encoding='utf-8') as file:
                    
                    fieldnames = ['link', 'year']
                    writer = csv.DictWriter(file, fieldnames=fieldnames)
                    #writer.writeheader()

                    year = ''.join([char for char in filename if char.isdigit()])
                    
                    writer.writerow({'link': genius_url, 'year': year})



for year in range(2002,2024):
    print(song_extractor(f"singles and artists/singles_{year}.csv"))
