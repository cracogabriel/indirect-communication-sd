// ========================================================================================================================
// Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
// Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
// Professor: Prof. Rodrigo Campiolo
// Release Date: May 25, 2026
// Last Change At: May 25, 2026
// ========================================================================================================================

package config;

public class Config {

    public static final String RABBITMQ_HOST    = "localhost";
    public static final String RABBITMQ_USER    = "admin";
    public static final String RABBITMQ_PASS    = "admin";

    public static final String EXCHANGE_NAME    = "tweets";
    public static final String EXCHANGE_TYPE    = "topic";

    public static final String QUEUE_INBOUND    = "tweets";
    public static final String QUEUE_SPORTS     = "tweets.sports";
    public static final String QUEUE_TECHNOLOGY = "tweets.technology";
    public static final String QUEUE_DAILY_LIFE = "tweets.dailylife";
}