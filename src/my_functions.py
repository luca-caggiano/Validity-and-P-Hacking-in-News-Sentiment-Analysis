import string

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
# locate the lexica on your computer

DATA = '../data/downloaded_lexica/'
AFINN = 'AFINN-111.txt'

NRC = 'NRC-Emotion-Lexicon-Wordlevel-v0.92.txt'

BING_POS = 'bing-positive-words.txt'

BING_NEG = 'bing-negative-words.txt'

import pandas as pd
import os
from collections import Counter


def load_afinn_lexicon(filepath=DATA + AFINN):
    '''
    Load AFINN lexicon from text file
    Expected format: word\tscore (tab-separated)

    Example:
        abandon	-2
        abandoned	-2
    '''

    mydata = {'word': [], 'score': []}

    with open(filepath, 'r', encoding='utf-8') as f:

        for line in f:
            # assume lines are 'well behaved'
            line = line.strip()

            if line:
                parts = line.split('\t')

                if len(parts) == 2:
                    mydata['word'].append(parts[0])
                    mydata['score'].append(int(parts[1]))
                else:
                    print(f'Possible lexicon corruption: {line}')

    return pd.DataFrame(mydata)


def load_bing_lexicon(filepath=DATA):
    '''
    Load the Bing lexica from text files (tsv format)
    This assumes that BING_NEG also exists

    Example positive:
        a+
        abound
        abounds
    Example negative:
        2-faced
        2-faces
        abnormal
    '''

    mydata = {'word': [], 'sentiment': []}

    with open(filepath + BING_POS, 'r', encoding='utf-8') as f:
        f.seek(1537)
        for line in f:
            line = line.strip()

            if line:
                parts = line.split('\t')

                # unlikely
                if len(parts) == 2:
                    mydata['word'].append(parts[0])
                    mydata['sentiment'].append(parts[1])

                else:
                    # lukely, this is the 'positive' case
                    mydata['word'].append(parts[0])
                    mydata['sentiment'].append('positive')

    with open(filepath + BING_NEG, 'r', encoding='latin-1') as f:
        f.seek(1537)
        for line in f:
            line = line.strip()

            if line:
                parts = line.split('\t')

                # unlikely
                if len(parts) == 2:
                    mydata['word'].append(parts[0])
                    mydata['sentiment'].append(parts[1])

                else:
                    # lukely, this is the 'negative' case
                    mydata['word'].append(parts[0])
                    mydata['sentiment'].append('negative')

    return pd.DataFrame(mydata)


def load_nrc_lexicon(filepath=DATA + NRC):

    '''Load the NRC lexicon from TSV text file
    Expected format: word\tsentiment (tab-separated)
    Note: Words can appear multiple times with different emotions

    Example:
        love	anger	0
        love	anticipation	0
        love	disgust	0
        love	fear	0
        love	joy	1
        love	negative	0
        love	positive	1
        love	sadness	0
        love	surprise	0
        love	trust	0
'''
    data = {'word': [], 'sentiment': [], 'score': []}

    with open(filepath, 'r', encoding='utf-8') as f:

        for line in f:
            line = line.strip()

            if line:
                parts = line.split('\t')

                if len(parts) == 3:
                    if int(parts[
                               2]) == 1:  # I had to add this line as otherwise positive and negative counts were always equal, making it impossible to compute a net score in the single score function
                        data['word'].append(parts[0])
                        data['sentiment'].append(parts[1])
                        data['score'].append(int(parts[2]))

    return pd.DataFrame(data)



def load_lexicon(lexicon_name=AFINN):
    '''
    Load 'afinn', 'bing', or 'nrc' and return a dataframe with word: value pairs

    Returns:
        pd.DataFrame: The loaded lexicon
    '''

    # I define a dictionary of loaders
    lexicon_loaders = {
        'afinn': load_afinn_lexicon,
        'bing': load_bing_lexicon,
        'nrc': load_nrc_lexicon
    }

    if lexicon_name.lower() not in lexicon_loaders:
        raise ValueError(f"Unknown lexicon: {lexicon_name}. Choose from: {list(lexicon_loaders.keys())}")

    return lexicon_loaders[lexicon_name.lower()]()


def analyse_afinn(phrase, lexicon):
    '''
    Analyze sentiment using AFINN lexicon
    Returns total score and matched words
    '''

    # from phrase to a bag of words, all-lowercase and split at spaces ' '
    translator = str.maketrans('','',string.punctuation)
    clean_phrase = phrase.translate(translator)
    words = clean_phrase.lower().split()

    afinn_dict = dict(zip(lexicon['word'], lexicon['score']))

    # for each word in the phrase, I seek it in the lexicon and, if it exists, add a pair to word_scores
    # TODO: unroll it for educational purposes
    word_scores = [(word, afinn_dict[word]) for word in words if word in afinn_dict]
    '''
    word_scores = []
    for word in words:
        if word in afinn_dict:
            word_scores.append((word, afinn_dict[word]))
    '''

    total_score = sum(score for _, score in word_scores)

    return {
        'lexicon': 'AFINN',
        'total_score': total_score,
        'matched_words': len(word_scores),
        'word_scores': word_scores,
        'average_score': total_score / len(word_scores) if word_scores else 0
    }


def analyse_bing(phrase, lexicon):
    '''
    Analyze sentiment using Bing lexicon
    Returns positive/negative word counts
    '''

    # from phrase to a bag of words, all-lowercase and split at spaces ' '
    translator = str.maketrans('','',string.punctuation)
    clean_phrase = phrase.translate(translator)
    words = clean_phrase.lower().split()

    positive_words = set(lexicon[lexicon['sentiment'] == 'positive']['word'])

    negative_words = set(lexicon[lexicon['sentiment'] == 'negative']['word'])

    pos_matches = [w for w in words if w in positive_words]

    neg_matches = [w for w in words if w in negative_words]

    return {
        'lexicon': 'Bing (pos and neg)',
        'positive_count': len(pos_matches),
        'negative_count': len(neg_matches),
        'net_sentiment': len(pos_matches) - len(neg_matches),
        'positive_words': pos_matches,
        'negative_words': neg_matches
    }


def analyse_nrc(phrase, lexicon):
    
    '''Analyze emotions using NRC lexicon

    NB this is the hardest has it has to collect emotional dimensions

    Returns emotion counts and matched words
    '''

    # from phrase to a bag of words, all-lowercase and split at spaces ' '
    translator = str.maketrans('', '', string.punctuation)
    clean_phrase = phrase.translate(translator)
    words = clean_phrase.lower().split()

    # slightly involved implementation of counting how many emotions each word raises
    emotion_counts = Counter()

    matched_words = {}

    for word in words:

        word_emotions = lexicon[lexicon['word'] == word]['sentiment'].values

        for emotion in word_emotions:

            emotion_counts[emotion] += 1

            if emotion not in matched_words:
                matched_words[emotion] = []

            matched_words[emotion].append(word)

    return {
        'lexicon': 'NRC',
        'emotion_counts': dict(emotion_counts),
        'matched_words': matched_words,
        'total_matches': sum(emotion_counts.values())
    }




def score_phrase(phrase, selector):
    '''
    score the sentiment in phrase using one lexicon (default AFINN)

    it returns the score as a dictionary
    '''

    mydf = load_lexicon(selector)

    if selector == 'afinn':
        return analyse_afinn(phrase, mydf)

    elif selector == 'bing':
        return analyse_bing(phrase, mydf)

    elif selector == 'nrc':
        return analyse_nrc(phrase, mydf)

    else:
        print('unknown lexicon!')
        return None



def single_score(phrase, selector):
    '''
    select only the net score from tha above functions. I create this function in order to apply it on a Pandas column. I do not include an else with a return none statement as it is already handled in the load_lexicon function.
    '''
    result = score_phrase(phrase, selector)
    if selector == 'afinn':
        score = result['total_score']
    elif selector == 'bing':
        score = result['net_sentiment']
    elif selector == 'nrc':
        positive = result['emotion_counts'].get('positive',0) # First I tried with score = result['emotion_counts']['positive'] - result['emotion_counts']['negative'], but it raised a keyerror, so I use get
        negative = result['emotion_counts'].get('negative',0)
        score = positive - negative

    return score


def length_score_scatter(df, lexicons, length_col, colors = None, figsize=(15,5)):
    '''
    Takes a DataFrame with lexicon scores and corresponding articles length and plot a scatterplot to show the correlation between the two.

    :param
    df: DataFrame
    lexicons: list of strings with columns name with lexicon scores, e.g. ['afinn', 'bing', 'nrc']
    length_col: string representing the column name with article lengths
    colors: list of strings representing the colors for each scatterplot. If None, ['coral', 'lightskyblue', 'tan'] are chosen
    figsize: tuple with x width and y length of the figure. By default it's set to (15,5)
    '''

    nplots = len(lexicons)
    fig, axes = plt.subplots(1, nplots, sharey=True,
                             figsize=figsize)  # 3 charts next to each other with a common y axis.
    if nplots == 1:
        axes = [axes] # treats axes as list even if only 1 plot is produced, in order to avoid errors.

    fig.suptitle('Correlation between scores and length of the articles', fontsize=15, weight='bold', y=1.05)

    if colors == None:
        colors = ['coral', 'lightskyblue', 'tan']

    for i, lexicon in enumerate(lexicons):  # this extract only the lexicons, excluding the length column from the loop-
        x = df[lexicon]  # extract score column
        y = df[length_col]
        color = colors[i%len(colors)]
        corr = df[[length_col, lexicon]].corr()
        r = np.round(corr.iloc[1, 0], 2)
        axes[i].scatter(x, y, alpha=0.5, color=color)  # axis 0 at the first iteration, i.e. first scatter from the left, and coral as color.
        axes[i].set_xlabel('Sentiment score')
        axes[i].set_title(f"{lexicon.capitalize()} | r= {r}", weight='semibold')
        if i == 0:
            axes[i].set_ylabel(
                'Length')  # set label only in the first iteration (axis[0]), so we have the ylabel only on the left of the first scatter.


