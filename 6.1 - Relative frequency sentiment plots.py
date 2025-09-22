import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
from collections import defaultdict

def process_year_data(years_range):
    """
    Process sentiment data for each year and return organized data
    """
    year_data = defaultdict(lambda: defaultdict(int))
    total_songs_per_year = defaultdict(int)
    
    for year in years_range:
        filename = f"Sentiment/Sentiment_{year}.csv"
        
        # Check if file exists
        if not os.path.exists(filename):
            print(f"Warning: File {filename} not found. Skipping...")
            continue
            
        try:
            # Read the CSV file
            df = pd.read_csv(filename)
            
            # Process each song's sentiment
            for sentiment in df['Sentiment']:
                total_songs_per_year[year] += 1
                
                # Convert sentiment to combined category
                try:
                    # Try to convert to float
                    numeric_value = float(sentiment)
                    sentiment_category = map_sentiment_to_combined_category(numeric_value)
                    year_data[year][sentiment_category] += 1
                    
                except ValueError:
                    # Handle non-numeric sentiments
                    sentiment_lower = str(sentiment).lower().strip()
                    sentiment_category = map_text_sentiment_to_combined_category(sentiment_lower)
                    year_data[year][sentiment_category] += 1
                    
        except Exception as e:
            print(f"Error processing {filename}: {e}")
            continue
    
    return year_data, total_songs_per_year

def map_sentiment_to_combined_category(numeric_value):
    """
    Map numeric sentiment values to combined categories
    Very Negative + Negative = Negative
    Positive + Very Positive = Positive
    """
    if 0 <= numeric_value <= 2.5:
        return 'Negative'
    elif 2.5 < numeric_value <= 3.5:
        return 'Neutral'
    else:
        return 'Positive'

def map_text_sentiment_to_combined_category(text_sentiment):
    """
    Map text sentiment values to combined categories
    """
    text_sentiment = str(text_sentiment).lower().strip()
    
    if text_sentiment in ['very negative', 'extremely negative', 'negative', 'neg', '1', '2']:
        return 'Negative'
    elif text_sentiment in ['neutral', 'neu', '3']:
        return 'Neutral'
    elif text_sentiment in ['positive', 'pos', 'very positive', 'extremely positive', '4', '5']:
        return 'Positive'
    else:
        return 'Neutral'  # Default to neutral

def calculate_relative_frequencies(year_data, total_songs_per_year, years_range):
    """
    Calculate relative frequencies for each sentiment category per year
    """
    # Define combined sentiment categories
    sentiment_categories = ['Negative', 'Neutral', 'Positive']
    
    # Initialize data structure
    relative_freq_data = {category: [] for category in sentiment_categories}
    years_with_data = []
    
    for year in years_range:
        if year in year_data:
            years_with_data.append(year)
            total_songs = total_songs_per_year[year]
            
            for category in sentiment_categories:
                count = year_data[year].get(category, 0)
                relative_freq = (count / total_songs) * 100 if total_songs > 0 else 0
                relative_freq_data[category].append(relative_freq)
    
    return relative_freq_data, years_with_data

def create_line_plot(relative_freq_data, years_with_data):
    """
    Create a line plot showing the evolution of combined sentiment categories over years
    """
    plt.figure(figsize=(14, 8))
    
    # Define colors for each sentiment category
    colors = {
        'Negative': '#d32f2f',     # Red
        'Neutral': '#ffc107',      # Amber/Yellow
        'Positive': '#4caf50'      # Green
    }
    
    # Line styles for better differentiation
    line_styles = {
        'Negative': '--',
        'Neutral': ':',
        'Positive': '-'
    }
    
    # Marker styles
    markers = {
        'Negative': 's',      # Square
        'Neutral': 'o',       # Circle
        'Positive': 'D'       # Diamond
    }
    
    # Line widths for emphasis
    line_widths = {
        'Negative': 2.5,
        'Neutral': 2.0,
        'Positive': 2.5
    }
    
    # Plot each sentiment category
    for category, frequencies in relative_freq_data.items():
        if frequencies:  # Only plot if there's data
            plt.plot(years_with_data, frequencies, 
                    label=category, 
                    color=colors[category],
                    linestyle=line_styles[category],
                    marker=markers[category],
                    markersize=8,
                    linewidth=line_widths[category],
                    alpha=0.9,
                    markeredgecolor='white',
                    markeredgewidth=1)
    
    # Customize the plot
    plt.title('Evolution of Song Sentiment Categories (2002-2024)', 
              fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('Year', fontsize=12, fontweight='bold')
    plt.ylabel('Relative Frequency (%)', fontsize=12, fontweight='bold')
    
    # Set x-axis ticks to show all years with data
    plt.xticks(years_with_data, rotation=45)
    
    # Set y-axis limits for better visualization
    plt.ylim(0, 100)
    
    # Add grid
    plt.grid(True, alpha=0.3, linestyle='--')
    
    # Add legend
    plt.legend(loc='best', fontsize=11, framealpha=0.9, shadow=True)
    
    # Adjust layout
    plt.tight_layout()
    
    # Show plot
    plt.show()
    
    # Print summary statistics
    print_summary_statistics(relative_freq_data, years_with_data)

def print_summary_statistics(relative_freq_data, years_with_data):
    """
    Print summary statistics about the sentiment trends
    """
    print("\n" + "="*70)
    print("SENTIMENT TREND ANALYSIS SUMMARY (COMBINED CATEGORIES)")
    print("="*70)
    print("Negative = Very Negative + Negative")
    print("Positive = Positive + Very Positive")
    print("="*70)
    
    print(f"\nYears analyzed: {len(years_with_data)} years ({min(years_with_data)}-{max(years_with_data)})")
    
    # Calculate overall averages
    overall_avg = {}
    for category in relative_freq_data:
        frequencies = relative_freq_data[category]
        if frequencies:
            overall_avg[category] = np.mean(frequencies)
    
    print(f"\nOverall Averages:")
    for category, avg in overall_avg.items():
        print(f"  {category}: {avg:.1f}%")
    
    # Detailed statistics for each category
    for category in relative_freq_data:
        frequencies = relative_freq_data[category]
        if frequencies:
            avg_freq = np.mean(frequencies)
            max_freq = max(frequencies)
            min_freq = min(frequencies)
            max_year = years_with_data[np.argmax(frequencies)]
            min_year = years_with_data[np.argmin(frequencies)]
            
            print(f"\n{category}:")
            print(f"  Average: {avg_freq:.1f}%")
            print(f"  Maximum: {max_freq:.1f}% (in {max_year})")
            print(f"  Minimum: {min_freq:.1f}% (in {min_year})")
            
            # Trend analysis
            if len(frequencies) > 1:
                trend = "increasing" if frequencies[-1] > frequencies[0] else "decreasing"
                change = frequencies[-1] - frequencies[0]
                change_percent = abs(change)
                trend_symbol = "↗" if change > 0 else "↘" if change < 0 else "→"
                print(f"  Trend: {trend_symbol} {trend} ({change:+.1f}% change from {years_with_data[0]} to {years_with_data[-1]})")

def main():
    # Define the range of years to analyze
    years_range = range(2002, 2025)  # 2002 to 2024
    
    # Process data for each year
    print("Processing sentiment data from 2002 to 2024...")
    print("Combining categories: Very Negative + Negative = Negative, Positive + Very Positive = Positive")
    year_data, total_songs_per_year = process_year_data(years_range)
    
    if not year_data:
        print("No sentiment data found. Please check if the CSV files exist.")
        return
    
    # Calculate relative frequencies
    relative_freq_data, years_with_data = calculate_relative_frequencies(
        year_data, total_songs_per_year, years_range
    )
    
    # Create the line plot
    create_line_plot(relative_freq_data, years_with_data)

if __name__ == "__main__":
    main()