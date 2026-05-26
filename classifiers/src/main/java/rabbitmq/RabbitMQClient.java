// ========================================================================================================================
// Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
// Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
// Professor: Prof. Rodrigo Campiolo
// Release Date: May 25, 2026
// Last Change At: May 25, 2026
// ========================================================================================================================

package rabbitmq;

import com.rabbitmq.client.Channel;
import com.rabbitmq.client.Connection;
import com.rabbitmq.client.ConnectionFactory;

import config.Config;

import java.io.IOException;
import java.util.concurrent.TimeoutException;

public class RabbitMQClient {

    private final Connection connection;
    private final Channel channel;

    /*
     * Establishes a connection to the RabbitMQ broker using credentials from Config.
     * Declares the inbound queue (durable, for collector → classifier flow) and a
     * topic exchange (durable) that the classifier publishes classified tweets to.
     * Subscribers bind their own temporary queues to this exchange at runtime.
     * Args:
     *     None
     * Throws:
     *     IOException, TimeoutException if the broker is unreachable or auth fails.
     */
    public RabbitMQClient() throws IOException, TimeoutException {
        ConnectionFactory factory = new ConnectionFactory();
        factory.setHost(Config.RABBITMQ_HOST);
        factory.setUsername(Config.RABBITMQ_USER);
        factory.setPassword(Config.RABBITMQ_PASS);

        connection = factory.newConnection();
        channel = connection.createChannel();

        channel.queueDeclare(Config.QUEUE_INBOUND, true, false, false, null);
        channel.exchangeDeclare(Config.EXCHANGE_NAME, Config.EXCHANGE_TYPE, true);
    }

    /*
     * Publishes a JSON payload to the topic exchange using the resolved topic
     * as the routing key (e.g. "tweets.sports"). The exchange fans the message
     * out to every subscriber queue currently bound to that routing key.
     * Delivery mode 2 ensures persistence in transit.
     * Args:
     *     routingKey (String): The topic routing key (e.g. "tweets.sports").
     *     payload    (String): The JSON string to publish.
     * Throws:
     *     IOException if the publish operation fails.
     */
    public void publish(String routingKey, String payload) throws IOException {
        channel.basicPublish(
            Config.EXCHANGE_NAME,
            routingKey,
            new com.rabbitmq.client.AMQP.BasicProperties.Builder()
                .deliveryMode(2)
                .build(),
            payload.getBytes()
        );
    }

    /*
     * Returns the active channel, used by the classifier to register
     * the consumer callback via basicConsume.
     * Args:
     *     None
     * Returns:
     *     Channel: the open AMQP channel.
     */
    public Channel getChannel() {
        return channel;
    }

    /*
     * Closes the AMQP channel and connection, releasing broker resources.
     * Should be called on application shutdown.
     * Args:
     *     None
     * Throws:
     *     IOException, TimeoutException if closing fails.
     */
    public void close() throws IOException, TimeoutException {
        channel.close();
        connection.close();
    }
}