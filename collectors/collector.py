# ========================================================================================================================
# Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
# Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
# Professor: Prof. Rodrigo Campiolo
# Release Date: May 25, 2026
# Last Change At: May 25, 2026
# ========================================================================================================================

import argparse
import random
import time
import threading

from loader import load_tweets
from rabbitmq import connect_rabbitmq, publish_tweet


"""
Simulates a single tweet collector. Connects to RabbitMQ, then in an
infinite loop picks a random tweet from the loaded dataset, prints it
with the collector's ID as a prefix, publishes it to the 'tweets' queue,
and sleeps for 10 seconds before repeating. Each collector opens its own
connection to avoid shared channel conflicts between threads.
Args:
    collector_id (int): The unique incremental identifier of this collector.
    tweets (list[dict]): The full list of tweets loaded from the dataset.
Returns:
    None
"""
def collector(collector_id, tweets):
    connection, channel = connect_rabbitmq()
    print(f"[Collector {collector_id}] Conectado ao RabbitMQ.")

    try:
        while True:
            tweet = random.choice(tweets)
            print(f"[Collector {collector_id}] Publicando: {tweet['text']}")
            publish_tweet(channel, tweet, collector_id)
            time.sleep(10)
    finally:
        connection.close()


"""
Entry point of the collector simulator. Parses the --invoke-amount
argument to determine how many collectors to start, loads the tweet
dataset, and spawns one daemon thread per collector running in parallel.
Keeps the process alive until a KeyboardInterrupt (Ctrl+C) is received.
Args:
    None
Returns:
    None
"""
def main():
    parser = argparse.ArgumentParser(description="Tweet Collector Simulator")
    parser.add_argument(
        "--invoke-amount",
        type=int,
        default=1,
        help="Quantidade de collectors a serem iniciados (default: 1)",
    )
    args = parser.parse_args()

    tweets = load_tweets()
    print(f"Dataset carregado: {len(tweets)} tweets encontrados.")
    print(f"Iniciando {args.invoke_amount} collector(s)...\n")

    threads = []
    for i in range(1, args.invoke_amount + 1):
        t = threading.Thread(target=collector, args=(i, tweets), daemon=True)
        threads.append(t)
        t.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nColetores encerrados.")


if __name__ == "__main__":
    main()