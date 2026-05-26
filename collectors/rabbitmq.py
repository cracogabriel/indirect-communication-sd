# ========================================================================================================================
# Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
# Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
# Professor: Prof. Rodrigo Campiolo
# Release Date: May 25, 2026
# Last Change At: May 25, 2026
# ========================================================================================================================

import json

import pika

from config import RABBITMQ_HOST, QUEUE_NAME, RABBITMQ_USER, RABBITMQ_PASS


"""
Establishes a connection to the RabbitMQ broker and declares the
'tweets' queue as durable, ensuring it survives broker restarts.
Args:
    None
Returns:
    tuple[pika.BlockingConnection, pika.channel.Channel]: A tuple containing
        the active connection and the channel bound to the 'tweets' queue.
"""
def connect_rabbitmq():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    connection = pika.BlockingConnection( # Sincrono e bloqueante
        pika.ConnectionParameters(host=RABBITMQ_HOST, credentials=credentials)
    )
    channel = connection.channel()
    channel.queue_declare(queue=QUEUE_NAME, durable=True)
    return connection, channel


"""
Serializes a tweet as JSON and publishes it to the 'tweets' queue
with persistent delivery so messages are not lost on broker restart.
Args:
    channel (pika.channel.Channel): The RabbitMQ channel to publish on.
    tweet (dict): A tweet dictionary with 'textID', 'text', and 'sentiment'.
    collector_id (int): The ID of the collector publishing the message,
                        added to the payload for traceability.
Returns:
    None
"""
def publish_tweet(channel, tweet, collector_id):
    payload = json.dumps({
        "collector_id": collector_id,
        "textID": tweet["textID"],
        "text": tweet["text"],
        "sentiment": tweet["sentiment"],
    })
    channel.basic_publish(
        exchange="",
        routing_key=QUEUE_NAME,
        body=payload,
        properties=pika.BasicProperties(
            # 1- Non-persistent:  Mensagem fica só na memória 
            # 2- Persistent:      Mensagem é gravada em disco pelo broker
            delivery_mode=2
            ),
    )