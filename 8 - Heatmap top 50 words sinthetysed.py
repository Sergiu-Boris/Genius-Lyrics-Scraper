import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re
import numpy as np

# Define words to remove (connectives and verbs in Italian, English, and Spanish)
WORDS_TO_REMOVE = {
    'english': {
        'connectives': {'the', 'a', 'an', 'and', 'or', 'but', 'if', 'because', 'as', 'while', 
                       'when', 'where', 'so', 'for', 'of', 'to', 'in', 'on', 'at', 'by', 'with',
                       'that', 'this', 'these', 'those', 'it', 'its', 'they', 'them', 'their', "nor", "yet",
                       "although", "though", "even though","because", "since", "so that", "in order that", "unless", "until",
                       "after", "before", "once", "where", "whereas", "whether","furthermore", "moreover", "additionally", "also", "besides",
                       "in addition", "not only... but also","therefore", "thus", "consequently", "hence", "as a result","accordingly", "for this reason",
                       "however", "nevertheless", "nonetheless", "on the contrary", "conversely","on the other hand", "instead", "rather", "still", "in contrast",
                       "for example", "for instance", "specifically", "in particular","indeed", "in fact", "certainly",
                       "first", "second", "third", "next", "then", "finally", "meanwhile","subsequently", "previously", "formerly", "initially",
                       "in conclusion", "to summarize", "to conclude", "in summary","in brief", "all in all", "overall"
                       },
        'verbs': {'is', 'am', 'are', 'was', 'were', 'be', 'being', 'been', 'have', 'has', 'had',
                 'do', 'does', 'did', 'can', 'could', 'shall', 'should', 'will', 'would', 'may',
                 'might', 'must', 'get', 'got', 'make', 'made',"be", "have", "do", "say", "get", "make", "go", "know", "take", "see",
                 "come", "think", "look", "want", "give", "use", "find", "tell", "ask","work", "seem", "feel", "try", "leave", "call",
                 "become", "begin", "bring", "buy", "choose", "come", "drink", "drive","eat", "fall", "fly", "forget", "hear", "keep", "learn", "let", "lie",
                 "lose", "mean", "meet", "pay", "put", "read", "run", "send", "sing","sit", "sleep", "speak", "spend", "stand", "swim", "teach", "understand","win", "write",
                 "accept", "allow", "ask", "believe", "change", "clean", "cook", "dance","describe", "enjoy", "help", "happen", "include", "jump", "like", "live",
                 "love", "move", "need", "open", "play", "remember", "start", "stop","talk", "travel", "turn", "use", "visit", "walk", "work", "wait"
                 }
    },
    'italian': {
        'connectives': {'il', 'lo', 'la', 'i', 'gli', 'le', 'un', 'uno', 'una', 'e', 'o', 'ma', 
                       'se', 'perché', 'come', 'mentre', 'quando', 'dove', 'così', 'per', 'di',
                       'a', 'da', 'in', 'con', 'su', 'per', 'tra', 'fra', 'questo', 'questa',
                       'quello', 'quella', 'ciò', 'che', 'cui',
                       "ed", "oppure", "ovvero", "ma", "però", "anzi", "cioè", "infatti",
                       "né", "anche", "pure", "altresì", "dunque", "quindi", "allora", "perciò",
                       "che", "perché", "poiché", "giacché", "siccome", "come", "quando", "mentre",
                       "appena", "dopo", "prima", "finché", "affinché", "perché", "se", "qualora",
                       "benché", "sebbene", "nonostante", "malgrado", "quantunque", "cosicché",
                       "inoltre", "anche", "altresì", "per di più", "parimenti", "soprattutto",
                       "dunque", "pertanto", "ecco perché", "in effetti", "infatti",
                       "quindi", "dunque", "perciò", "di conseguenza", "allora", "in tal modo",
                       "tuttavia", "comunque", "nondimeno", "al contrario", "invece", "piuttosto","altrimenti", "altrimenti",
                       "prima", "in primo luogo", "successivamente", "poi", "in seguito", "infine","da ultimo", "per ultimo", "per concludere",
                       "ad esempio", "per esempio", "in particolare", "come", "tra l'altro",
                       "in conclusione", "per concludere", "in sintesi", "dunque", "quindi", "insomma"
                       },
        'verbs': {'essere', 'sono', 'sei', 'è', 'siamo', 'siete', 'sono', 'stare', 'stato',
                 'avere', 'ho', 'hai', 'ha', 'abbiamo', 'avete', 'hanno', 'fare', 'faccio',
                 'fai', 'fa', 'facciamo', 'fanno', 'potere', 'posso', 'puoi', 'può', 'volere',
                 'voglio', 'vuoi', 'vuole'}
    },
    'spanish': {
        'connectives': {'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas', 'y', 'o', 'pero',
                       'si', 'porque', 'como', 'mientras', 'cuando', 'donde', 'así', 'para',
                       'de', 'a', 'en', 'con', 'por', 'sobre', 'este', 'esta', 'ese', 'esa',
                       'que', 'cual',"e", "ni", "pero", "mas", "aunque", "sino" "u", "ora", "bien",
                       "que", "porque", "pues", "ya que", "como", "cuando", "mientras", "a pesar de que",
                       "a fin de que", "para que", "si", "aunque", "aun cuando", "según", "a medida que",
                       "además", "también", "asimismo", "igualmente", "incluso", "hasta", "no solo",
                       "por ello", "por eso", "de ahí que", "pues bien", "en efecto",
                       "por tanto", "por consiguiente", "así que", "de modo que", "luego", "entonces",
                       "entonces", "entonces", "por lo tanto","sin embargo", "no obstante", "en cambio", "al contrario", "antes bien",
                       "por el contrario", "ahora bien","primero", "en primer lugar", "luego", "después", "a continuación", "finalmente",
                       "para terminar", "por último", "en último lugar","por ejemplo", "así", "verbigracia", "pongamos por caso", "en particular",
                       "en resumen", "en conclusión", "en definitiva", "en suma", "total", "al fin y al cabo"
                       },
        'verbs': {'ser', 'soy', 'eres', 'es', 'somos', 'son', 'estar', 'estoy', 'estás', 'está',
                 'tener', 'tengo', 'tienes', 'tiene', 'haber', 'he', 'has', 'ha', 'hacer', 'hago',
                 'haces', 'hace', 'poder', 'puedo', 'puedes', 'puede', 'querer', 'quiero', 'quieres'
                 "hablar", "comer", "vivir", "amar", "temer", "partir", "estudiar", "trabajar",
                 "escuchar", "mirar", "caminar", "bailar", "cantar", "limpiar", "cocinar",
                 "ser", "estar", "tener", "hacer", "ir", "venir", "poder", "saber", "querer",
                 "decir", "ver", "dar", "poner", "salir", "seguir", "conseguir", "encontrar",
                 "pensar", "entender", "empezar", "comenzar", "perder", "volver", "encontrar",
                 "sentir", "dormir", "morir", "pedir", "servir", "repetir", "elegir",
                 "necesitar", "gustar", "encantar", "interesar", "parecer", "llamar", "llevar",
                 "dejar", "esperar", "buscar", "encontrar", "llamar", "llegar", "llevar",
                 "pasar", "quedar", "recibir", "recordar", "sentir", "tomar", "tratar",
                 "levantarse", "lavarse", "ducharse", "vestirse", "acostarse", "despertarse",
                 "afeitarse", "maquillarse", "llamarse", "sentirse", "equivocarse", "irse"
                 }
    },
    'french':{
        'connectives': {"et", "ou", "mais", "donc", "or", "ni", "car","que", "quand", "comme", "si", "lorsque", "puisque",
                        "parce que", "alors que", "bien que", "pour que",
                        "afin que", "à moins que", "jusqu'à ce que", "pendant que",
                        "dès que", "quoique", "sans que","de plus", "en outre", "également", "ainsi que", "par ailleurs",
                        "en effet", "effectivement", "c'est-à-dire","ainsi", "alors", "c'est pourquoi", "par conséquent", "donc",
                        "de ce fait", "en conséquence", "si bien que", "dès lors",
                        "cependant", "pourtant", "toutefois", "néanmoins", "par contre","en revanche", "au contraire", "malgré", "malgré tout",
                        "premièrement", "deuxièmement", "ensuite", "puis", "en premier lieu",
                        "enfin", "finalement", "pour commencer", "après", "avant", "d'abord","en conclusion", "pour conclure",
                        "en résumé", "en somme", "finalement","par exemple", "notamment", "entre autres"},
        'verbs': {"être", "avoir", "aller", "parler", "écouter", "manger", "regarder","donner", "trouver", "demander", "passer", "rester", "montrer", "porter",
                   "jouer", "gagner", "chercher", "laisser", "envoyer", "essayer", "oublier","finir", "choisir", "réussir", "grandir", "obéir", "désobéir", "agir",
                   "venir", "devenir", "revenir", "tenir", "obtenir", "partir", "sortir","dormir", "servir", "mentir", "sentir", "courir", "mourir",
                   "prendre","comprendre", "apprendre", "surprendre", "mettre", "permettre",
                   "promettre", "connaître", "paraître", "disparaître", "croire", "boire","dire", "lire", "écrire", "décrire", "conduire", "produire", "construire",
                   "suivre", "vivre", "ouvrir", "offrir", "souffrir", "couvrir", "découvrir",
                   "faire", "savoir", "pouvoir", "vouloir", "voir", "devoir", "falloir","pleuvoir", "valoir",
                   "se lever", "se laver", "s'habiller", "se coucher", "se réveiller","se souvenir", "se taire", "s'amuser", "se dépêcher", "se promener",
                   "s'ennuyer", "se marier", "se tromper", "s'intéresser", "se passer"
        }
    }
}

# Combine all words to remove into a single set for faster lookup
ALL_STOP_WORDS = set()
for lang in WORDS_TO_REMOVE.values():
    ALL_STOP_WORDS.update(lang['connectives'])
    ALL_STOP_WORDS.update(lang['verbs'])

def clean_and_filter_text(text):
    """
    Clean text and remove connective words and verbs in multiple languages
    """
    # Remove content in brackets and punctuation
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'[^\w\s]', '', text)
    
    # Tokenize and filter
    words = [w.lower() for w in text.split() 
             if len(w) > 2 and w.lower() not in ALL_STOP_WORDS]      # remove the ] for the Filtered version of the Heatmap
    
    return words

def plot_yearly_word_heatmap(csv_files, top_n=30, output_file='yearly_word_heatmap.png'):
    """
    Create a heatmap showing top word frequencies across years.
    
    Parameters:
    - csv_files: Dictionary of {year: csv_file_path}
    - top_n: Number of top words to display
    - output_file: Path to save the output plot
    """
    yearly_counts = {}
    all_words = set()
    
    # Process each year's data
    for year, csv_file in sorted(csv_files.items()):
        try:
            df = pd.read_csv(csv_file, names = ['Song','Artist','Link','Lyrics'])
            all_lyrics = ' '.join(df['Lyrics'].dropna().astype(str))
            words = clean_and_filter_text(all_lyrics)
            yearly_counts[year] = Counter(words)
            all_words.update(words)
        except Exception as e:
            print(f"Error processing {year}: {e}")
    
    # Get top words across all years
    combined_counts = Counter()
    for counter in yearly_counts.values():
        combined_counts.update(counter)
    top_words = [word for word, _ in combined_counts.most_common(top_n)]
    
    # Prepare data for heatmap
    heatmap_data = []
    for word in top_words:
        row = [yearly_counts[year].get(word, 0) for year in sorted(yearly_counts)]
        heatmap_data.append(row)
    
    # Create heatmap
    plt.figure(figsize=(12, 8))
    sns.heatmap(heatmap_data, 
               xticklabels=sorted(yearly_counts.keys()),
               yticklabels=top_words,
               cmap='YlOrRd',
               annot=False,
               fmt='d')
    
    plt.title(f'Top {top_n} Word Frequencies by Year (Filtered)', pad=20)   # Change in Filtered when modifying line 126
    plt.xlabel('Year')
    plt.ylabel('Word')
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    plt.savefig(output_file, dpi=120, bbox_inches='tight')
    plt.show()
    print(f"Saved heatmap to {output_file}")

# Example usage:
csv_files = {year: f'Songs with lyrics/Song_lyrics_{year}.csv' for year in range(2002, 2025)}
plot_yearly_word_heatmap(csv_files, top_n=50)

#print(plot_yearly_word_heatmap('Songs with lyrics/Song_lyrics_2002.csv', top_n=50))