# ========================================================================================================================
# Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
# Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
# Professor: Prof. Rodrigo Campiolo
# Release Date: May 25, 2026
# Last Change At: May 25, 2026
# ========================================================================================================================

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_CSV = os.path.join(BASE_DIR, "datasets", "Tweets.csv")

RABBITMQ_HOST = "localhost"
RABBITMQ_USER = "admin"
RABBITMQ_PASS = "admin"
QUEUE_NAME = "tweets"