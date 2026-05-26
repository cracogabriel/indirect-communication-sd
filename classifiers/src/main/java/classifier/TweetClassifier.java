// ========================================================================================================================
// Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
// Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
// Professor: Prof. Rodrigo Campiolo
// Release Date: May 25, 2026
// Last Change At: May 25, 2026
// ========================================================================================================================

package classifier;

import com.rabbitmq.client.DeliverCallback;

import config.Config;
import rabbitmq.RabbitMQClient;

import org.json.JSONObject;

import java.io.IOException;
import java.util.List;

public class TweetClassifier {

    private final RabbitMQClient client;
    private final int classifierId;

    private static final List<String> KEYWORDS_SPORTS = List.of(
        "game", "team", "win", "play", "score", "match", "player",
        "goal", "football", "basketball", "soccer", "league", "sport"
    );

    private static final List<String> KEYWORDS_TECHNOLOGY = List.of(
        "iphone", "android", "google", "apple", "phone", "app",
        "twitter", "internet", "computer", "laptop", "software", "tech"
    );

    public TweetClassifier(RabbitMQClient client, int classifierId) {
        this.client = client;
        this.classifierId = classifierId;
    }

    /*
     * Checks whether the given tweet text contains at least one keyword
     * from the provided list. The comparison is case-insensitive and uses
     * whole-word matching to avoid false positives (e.g. "app" inside "appy").
     * Args:
     *     text     (String):       The raw tweet text to inspect.
     *     keywords (List<String>): The list of keywords to match against.
     * Returns:
     *     boolean: true if any keyword is found as a whole word in the text.
     */
    private boolean containsKeyword(String text, List<String> keywords) {
        String lower = text.toLowerCase();
        for (String keyword : keywords) {
            if (lower.matches(".*\\b" + keyword + "\\b.*")) {
                return true;
            }
        }
        return false;
    }

    /*
     * Resolves the target output queue by matching the tweet text against
     * keyword lists in priority order: Sports -> Technology -> Daily Life.
     * Daily Life is the fallback queue for tweets that match no other theme.
     * Args:
     *     text (String): The raw tweet text to classify.
     * Returns:
     *     String: The name of the destination queue.
     */
    private String resolveQueue(String text) {
        if (containsKeyword(text, KEYWORDS_SPORTS))     return Config.QUEUE_SPORTS;
        if (containsKeyword(text, KEYWORDS_TECHNOLOGY)) return Config.QUEUE_TECHNOLOGY;
        return Config.QUEUE_DAILY_LIFE;
    }

    /*
     * Registers a consumer on the inbound 'tweets' queue. For each received message,
     * deserializes the JSON payload, extracts the text field, resolves the target
     * queue via keyword matching, republishes the original payload there, and
     * acknowledges the message. Logs each classification to stdout with the
     * classifier ID, collector ID, target queue and truncated tweet text.
     * Args:
     *     None
     * Throws:
     *     IOException if consumer registration or message ack fails.
     */
    public void start() throws IOException {
        System.out.println("[Classifier " + classifierId + "] Conectado ao RabbitMQ. Aguardando tweets...");

        DeliverCallback callback = (consumerTag, delivery) -> {
            JSONObject tweet = new JSONObject(new String(delivery.getBody()));
            tweet.put("classifier_id", classifierId);

            String payload     = tweet.toString();
            String text        = tweet.getString("text");
            String targetQueue = resolveQueue(text);
            int    collectorId = tweet.getInt("collector_id");


            try {
                client.publish(targetQueue, payload);
                client.getChannel().basicAck(delivery.getEnvelope().getDeliveryTag(), false);
                System.out.printf("[Classifier %d] collector_id=%d | fila=%-20s | texto=%s%n",
                    classifierId, collectorId, targetQueue,
                    text.length() > 60 ? text.substring(0, 60) + "..." : text);
            } catch (IOException e) {
                System.err.println("[Classifier " + classifierId + "] Erro ao publicar: " + e.getMessage());
            }
        };

        client.getChannel().basicConsume(Config.QUEUE_INBOUND, false, callback, tag -> {});
    }
}