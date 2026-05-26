# ========================================================================================================================
# Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
# Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
# Professor: Prof. Rodrigo Campiolo
# Release Date: May 25, 2026
# Last Change At: May 25, 2026
# ========================================================================================================================

import csv

from config import DEFAULT_CSV


"""
Reads the CSV file and loads all tweets into a list of dictionaries.
Each dictionary represents a row from the dataset, containing the
fields 'textID', 'text', and 'sentiment'.
Args:
    filepath (str): Path to the CSV file. Defaults to '../datasets/Tweets.csv'
                    relative to the script's own location.
Returns:
    list[dict]: A list of tweets loaded from the dataset.
"""
def load_tweets(filepath=None):
    if filepath is None:
        filepath = DEFAULT_CSV
    tweets = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            tweets.append(row)
    return tweets