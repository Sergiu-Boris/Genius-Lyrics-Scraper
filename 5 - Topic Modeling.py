import pandas as pd
import numpy as np
import re
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import NMF, LatentDirichletAllocation
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import pyLDAvis
import pyLDAvis.lda_model
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import nltk
import string
import requests

# Download required NLTK data
nltk.download('punkt')
nltk.download('wordnet')
nltk.download('stopwords')

# Initialize lemmatizer
lemmatizer = WordNetLemmatizer()

# Complete english stopwords selection exrtapolated from Github
stopwords_list = requests.get("https://gist.githubusercontent.com/rg089/35e00abf8941d72d419224cfd5b5925d/raw/12d899b70156fd0041fa9778d657330b024b959c/stopwords.txt").content
extended_stop_words = set(stopwords_list.decode().splitlines()).union({'ahahah','eheh','justin','bieber','lalala','yeahyeah','uhuh','verse', 'whoa', 'ketra', 'sean', 'hey', 'skrrtskrrt', 'baby', 'ha', 'ohoh', 'ayy', 'nah', 'poi', 'tony', 'ohohoh', 'ooh', 'ay', 'pinguini', 'uhhuh', 'oh', 'tagiki', 'wanna', 'yeah', 'intro', 'huh', 'ehi', 'pow', 'uhoh uhoh', 'ive', 'outro', 'peppers', 'boom', 'repeat', 'uh', 'jovanotti', 'già', 'voluptyk', 'la', 'youve', 'yuh', 'caparezza', 'mmm', 'hook', 'red', 'dat', 'solo', 'nananananana', 'tattici', 'nucleari', 'uoh', 'thing', 'perry', 'ill', 'chorus', 'yah', 'youll', 'uhoh', 'lalalalala', 'oohoohooh', 'bridge', 'na', 'shakira', 'seh', 'rhove', 'effe', 'ah', 'ahah', 'chili', 'yo', 'dem', 'owo', 'waan', 'vasco', 'paul', 'weve', 'katy', 'rossi', 'ting', 'ohooh','gaga'})


def preprocess_lyrics(text, language):
    # Text cleaning
    if pd.isna(text):
        return ""
        
    lemmatizer = WordNetLemmatizer()
    text = str(text).lower()
    text = re.sub(r'\b(\w+)\s+\1\b', r'\1', text)  # Remove immediate word repeats
    text = re.sub(r"[^\w\s']", '', text)    # Remove special characters but keep apostrophes for contractions
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = re.sub(r'\d+', '', text)
    tokens = text.split()
    
    # Get language-specific stopwords
    try:
        if language == 'en':
            stop_words = set(stopwords_list.decode().splitlines())
        elif language == 'it':
            stop_words = set(stopwords.words('italian'))
        elif language == 'es':
            stop_words = set(stopwords.words('spanish'))
        elif language == 'fr':
            stop_words = set(stopwords.words('french'))
        elif language == 'pt':
            stop_words = set(stopwords.words('portuguese'))
        else:
            stop_words = set()
    except:
        stop_words = set()
        
    tokens = [lemmatizer.lemmatize(word) for word in tokens 
              if word not in stop_words and len(word) > 2]
    return ' '.join(tokens)

def get_topic_words(model, vectorizer, n_words=10):                 # default num words was 10, i tinkered with less and more words, but the results were either too reductive or too redundant
    # Get the top words for each topic with weights
    feature_names = vectorizer.get_feature_names_out()
    topics = {}
    for topic_idx, topic in enumerate(model.components_):
        # Get top words with their weights
        top_indices = topic.argsort()[:-n_words - 1:-1]
        top_words = [feature_names[i] for i in top_indices]
        top_weights = [topic[i] for i in top_indices]
        
        # Create weighted representation
        weighted_words = [f"{word}({weight:.2f})" for word, weight in zip(top_words, top_weights)]
        topics[f"Topic_{topic_idx}"] = {
            'words': " ".join(top_words),
            'weighted_words': " ".join(weighted_words),
            'top_words': top_words,
            'weights': top_weights
        }
    return topics

def safe_visualize_topics(model, dtm, vectorizer, year):
    # Generate visualizations with error handling
    try:
        # Normalize document-topic distributions to sum to 1
        doc_topic = model.transform(dtm)
        doc_topic_norm = doc_topic / doc_topic.sum(axis=1, keepdims=True)
        
        # Replace any NaN values with uniform distribution
        doc_topic_norm = np.nan_to_num(doc_topic_norm, nan=1/doc_topic.shape[1])
        
        # Create visualization data manually
        vis_data = pyLDAvis.prepare(
            topic_term_dists=model.components_ / model.components_.sum(axis=1)[:, np.newaxis],
            doc_topic_dists=doc_topic_norm,
            doc_lengths=np.array(dtm.sum(axis=1)).flatten(),
            vocab=vectorizer.get_feature_names_out(),
            term_frequency=np.array(dtm.sum(axis=0)).flatten()
        )
        
        os.makedirs('Topic_Visualizations', exist_ok=True)
        pyLDAvis.save_html(vis_data, f'Topic_Visualizations/topic_vis_{year}.html')
        
    except Exception as e:
        print(f"Could not create visualization for {year}: {str(e)}")

def topic_model_songs(csv_path, output_csv, num_topics=10, max_features=1000, use_nmf=True):             # default num topics was 5, but it felt too small sincethere were at least 50 songs per year, so I bumped the number up to 10
    # Perform enhanced topic modeling on songs with better error handling
    try:
        # Read data with error handling
        try:
            df = pd.read_csv(csv_path, names=['Song','Artist','Url','Lyrics','Language','Sentiment'])
        except Exception as e:
            print(f"Error reading {csv_path}: {str(e)}")
            return None, None, None
        
        # Check if we have enough data
        if len(df) < num_topics * 2:  # At least 2 docs per topic
            print(f"Not enough data in {csv_path} ({len(df)} documents)")
            return None, None, None
        
        # Enhanced preprocessing
        df['processed_lyrics'] = df.apply(
            lambda row: f"{row['Artist']} {preprocess_lyrics(row['Lyrics'], row['Language'])}", 
            axis=1)
        
        # Filter out empty documents after preprocessing
        df = df[df['processed_lyrics'].str.strip().astype(bool)]
        if len(df) == 0:
            print(f"No valid lyrics after preprocessing in {csv_path}")
            return None, None, None
        
        # Create document-term matrix with TF-IDF
        vectorizer = TfidfVectorizer(
            max_features=max_features,
            ngram_range=(1, 2),
            stop_words=list(extended_stop_words),
            max_df=0.85,
            min_df=2
        )
        
        try:
            dtm = vectorizer.fit_transform(df['processed_lyrics'])
        except ValueError as e:
            print(f"Vectorization failed for {csv_path}: {str(e)}")
            return None, None, None
        
        # Train model with appropriate algorithm
        if use_nmf:
            model = NMF(
                n_components=num_topics,
                init='nndsvd',
                random_state=42,
                max_iter=500  # Increased iterations
            )
        else:
            model = LatentDirichletAllocation(
                n_components=num_topics,
                learning_method='online',
                learning_offset=50.,
                random_state=42,
                max_iter=20
            )
        
        try:
            model.fit(dtm)
        except Exception as e:
            print(f"Model training failed for {csv_path}: {str(e)}")
            return None, None, None
        
        # Get topic assignments with normalization
        topic_results = model.transform(dtm)
        topic_results_norm = topic_results / topic_results.sum(axis=1, keepdims=True)
        topic_results_norm = np.nan_to_num(topic_results_norm, nan=1/num_topics)
        
        df['dominant_topic'] = topic_results_norm.argmax(axis=1)
        df['topic_confidence'] = topic_results_norm.max(axis=1)
        
        # Get topic descriptions
        topic_descriptions = get_topic_words(model, vectorizer)
        
        # Map topic descriptions to each song
        df['topic_description'] = df['dominant_topic'].apply(
            lambda x: topic_descriptions.get(f"Topic_{x}", {}).get('words', 'Unknown'))
        
        # Generate visualizations
        year = os.path.basename(csv_path).split('_')[-1].split('.')[0]
        safe_visualize_topics(model, dtm, vectorizer, year)
        
        # Save results
        output_df = df[['Song', 'Artist', 'dominant_topic', 'topic_confidence', 'topic_description']]
        os.makedirs('Topics', exist_ok=True)
        output_df.to_csv(output_csv, index=False)
        
        return model, vectorizer, output_df
    
    except Exception as e:
        print(f"Unexpected error processing {csv_path}: {str(e)}")
        return None, None, None

def process_years(start_year=2002, end_year=2024, use_nmf=True):
    # Process all CSV files with enhanced error handling
    results = {}
    successful_years = []
    
    for year in range(start_year, end_year + 1):
        input_csv = f'Sentiment/Sentiment_{year}.csv'
        output_csv = f'Topics/Topics_{year}.csv'
        
        if not os.path.exists(input_csv):
            print(f"File not found: {input_csv}")
            continue
            
        print(f"\nProcessing {input_csv}...")
        model, vectorizer, results_df = topic_model_songs(
            input_csv, output_csv, use_nmf=use_nmf)
        
        if results_df is not None:
            results[year] = results_df
            successful_years.append(year)
            print(f"Successfully processed {year}")
    
    # Combine results if we have any
    if results:
        combined_df = pd.concat(results.values(), ignore_index=True)
        combined_df.to_csv('all_years_song_topics.csv', index=False)
        print(f"\nSuccessfully processed years: {successful_years}")
        print("Combined results saved to all_years_song_topics.csv")
        return combined_df
    else:
        print("\nNo years were successfully processed.")
        return None

# Main execution with error handling
if __name__ == "__main__":
    try:
        print("Starting topic modeling...")
        final_results = process_years(2002, 2024, use_nmf=True)
        if final_results is not None:
            print("\nTopic modeling completed successfully!")
        else:
            print("\nTopic modeling completed with errors - check output for details")
    except Exception as e:
        print(f"Fatal error in main execution: {str(e)}")