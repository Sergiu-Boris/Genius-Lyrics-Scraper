'''
In this program I will do the analysis of the data and plot the results
'''

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import csv
from collections import Counter
import seaborn as sns

'''
I have 3 languages: italian, english and spanish
- english: 5 sentiment outcomes from 0 to 5
- spanish: 3 sentiment outcomes: POS, NEG, NEU
- italian: 3 sentiment outcomes: positive, negative or neutral
- french:  3 sentiment outcomes: positive, negative or neutral


Graphs:
- Bar chart for each language each year
- Line chart to verify the trend
'''

# Bar chard for english each year by imputing the filename
def bar_chart_eng(year):
    
    year = str(year)        # convert the input to string to avoid conflicts
    
    # loading the dataset of the year in question and plotting the barchart for english each year
    df = pd.read_csv(f'Sentiment/Sentiment_{year}.csv')
    english_df = df[df['Language'] == 'en']
    
    # creating the variables for the bar chart
    x = [x for x in range(0,6)]
    y = []
    for sentiment in range(0,6):
        y.append(int(english_df['Sentiment'].value_counts().get(f'{sentiment}',0)))         # counting each sentiment

    # preparing the plot
    plt.style.use('_mpl-gallery')
    fig, ax = plt.subplots()

    ax.bar(x, y, width=1, edgecolor= 'white', color='skyblue', linewidth=0.7)

    
    ax.set_xlabel('Sentiment')
    ax.set_ylabel('Sentiment Frequency')
    ax.set_title(f'Frequency of Sentiment of songs in English in {year}')


    return plt.show()


#print(bar_chart_eng(2003))

def bar_chart_it(year):
    year = str(year)
    df = pd.read_csv(f'Sentiment/Sentiment_{year}.csv')
    italian_df = df[df['Language'] == 'it']

    x = ['positive', 'negative']
    y = []
    for sentiment in x:
        y.append(int(italian_df['Sentiment'].value_counts().get(f'{sentiment}',0)))

    # preparing the plot
    plt.style.use('_mpl-gallery')
    fig, ax = plt.subplots()

    ax.bar(x, y, width=1, edgecolor= 'white', color='skyblue', linewidth=0.7)

    
    ax.set_xlabel('Sentiment')
    ax.set_ylabel('Sentiment Frequency')
    ax.set_title(f'Frequency of Sentiment of songs in Italian in {year}')

    
    return plt.show()

#print(bar_chart_it(2003))


def bar_chart_es(year):
    year = str(year)
    df = pd.read_csv(f'Sentiment/Sentiment_{year}.csv')
    spanish_df = df[df['Language'] == 'es']

    x = ['POS', 'NEG', 'NEU']
    y = []
    for sentiment in x:
        y.append(int(spanish_df['Sentiment'].value_counts().get(f'{sentiment}',0)))

    # preparing the plot
    plt.style.use('_mpl-gallery')
    fig, ax = plt.subplots()

    ax.bar(x, y, width=1, edgecolor= 'white', color='skyblue', linewidth=0.7)

    
    ax.set_xlabel('Sentiment')
    ax.set_ylabel('Sentiment Frequency')
    ax.set_title(f'Frequency of Sentiment of songs in Spanish in {year}')

    print(spanish_df)
    return plt.show()

#print(bar_chart_es(2003))

def bar_chart_fr(year):
    year = str(year)
    df = pd.read_csv(f'Sentiment/Sentiment_{year}.csv')
    spanish_df = df[df['Language'] == 'fr']

    x = ['positive', 'negative', 'neutral']
    y = []
    for sentiment in x:
        y.append(int(spanish_df['Sentiment'].value_counts().get(f'{sentiment}',0)))

    # preparing the plot
    plt.style.use('_mpl-gallery')
    fig, ax = plt.subplots()

    ax.bar(x, y, width=1, edgecolor= 'white', color='skyblue', linewidth=0.7)

    
    ax.set_xlabel('Sentiment')
    ax.set_ylabel('Sentiment Frequency')
    ax.set_title(f'Frequency of Sentiment of songs in Spanish in {year}')

    print(spanish_df)
    return plt.show()

#print(bar_chart_es(2003))

# This table displays the songs and the sentiments associated for the invoked year
def table(year):
    year = str(year)
    df = pd.read_csv(f'Sentiment/Sentiment_{year}.csv')
    
    data = df[['Song Title', 'Artist', 'Sentiment']].reset_index(drop=True)

    # Create the plot
    fig, ax = plt.subplots(figsize=(8, len(data) * 0.5))  # Adjust height based on rows
    ax.axis('tight')
    ax.axis('off')

    # Add the table
    table = ax.table(cellText=data.values, colLabels=data.columns, cellLoc='center', loc='center')
    table.auto_set_font_size(True)
    table.auto_set_column_width(col=list(range(len(data.columns))))

    plt.title(f'Songs and Sentiments ({year})', fontsize=14, weight='bold')

    return  plt.show()

#print(table(2003))

# plotting the trend graphs with Seaborn of positive songs
#this graph must run on a dataframe containing the counts of positive songs each year

'''
Here I took the liberty to classify the english emotion sentiment in just 2 categories: positive or negative, since the emotions expressed with the numbers don't suggest any neutrality
whatsoever...

The function trend graph will store in dictionaries the counts of positive, negative or neutral outcomes of the sentiment analysis and it will provide a plot for each emotion i demand
by calling it using 'pos', 'neg' or 'neu' as arguments, respectively positive, negative or neutral.
'''

def trend_graph(emotion):

    years = []  #create an empty list that will contain the dicitonaries for each year

    # iterate over the years 
    #NOTE: I started from 2003 because year 2002 doesn't contain any values and it would break the code. also year 2007 is empty, thus the graphs will plummet in that year

    for year in range(2003, 2025):
        df = pd.read_csv(f'Sentiment/Sentiment_{year}.csv')     # load the dataset of the year in question
        
        # count the sentiments for each language with the value_counts() method
        pos_es = int(df['Sentiment'].value_counts().get('POS',0))
        pos_en_1 = int(df['Sentiment'].value_counts().get('1',0))
        pos_en_2 = int(df['Sentiment'].value_counts().get('2',0))
        pos_en_5 = int(df['Sentiment'].value_counts().get('5',0))
        pos_it_fr = int(df['Sentiment'].value_counts().get('positive',0))
        total_pos = pos_es + pos_it_fr+ pos_en_1 + pos_en_2 + pos_en_5

        neg_es = int(df['Sentiment'].value_counts().get('NEG',0))
        neg_en_0 = int(df['Sentiment'].value_counts().get('0',0))
        neg_en_3 = int(df['Sentiment'].value_counts().get('3',0))
        nen_en_4 = int(df['Sentiment'].value_counts().get('4',0))
        neg_it_fr = int(df['Sentiment'].value_counts().get('negative',0))
        total_neg = neg_es + neg_it_fr + neg_en_0 + neg_en_3 + nen_en_4

        neu_es = int(df['Sentiment'].value_counts().get('NEU',0))
        neu_en = int(df['Sentiment'].value_counts().get('unknown',0))
        neu_it_fr = int(df['Sentiment'].value_counts().get('neutral',0))  
        total_neu = neu_es + neu_it_fr + neu_en
        
        # store the sentiments as dictionaries in the list 'years' instatiated above

        years.append({'Year':f'{year}','Positive': total_pos, 'Negative': total_neg, 'Neutral': total_neu})
        

    # here I create a dataframe from the list of dictionaries that will give me back the counts i will use in the plots dictated by the emotion I chose when calling the function
    # and also the labels for the y axis in the plot (even though I will rename them after)
    if emotion == 'pos':
        graph_df = [{'Year': entry['Year'], 'Positive': entry['Positive']} for entry in years]
        y_label = 'Positive'
    elif emotion == 'neg':
        graph_df = [{'Year': entry['Year'], 'Negative': entry['Negative']} for entry in years]
        y_label = 'Negative'
    elif emotion == 'neu': 
        graph_df = [{'Year': entry['Year'], 'Neutral': entry['Neutral']} for entry in years]
        y_label = 'Neutral'

    final_df = pd.DataFrame(graph_df)           # creating the dataframe I will use in the plot

    # plotting the graph with seaborn
    sns.set_theme(style="whitegrid")
    sns_plot = sns.lineplot(data=final_df, x='Year', y= y_label)
    
    sns_plot.set_xlabel("Year", fontsize=12)
    sns_plot.set_ylabel("Number of songs", fontsize=12)

    plt.title(f'Trend of songs with {y_label} sentiment over the years', fontsize=14, weight='bold')

    return plt.show()

print(trend_graph('neg'))