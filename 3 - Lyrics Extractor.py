from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import os
import re
import csv
import requests
from bs4 import BeautifulSoup


'''
The website stucture changed, now there is some text before the square brachets that contain the song structure information
Next steps:
- Verify if there is a square bracket in the body of text
    - If yes, probably the song is normal and has the additional useless information
    - If not there is a probability of not having any indication, so I have to flag the song for further investigation
- Verify whether there is some text before the first square bracket
    - If yes, remove that text to have only the information pertaining to the song
    - if not there might be an issue and the song starts immediately
- Remove the square brackets so I am left only with the plain text of the song


'''

# Genius Page structure
base_url = "https://genius.com/"

# Function that returns the title of the page: if it doesn't exist the title will be "Burr! Genius"
def url_existance(url):
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
    driver.get(url)

    time.sleep(4)

    title = driver.title
    driver.quit()

    return title

# Function to remoove square brackets in the html class containing the song: Indicators of the song structures are contained in square brackets (if there are any, but this will be addressed in a condition later)
def remove_square_brackets(input_string):
    result = re.sub(r'\[.*?\]', '', input_string)
    return result.strip()


# This function returns the lyrics of a song from the Genius webpage
def lyrics_extractor(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    lyrics_container = soup.find_all('div', class_="Lyrics__Container-sc-3d1d18a3-1 bjajog")
    lyrics = [element.get_text(separator=' ') for element in lyrics_container]
    text = lyrics[0]

    # Verify if there is a [ because Most of the songs contain structure indicators in square brackets and in this way the introductory information can be bypassed
    # I need to store the songs without square brackets because i'll have to manually remove the introduction if is captured by the algorithm
    if '[' in text:
        index = text.find('[')
        if index != 0:
            new_text = text[index:]
        else:
            new_text = text
    else:
        print('No square brackets found: There might be an issue with the lyrics')
        with open('absent brackets.csv', 'a', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=['Url','Status'])
            writer.writerow({'Url': url, 'Status': 'No square bracket found'})

        new_text = text
            
    return remove_square_brackets(new_text) #new_lyrics 



# Then the artist name follows with a hyphen line (artist name has to be capitalized and each space has to be substituted with a hyphen) ""https://genius.com/Sia-cheap-thrills-lyrics"
# Since I stored the artist name and the song title in a csv file I can access them and modify the names according to my needs:
def song_extractor(filename):

    directory = 'Songs with lyrics'
    os.makedirs(directory, exist_ok = True)

    year = ''.join([char for char in filename if char.isdigit()])
    output_file = os.path.join(directory,str('Song_lyrics_' + year + '.csv'))

    with open(filename, 'r', encoding='utf-8') as infile:
        reader_in = csv.DictReader(infile)

        for row in reader_in:
        
            
            # If an artist is featring another artis the "feat" part must be removed since Genius does not recognize it, BUT sometimes the feat is substituted by and
            if 'feat' in row['artist'].lower():
                row['artist'] = row['artist'].lower().split('feat')[0].strip()

            # Sometimes the FIMI website put the artit name in a different format like "X and Y" or "X & Y" or with the featuring, and in the Genius Website it shows as a featured artist
            # I need to verify if the first name of the artist is enough to find the song otherwise i need to remove the second set of names from the artist name
            # Each artist name and song is a string so I can manipulate it in a satisfactory manner

            # Also an issue occurs when there are special characters like å, é, è, etc. that need to be replaced with their English equivalent

            # Another Issue: In fimi sometimes the character / separates 2 artists and on the Genius website the second one is not present https://genius.com/max-pezzali-/-883-lo-strano-percorso-lyrics

            # CLAUSE CHECKING: If the genius page is invalid then a <title> will appear containing the text "Burrr! | Genius", this can be used to perform the additional modification of altering the title to avoid the aforementione d featuring issue
            
            fin_artist = row['artist']
            fin_song = row['song']

            artist = row['artist'].lower()
            song = row['song'].lower()

            # Adding exception for particular spelling cases and one-off artist denominations
            if artist == 'måneskin':
                artist = 'maneskin'
            
            if artist == 'avril':
                artist = 'avril-lavigne'
            
            if artist == 'p!nk':
                artist = 'p-nk'

            
            artist = artist.replace("'",'').replace(':','').replace('_','-').replace(' ', '-').replace('+','').replace('#','').replace('¥','').replace('$','s').replace('?','').replace('!','').replace('.','').replace('$','s').replace('(', '').replace(')', '').replace('[', '').replace(']', '').replace('å', 'a').replace('&', 'and').replace(',', '').replace('\'',' ').replace('/',' ').replace('.', '').replace('é','e').replace('è','e').replace('à','a').replace('ù','u').replace('ò','o').replace('ì','i').lower()
            artist = artist.replace('f**k', 'fuck')
            artist = artist.replace('  ','-').replace('*','').replace('ã','a').replace('á', 'a').replace('ñ','n').replace('ë','e').replace('è','e').replace('é','e').replace('ê','e').replace('à','a').replace('á','a').replace('ù','u').replace('ò','o').replace('ó','o').replace('ì','i').replace('í','i').replace('ú','u').replace('ü','u').replace('¿','').replace('¡','') # failsafe for replacing the accented letters


            song = song.replace('%','').replace("'",'').replace(':','').replace('_','-').replace(' ', '-').replace('+','').replace('.','').replace('#','').replace('¥','').replace('$','s').replace('?','').replace('!','').replace('$','s').replace('(', '').replace(')', '').replace('[', '').replace(']', '').replace('å', 'a').replace('&', 'and').replace(',', '').replace('\'',' ').replace('/',' ').replace('.', '').replace('!', '-').replace('à','a').replace('ù','u').replace('ò','o').replace('ì','i').replace('é','e').replace('è','e').lower()
            song = song.replace('f**k', 'fuck')
            song = song.replace('  ','-').replace('*','').replace('ã','a').replace('á', 'a').replace('ñ','n').replace('ë','e').replace('è','e').replace('é','e').replace('ê','e').replace('à','a').replace('á','a').replace('ù','u').replace('ò','o').replace('ó','o').replace('ì','i').replace('í','i').replace('ú','u').replace('ü','u').replace('¿','').replace('¡','') # failsafe for replacing the accented letters

            genius_url = f"{base_url}{artist}-{song}-lyrics"
            genius_url = genius_url.replace('--', '-')  # used to handle cases where substituted characters at the end of the name collide with the separator '-'

            print('Original search Url: ' + genius_url)

            # Refreshing the stored urls to avoid repetitions when a song is not present
            lyrics = ''
            correct_url = ''

            # This part of the code verifies the existance of the link on Genius and if not it pulls it from the Problematic songs.csv where I manually found the links for the missing titles
            if url_existance(genius_url) == "Burrr! | Genius":                                          # This one uses the webdriver
                with open('Problematic songs.csv', 'r', encoding='utf-8') as verification:

                    reader_ver = csv.DictReader(verification, fieldnames = ['link', 'year'])

                    for row in reader_ver:

                        if row['link'] == genius_url:
                            if '# https:' in row['year']:
                                index = row['year'].index('#')
                                correct_url = row['year'][(int(index)+1):]
                                print('Problematic song url: '+ correct_url)
                                lyrics = lyrics_extractor(correct_url)

                            else:
                                with open('Not on Genius.csv', 'a', newline = '', encoding='utf-8') as file:
                                    
                                    writer_ver = csv.DictWriter(file, fieldnames=['link', 'year'])

                                    year = ''.join([char for char in filename if char.isdigit()])
                                    
                                    writer_ver.writerow({'link': genius_url, 'year': year})

                                    correct_url = genius_url
                                    print('Not on Genius url: ' + correct_url)
                                    lyrics = ''
                        else:
                            print('Searching for right url in Problematic songs...')
                                                         
            else:
                correct_url = genius_url
                print('Healthy Genius url: ' + correct_url)
                lyrics = lyrics_extractor(correct_url)

            with open(output_file, 'a', newline='',encoding='utf-8') as outfile:
                writer_out = csv.DictWriter(outfile, fieldnames = ['Song','Artist','Url','Lyrics'])
                writer_out.writerow({'Song': fin_song,'Artist': fin_artist,'Url': correct_url, 'Lyrics': lyrics})
                outfile.close()

            print('-------------------------------------------------------------------------------------------------------------------------------------------------')

    infile.close()
    
    return 'All done'


'''
for year in range(2024,2025):
    print(song_extractor(f"singles and artists/singles_{year}.csv"))
'''


# This is used to manually exctract lyrics whenever the HTML class deviates from the one contained in lyrics_extractor (thankfully only few exceptions were made)
def lyrics_extractor_exception(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    lyrics_container = soup.find_all('div', class_="Lyrics__Container-sc-39b434ea-1 gHGicG")        # there is a high chance that during the class changed to this one
    lyrics = [element.get_text(separator=' ') for element in lyrics_container]
    text = lyrics[0]
    
    # Verify if there is a [ because Most of the songs contain structure indicators in square brackets and in this way the introductory information can be bypassed
    # I need to store the songs without square brackets because i'll have to manually remove the introduction if is captured by the algorithm
    if '[' in text:
        index = text.find('[')
        if index != 0:
            new_text = text[index:]
        else:
            new_text = text
    else:
        print('No square brackets found: There might be an issue with the lyrics')
        with open('absent brackets.csv', 'a', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=['Url','Status'])
            writer.writerow({'Url': url, 'Status': 'No square bracket found'})

        new_text = text
    
    polished_text = remove_square_brackets(new_text)

    # This is used to avoid wrongful detection of the lyrics containing additional quotation marks, I save them into a dummy file and copy them into the Songs with lyrics files
    with open('temporary_song.csv', 'a', newline='',encoding='utf-8') as outfile:
                writer_out = csv.DictWriter(outfile, fieldnames = ['Song','Artist','Url','Lyrics'])
                writer_out.writerow({'Song': 'A','Artist': 'B','Url': url, 'Lyrics': polished_text})
                outfile.close()
            
    return 'Done' #new_lyrics


#print(lyrics_extractor_exception('https://genius.com/Fsk-satellite-ansia-no-lyrics'))

# This is used to extract manually from Angolotesti more obscure italian songs not found on Genius
def angolotesti(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    lyrics_container = soup.find_all('div', class_="testo")
    lyrics = [element.get_text(separator=' ').strip() for element in lyrics_container]
    text = " ".join(lyrics)
    cleaned_text = text.replace('\r', '').replace('\n', '').replace('\t', '')
    with open('temporary_song.csv', 'a', newline='',encoding='utf-8') as outfile:
                writer_out = csv.DictWriter(outfile, fieldnames = ['Song','Artist','Url','Lyrics'])
                writer_out.writerow({'Song': 'A','Artist': 'B','Url': url, 'Lyrics': cleaned_text})
                outfile.close()
    return cleaned_text

print(angolotesti('https://www.angolotesti.it/L/testi_canzoni_luca_butera_47273/testo_canzone_wow!_una_star_cosi_vera_832438.html'))

