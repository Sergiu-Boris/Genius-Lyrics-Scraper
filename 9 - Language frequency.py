import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
from collections import defaultdict
import seaborn as sns

def process_sentiment_files(years_range):
    """
    Process sentiment CSV files for given years and extract language data
    """
    all_data = []
    yearly_data = defaultdict(lambda: defaultdict(int))
    
    for year in years_range:
        filename = f"Sentiment/Sentiment_{year}.csv"
        
        # Check if file exists
        if not os.path.exists(filename):
            print(f"Warning: File {filename} not found. Skipping...")
            continue
            
        try:
            # Read the CSV file
            df = pd.read_csv(filename)
            
            # Count languages for this year
            year_lang_counts = df['Language'].value_counts().to_dict()
            
            # Add to yearly data
            for lang, count in year_lang_counts.items():
                yearly_data[year][lang] = count
            
            # Add to overall data
            all_data.append(df)
            
        except Exception as e:
            print(f"Error processing {filename}: {e}")
    
    # Combine all data for overall counts
    if all_data:
        combined_df = pd.concat(all_data, ignore_index=True)
        overall_lang_counts = combined_df['Language'].value_counts().to_dict()
    else:
        overall_lang_counts = {}
    
    return overall_lang_counts, dict(yearly_data)

def create_overall_language_plot(overall_counts, years_range):
    """
    Create bar plot for overall language frequencies
    """
    if not overall_counts:
        print("No data available for plotting")
        return
    
    languages = list(overall_counts.keys())
    counts = list(overall_counts.values())
    
    plt.figure(figsize=(12, 8))
    bars = plt.bar(languages, counts, color='skyblue', edgecolor='black', alpha=0.8)
    
    # Add value labels on bars
    for bar, count in zip(bars, counts):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                str(count), ha='center', va='bottom', fontweight='bold')
    
    plt.title(f'Overall Language Frequencies ({years_range[0]}-{years_range[-1]})', 
              fontsize=16, fontweight='bold', pad=20)
    plt.xlabel('Language', fontsize=12)
    plt.ylabel('Number of Songs', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig('overall_language_frequencies.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_yearly_language_plot_stacked(yearly_data, years_range):
    """
    Create stacked bar plot for language frequencies by year (more readable version)
    """
    if not yearly_data:
        print("No yearly data available for plotting")
        return
    
    # Convert to DataFrame for easier manipulation
    years = sorted(yearly_data.keys())
    all_languages = sorted(set().union(*[set(data.keys()) for data in yearly_data.values()]))
    
    # Create matrix for stacked bars
    data_matrix = []
    for year in years:
        row = [yearly_data[year].get(lang, 0) for lang in all_languages]
        data_matrix.append(row)
    
    data_matrix = np.array(data_matrix)
    
    # Create stacked bar plot
    fig, ax = plt.subplots(figsize=(16, 10))
    
    # Colors for different languages
    colors = plt.cm.Set3(np.linspace(0, 1, len(all_languages)))
    
    # Plot stacked bars
    bottom = np.zeros(len(years))
    for i, lang in enumerate(all_languages):
        counts = data_matrix[:, i]
        bars = ax.bar(years, counts, bottom=bottom, label=lang, 
                     color=colors[i], alpha=0.8, edgecolor='white', linewidth=0.5)
        bottom += counts
    
    # Customize plot
    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Number of Songs', fontsize=12)
    ax.set_title('Language Frequency by Year (Stacked)', 
                 fontsize=16, fontweight='bold', pad=20)
    ax.legend(title='Languages', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(axis='y', alpha=0.3)
    ax.set_xticks(years)
    ax.set_xticklabels(years, rotation=45, ha='right')
    
    # Add total counts on top of each bar
    for i, year in enumerate(years):
        total = sum(yearly_data[year].values())
        ax.text(year, total + 0.5, str(total), ha='center', va='bottom', 
                fontweight='bold', fontsize=10)
    
    plt.tight_layout()
    plt.savefig('yearly_language_frequencies_stacked.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_yearly_language_plot_heatmap(yearly_data, years_range):
    """
    Create heatmap for language frequencies by year (alternative visualization)
    """
    if not yearly_data:
        print("No yearly data available for plotting")
        return
    
    # Convert to DataFrame
    years = sorted(yearly_data.keys())
    all_languages = sorted(set().union(*[set(data.keys()) for data in yearly_data.values()]))
    
    # Create data matrix for heatmap
    heatmap_data = []
    for year in years:
        row = [yearly_data[year].get(lang, 0) for lang in all_languages]
        heatmap_data.append(row)
    
    heatmap_data = np.array(heatmap_data)
    
    # Create heatmap
    fig, ax = plt.subplots(figsize=(14, 10))
    
    # Create heatmap with annotations
    im = ax.imshow(heatmap_data, cmap='YlOrRd', aspect='auto')
    
    # Set labels
    ax.set_xticks(np.arange(len(all_languages)))
    ax.set_yticks(np.arange(len(years)))
    ax.set_xticklabels(all_languages)
    ax.set_yticklabels(years)
    
    # Rotate x labels
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right", rotation_mode="anchor")
    
    # Add text annotations
    for i in range(len(years)):
        for j in range(len(all_languages)):
            if heatmap_data[i, j] > 0:
                text = ax.text(j, i, heatmap_data[i, j],
                              ha="center", va="center", color="black", fontweight="bold")
    
    # Add colorbar
    cbar = ax.figure.colorbar(im, ax=ax)
    cbar.set_label('Number of Songs', rotation=270, labelpad=20)
    
    ax.set_title('Language Frequency by Year (Heatmap)', 
                 fontsize=16, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig('yearly_language_frequencies_heatmap.png', dpi=300, bbox_inches='tight')
    plt.show()

def create_yearly_language_plot_line(yearly_data, years_range):
    """
    Create line plot for language trends over time
    """
    if not yearly_data:
        print("No yearly data available for plotting")
        return
    
    # Convert to DataFrame
    years = sorted(yearly_data.keys())
    all_languages = sorted(set().union(*[set(data.keys()) for data in yearly_data.values()]))
    
    # Create line plot
    fig, ax = plt.subplots(figsize=(14, 8))
    
    # Colors for different languages
    colors = plt.cm.Set3(np.linspace(0, 1, len(all_languages)))
    
    # Plot each language as a line
    for i, lang in enumerate(all_languages):
        counts = [yearly_data[year].get(lang, 0) for year in years]
        ax.plot(years, counts, marker='o', linewidth=2.5, markersize=8, 
                label=lang, color=colors[i])
    
    # Customize plot
    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Number of Songs', fontsize=12)
    ax.set_title('Language Trends Over Time', fontsize=16, fontweight='bold', pad=20)
    ax.legend(title='Languages', bbox_to_anchor=(1.05, 1), loc='upper left')
    ax.grid(True, alpha=0.3)
    ax.set_xticks(years)
    
    # Add some padding for better visualization
    ax.set_ylim(bottom=0)
    
    plt.tight_layout()
    plt.savefig('yearly_language_trends_line.png', dpi=300, bbox_inches='tight')
    plt.show()

def main():
    # Define the range of years to process
    years_range = range(2002, 2025)  # 2002 to 2024
    
    # Process all CSV files
    print("Processing sentiment files...")
    overall_counts, yearly_data = process_sentiment_files(years_range)
    
    # Create plots
    print("Creating plots...")
    
    # Overall language frequencies plot
    create_overall_language_plot(overall_counts, years_range)
    
    # Yearly language frequencies plots (multiple options)
    create_yearly_language_plot_stacked(yearly_data, years_range)
    create_yearly_language_plot_heatmap(yearly_data, years_range)
    create_yearly_language_plot_line(yearly_data, years_range)
    
    # Print summary statistics
    print("\nSummary Statistics:")
    print(f"Total songs processed: {sum(overall_counts.values())}")
    print(f"Languages found: {list(overall_counts.keys())}")
    print(f"Years with data: {list(yearly_data.keys())}")
    
    # Print yearly breakdown
    print("\nYearly Breakdown:")
    for year in sorted(yearly_data.keys()):
        total = sum(yearly_data[year].values())
        print(f"{year}: {total} songs - {dict(yearly_data[year])}")

if __name__ == "__main__":
    main()