import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

def plot_topics(year):
    
    if year in range(2002,2025):
        # Read the CSV file
        df = pd.read_csv(f'Topics/Topics_{year}.csv')

        # Get unique topics with their descriptions
        unique_topics = df[['dominant_topic', 'topic_description']].drop_duplicates().sort_values('dominant_topic')

        # Count songs per topic
        topic_counts = df['dominant_topic'].value_counts().sort_index()

        # Create the visualization with more height to accommodate the legend
        plt.figure(figsize=(14, 12))

        # Create bar chart with colors from a colormap
        colors = plt.cm.Set3(np.linspace(0, 1, len(topic_counts)))
        bars = plt.bar(range(len(topic_counts)), topic_counts.values, color=colors)

        # Customize the chart
        plt.title(f'Topic Distribution of {year} Songs', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel('Topic ID', fontsize=12)
        plt.ylabel('Number of Songs', fontsize=12)

        # Set x-axis labels with just topic IDs
        plt.xticks(range(len(topic_counts)), [f"Topic {int(id)}" for id in topic_counts.index])

        # Add value labels on top of bars
        for i, v in enumerate(topic_counts.values):
            plt.text(i, v + 0.1, str(v), ha='center', va='bottom', fontweight='bold')

        # Create legend with full topic descriptions below the chart
        legend_labels = [f"Topic {int(row['dominant_topic'])}: {row['topic_description']}" 
                        for _, row in unique_topics.iterrows()]
        plt.legend(bars, legend_labels, title='Topic Descriptions', 
                bbox_to_anchor=(0.5, -0.2), loc='upper center', 
                ncol=2, fontsize=9)  # 2 columns for better layout

        # Adjust layout to make room for the legend
        plt.tight_layout(rect=[0, 0.1, 1, 0.95])  # Leave space at the bottom for legend

        # Create directory if it doesn't exist
        os.makedirs('Topic Plots', exist_ok=True)
        
        # Save the plot as PNG
        plt.savefig(f'Topic Plots/Topic_distribution_{year}.png', dpi=300, bbox_inches='tight')

        # Show the plot, toggle the # t0 visualize
        #plt.show()

        # Print summary information
        print("Topic Distribution Summary:")
        print("=" * 50)
        for topic_id, count in topic_counts.items():
            topic_desc = unique_topics[unique_topics['dominant_topic'] == topic_id]['topic_description'].values[0]
            print(f"Topic {int(topic_id)}: {count} songs")
            print(f"   Description: {topic_desc}")
            print()
    else:
        return 'Year out of range'
    

for year in range(2002,2025):
    print(plot_topics(year))