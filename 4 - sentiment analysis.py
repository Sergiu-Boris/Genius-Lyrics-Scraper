'''
IMPORTING REQUIRED LIBRARIES
For the sentiment analysis, we will use the following libraries:
- nltk: Natural Language Toolkit, a library for natural language processing
- csv: to read and write csv files
- pandas: for data manipulation
- numpy: for numerical operations
- langdetect: for language detection
- pysentimiento: a library for sentiment analysis in Spanish
- feel_it: a library for sentiment analysis in Italian
- transformers: a library for natural language processing required as a dependency for the feel_it library
'''

import nltk
import csv
import pandas as pd
import numpy as np
import re
import os
import langdetect
nltk.download('stopwords')
nltk.download('punkt')
nltk.download('wordnet')
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
from nltk.stem import WordNetLemmatizer
from nltk.probability import FreqDist
from nltk.classify import NaiveBayesClassifier
from langdetect import detect
from pysentimiento import create_analyzer
import transformers
from feel_it import SentimentClassifier
from langdetect import detect, LangDetectException
from textblob import TextBlob
from textblob_fr import PatternTagger, PatternAnalyzer

# -------------------------------------------------------------------------------------------------------------------
# Creating the training dataset for the English language and using the Naive Bayes classifier to train the model
# -------------------------------------------------------------------------------------------------------------------

# Opening the training dataset
sample_df = pd.read_csv('training set.csv')

# Creating a copy of the dataframe and coverting it into a list of tuples to be used as a feature set
text_sentiment_df = sample_df[['text', 'label']].copy()
tx_sen_ls = text_sentiment_df.values.tolist()
tl = tuple(tx_sen_ls)

# Creating the feature set for testing and training
# The dataset I used is already randomized so I can just split it into training and testing sets and i test half of the dataset agains it's other half
# (since the dataset contained an uneven number of entries I removed one)
def document_features(words):
    return {word: True for word in words}

feature_sets = [(document_features(word_tokenize(text)), sentiment) for (text, sentiment) in tl]
train_set, test_set = feature_sets[208404:], feature_sets[:208404]

# Training the Naive Bayes classifier
classifier = NaiveBayesClassifier.train(train_set)

# Evaluation of the classifier
import nltk.classify.util
accuracy = nltk.classify.util.accuracy(classifier, test_set)
print(f'Accuracy: {accuracy * 100:.2f}%')


#------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# Defining a function that gives as an output a dataframe containing the sentiment of each song
# after recognizing the language and utilizing the appropriate training dataset and saving it to a new dedicated CSV file

# Fucntion that asks as imputs the text to tokenize and the language in order to remove stopwords according to each language
def remove_stopwords(tokens, language):
    stop_words = set(stopwords.words(language))
    return [word for word in tokens if word.lower() not in stop_words]


# Function that handles exceptions in language detection (there are some empty Lyrics rows)
def detect_safe(text):
    try:
        return detect(text) if text.strip() else 'unknown'
    except (LangDetectException, TypeError):
        return 'unknown'
    




'''
This function is the main focus of the analysis:
- It takes the name of a csv file containing the songs as an imput
- Due to some issues with the encoding of the csv files, I had to convert the 'Lyrics' column to string and fill the empty ones with empty strings
- Then it applies a language detector from the langdetect library and adds a column in the dataframe containing the language to feed to the following for loop of the sentiment analysis
- Then it initializes the sentiment analyzers for Spanish and Italian to keep them available
- Then it makes a new column 'Sentiment' in the dataframe with the default value 'unknown' that will be replaced by the outcome of the sentiment anlysis
- The For loop iterates trough the dataframe and assigns to each song the sentiment
- Lastly the updated dataframe is converted to a csv file and stored
'''
def sentiment_analysis(file, year):
    
    

    # Loading file into a dataframe
    df = pd.read_csv(file, names=['Song','Artist','Url','Lyrics'])
    

    # Convert non-string values in 'Lyrics' to empty strings
    df['Lyrics'] = df['Lyrics'].fillna('')

    # Language detection and creation of a dedicated dataframe column
    df['Language'] = df['Lyrics'].apply(detect_safe)      #now the dataframe has an additional column 'Language'
    

    # Initialization of sentiment analyzers for Italian and Spanish
    transformers.logging.set_verbosity(transformers.logging.ERROR)
    emotion_analyzer_es = create_analyzer(task="sentiment", lang="es")
    sentiment_classifier_it = SentimentClassifier()

    # Meat of the program:
    for i in range(len(df)):
        
        if df.loc[i,'Lyrics'] == '':
            print('No text here')
        else:
            if df.loc[i, 'Language'] == 'en':

                # This function relies on the Native Bayes classifier trained on the English dataset 'text.csv'
                def classify_sentiment(song):
                    tokens = word_tokenize(song)
                    filtered_tokens = remove_stopwords(tokens, 'english')
                    features = document_features(filtered_tokens)
                    return classifier.classify(features)
                
                df.loc[i, 'Sentiment'] = classify_sentiment(df.loc[i, 'Lyrics'])


            elif df.loc[i, 'Language'] == 'es':

                # This prediction is based on the analyzer provided by pysentimiento
                tokens_es = word_tokenize(df.loc[i, 'Lyrics'])
                filtered_tokens_es = remove_stopwords(tokens_es, 'spanish')
                prediction = emotion_analyzer_es.predict(" ".join(filtered_tokens_es))
                df.loc[i, 'Sentiment'] = prediction[0] if isinstance(prediction, list) else prediction.output

            elif df.loc[i, 'Language'] == 'it':

                # This prediction is based on the analyzer provided by feel_it
                prediction = sentiment_classifier_it.predict(remove_stopwords(word_tokenize(df.loc[i, 'Lyrics']), 'italian'))
                df.loc[i, 'Sentiment'] = prediction[0] if isinstance(prediction, list) else prediction.output

            elif df.loc[i, 'Language'] == 'fr':

                # Function that analyses sentiment of songs in french
                def analyze_french_sentiment(text):
                    blob = TextBlob(text, pos_tagger=PatternTagger(), analyzer=PatternAnalyzer())
                    sentiment = blob.sentiment[0]  # polarity score (-1 to 1)
                    
                    # Convert polarity score to sentiment label
                    if sentiment > 0.2:
                        return 'positive'
                    elif sentiment < -0.2:
                        return 'negative'
                    else:
                        return 'neutral'

                # French sentiment analysis using TextBlob with French support
                tokens_fr = word_tokenize(df.loc[i, 'Lyrics'])
                filtered_tokens_fr = remove_stopwords(tokens_fr, 'french')
                df.loc[i, 'Sentiment'] = analyze_french_sentiment(" ".join(filtered_tokens_fr))

            else:
                df.loc[i, 'Sentiment'] = 'unknown'


    # Create a new directory to store the songs with sentiment
    directory = 'Sentiment'
    os.makedirs(directory, exist_ok=True)

    # Save the updated dataframe to a new CSV file
    df.to_csv('Sentiment/Sentiment_'+ f'{year}' + '.csv', index=False)

    return df


# Iterate the funcion trough all the years to create the files with sentiment and language
for year in range(2002,2025):
    sentiment_analysis(f'Songs with lyrics/Song_lyrics_{year}.csv',year)


