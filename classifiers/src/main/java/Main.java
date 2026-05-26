// ========================================================================================================================
// Activity: Indirect Communication | Distributed Systems | Universidade Tecnológica Federal do Paraná
// Authors: Gabriel Craco Tasarz, Leonardo Jun'Ity Ozima
// Professor: Prof. Rodrigo Campiolo
// Release Date: May 25, 2026
// Last Change At: May 25, 2026
// ========================================================================================================================

import classifier.TweetClassifier;
import rabbitmq.RabbitMQClient;

import java.util.ArrayList;
import java.util.List;

/*
 * Entry point of the classifier service. Parses the --invoke-amount argument
 * to determine how many classifier threads to start. Each thread holds its own
 * RabbitMQ connection to avoid shared channel conflicts. Keeps the process alive
 * until interrupted, then closes all connections gracefully via shutdown hook.
 * Args:
 *     --invoke-amount (int): Number of classifier threads to spawn. Defaults to 1.
 * Returns:
 *     None
 */
public class Main {

    public static void main(String[] args) {
        int invokeAmount = 1;

        for (int i = 0; i < args.length - 1; i++) {
            if (args[i].equals("--invoke-amount")) {
                invokeAmount = Integer.parseInt(args[i + 1]);
            }
        }

        System.out.println("Iniciando " + invokeAmount + " classifier(s)...\n");

        List<RabbitMQClient> clients = new ArrayList<>();

        for (int i = 1; i <= invokeAmount; i++) {
            final int classifierId = i;
            try {
                RabbitMQClient client = new RabbitMQClient();
                clients.add(client);

                Thread thread = new Thread(() -> {
                    try {
                        TweetClassifier classifier = new TweetClassifier(client, classifierId);
                        classifier.start();
                    } catch (Exception e) {
                        System.err.println("[Classifier " + classifierId + "] Falha: " + e.getMessage());
                    }
                });

                thread.setDaemon(true);
                thread.start();

            } catch (Exception e) {
                System.err.println("[Classifier " + classifierId + "] Erro ao conectar: " + e.getMessage());
            }
        }

        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            for (RabbitMQClient client : clients) {
                try {
                    client.close();
                } catch (Exception e) {
                    System.err.println("[Classifier] Erro ao encerrar conexão: " + e.getMessage());
                }
            }
            System.out.println("[Classifier] Todas as conexões encerradas.");
        }));

        try {
            Thread.currentThread().join();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}