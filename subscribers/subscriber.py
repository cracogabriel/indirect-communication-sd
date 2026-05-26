# ========================================================================================================================
# Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
# Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
# Professor: Prof. Rodrigo Campiolo
# Release Date: May 25, 2026
# Last Change At: May 25, 2026
# ========================================================================================================================

import json
import threading

from config import QUEUE_SPORTS, QUEUE_TECHNOLOGY, QUEUE_DAILY_LIFE
from rabbitmq import connect_rabbitmq

QUEUE_MAP = {
    1: QUEUE_SPORTS,
    2: QUEUE_TECHNOLOGY,
    3: QUEUE_DAILY_LIFE,
}

QUEUE_LABELS = {
    1: "Sports",
    2: "Technology",
    3: "Daily Life",
}


"""
Prompts the user to select one or more topics to subscribe to.
Accepts a comma-separated input of numbers between 1 and 3 and
returns only the valid, deduplicated choices. Keeps prompting
until at least one valid option is provided.
Args:
    None
Returns:
    list[int]: A sorted list of valid topic numbers chosen by the user.
"""
def prompt_queues():
    print("\nEscolha os tópicos para assinar:")
    print("  1 - Sports       (tweets.sports)")
    print("  2 - Technology   (tweets.technology)")
    print("  3 - Daily Life   (tweets.dailylife)")
    print("\nDigite uma ou mais opções separadas por vírgula (ex: 1,3):")

    while True:
        raw = input("> ").strip()
        choices = []

        for part in raw.split(","):
            part = part.strip()
            if part.isdigit() and int(part) in QUEUE_MAP:
                choices.append(int(part))
            elif part:
                print(f"  Opção inválida ignorada: '{part}'")

        choices = sorted(set(choices))

        if choices:
            return choices

        print("Nenhuma opção válida informada. Tente novamente.")


"""
Subscribes to the given routing key by binding a temporary exclusive queue
to the topic exchange. For each received event, deserializes the JSON payload
and prints the collector ID, classifier ID, and tweet text to stdout.
The temporary queue is destroyed when this subscriber disconnects,
leaving no message history.
Args:
    routing_key (str): The topic routing key to subscribe to.
Returns:
    None
"""
def listen(routing_key):
    connection, channel, temp_queue = connect_rabbitmq(routing_key)
    print(f"[Subscriber] Assinando tópico: {routing_key} (fila temporária: {temp_queue})")

    def callback(ch, method, properties, body):
        tweet = json.loads(body)
        print('')
        print(tweet)
        print('')
        
        print(
            f"[{routing_key}] "
            f"collector_id={tweet.get('collector_id')} | "
            f"classifier_id={tweet.get('classifier_id')} | "
            f"{tweet.get('text', '')}"
        )

    channel.basic_consume(queue=temp_queue, on_message_callback=callback, auto_ack=True)
    channel.start_consuming()


"""
Entry point of the subscriber. Prompts the user to select one or more
topics, then spawns one daemon thread per chosen topic. Each thread runs
an independent blocking consumer on a temporary exclusive queue bound to
the topic exchange. Keeps the process alive until a KeyboardInterrupt.
Args:
    None
Returns:
    None
"""
def main():
    choices = prompt_queues()

    print(f"\nAssinando: {', '.join(QUEUE_LABELS[c] for c in choices)}\n")

    threads = []
    for choice in choices:
        routing_key = QUEUE_MAP[choice]
        t = threading.Thread(target=listen, args=(routing_key,), daemon=True)
        threads.append(t)
        t.start()

    try:
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        print("\n[Subscriber] Assinatura encerrada.")


if __name__ == "__main__":
    main()