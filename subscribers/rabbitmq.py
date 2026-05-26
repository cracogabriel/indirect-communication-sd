# ========================================================================================================================
# Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
# Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
# Professor: Prof. Rodrigo Campiolo
# Release Date: May 25, 2026
# Last Change At: May 25, 2026
# ========================================================================================================================

import pika

from config import RABBITMQ_HOST, RABBITMQ_USER, RABBITMQ_PASS, EXCHANGE_NAME


"""
Establishes a connection to the RabbitMQ broker and binds an exclusive
temporary queue to the topic exchange for the given routing key.
The queue is non-durable, exclusive, and auto-deleted when the subscriber
disconnects — guaranteeing no message history is retained between sessions.
Args:
    routing_key (str): The topic to subscribe to (e.g. "tweets.sports").
Returns:
    tuple[pika.BlockingConnection, pika.channel.Channel, str]: The connection,
        channel, and the broker-generated temporary queue name.
"""
def connect_rabbitmq(routing_key):
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(host=RABBITMQ_HOST, credentials=credentials)
    )
    channel = connection.channel()

    channel.exchange_declare(exchange=EXCHANGE_NAME, exchange_type="topic", durable=True)

    result = channel.queue_declare(queue="", exclusive=True, durable=False, auto_delete=True)
    temp_queue = result.method.queue

    channel.queue_bind(exchange=EXCHANGE_NAME, queue=temp_queue, routing_key=routing_key)

    return connection, channel, temp_queue