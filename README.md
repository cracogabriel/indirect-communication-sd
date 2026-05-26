# Indirect Communication — Distributed Systems

A distributed tweet pipeline built with Python and Java as part of the Distributed Systems course.  
Tweets are collected, classified by topic, and distributed to subscribers using **RabbitMQ** as the message broker.

## Problem Statement

Proposed by Prof. Rodrigo Campiolo as part of the Distributed Systems course. The goal is to implement an indirect communication system where independent services exchange messages exclusively through a broker, with no direct calls between them. Collectors publish raw tweets to a queue, classifiers consume and route them by topic to an exchange, and subscribers receive only the topics they previously signed up for.

---

## Project Structure

```
.
├── docker-compose.yml
├── README.md
├── datasets/
│   ├── README.md
│   └── Tweets.csv
├── collectors/
│   ├── collector.py
│   ├── config.py
│   ├── loader.py
│   └── rabbitmq.py
├── classifiers/
│   ├── pom.xml
│   └── src/main/java/
│       ├── Main.java
│       ├── config/Config.java
│       ├── classifier/TweetClassifier.java
│       └── rabbitmq/RabbitMQClient.java
└── subscribers/
    ├── subscriber.py
    ├── config.py
    └── rabbitmq.py
```

---

## Architecture

![Architecture](architecture.png)

```
┌─────────────────────┐   queue "tweets"   ┌─────────────────────┐   exchange "tweets"   ┌─────────────────────┐
│   Collectors        │ ──── AMQP ───────► │   Classifiers       │ ──── topic/pub-sub ──► │   Subscribers       │
│   (Python)          │                    │   (Java)            │                        │   (Python)          │
└─────────────────────┘                    └─────────────────────┘                        └─────────────────────┘
```

### Communication Model

| Segment                 | Model                      | Behavior                                          |
| ----------------------- | -------------------------- | ------------------------------------------------- |
| Collector → Classifier  | **Queue (point-to-point)** | Each tweet is processed by exactly one classifier |
| Classifier → Subscriber | **Pub/Sub (exchange)**     | All subscribers on the topic receive the event    |

---

## Supported Topics

| #   | Topic      | Routing Key         | Sample Keywords                               |
| --- | ---------- | ------------------- | --------------------------------------------- |
| 1   | Sports     | `tweets.sports`     | game, team, win, goal, football, basketball   |
| 2   | Technology | `tweets.technology` | iphone, android, google, app, software, tech  |
| 3   | Daily Life | `tweets.dailylife`  | food, sleep, work, coffee, tired _(fallback)_ |

Classification uses **whole-word matching** (regex `\b...\b`) in priority order: Sports → Technology → Daily Life.

---

## Requirements

- Python 3.10+ (collectors and subscribers)
- Java 17+ and Maven 3.6+ (classifiers)
- Docker and Docker Compose (RabbitMQ)

---

## Infrastructure

RabbitMQ is provisioned via Docker Compose.

```bash
docker compose up -d
```

| Port    | Usage                      |
| ------- | -------------------------- |
| `5672`  | AMQP connection (services) |
| `15672` | Web management panel       |

Management panel: `http://localhost:15672` — login: `admin` / `admin`

To shut down:

```bash
docker compose down
```

---

## How to Run

> **Start services in the order below. Subscribers must be running before collectors so no events are missed.**

**1. Start the infrastructure.**

```bash
docker compose up -d
```

**2. Compile and start the classifiers.**

```bash
cd classifiers
mvn package -q
java -jar target/classifier-1.0-SNAPSHOT.jar --invoke-amount 2
```

**3. Start the subscribers.** Topic selection is done interactively on startup.

```bash
python subscribers/subscriber.py
```

**4. Start the collectors.**

```bash
python collectors/collector.py --invoke-amount 3
```

---

## Services

### Collectors

Each collector runs on an independent thread, picks a random tweet from the dataset every 10 seconds, and publishes it to the `tweets` queue.

**Install dependencies:**

```bash
pip install pika
```

**Parameters:**

| Parameter         | Type | Default | Description                          |
| ----------------- | ---- | ------- | ------------------------------------ |
| `--invoke-amount` | int  | `1`     | Number of collector threads to spawn |

**Dataset:** `datasets/Tweets.csv` must be present before running. See [`datasets/README.md`](datasets/README.md) for download instructions.

---

### Classifiers

Each classifier consumes tweets from the `tweets` queue, resolves the target topic via keyword matching, attaches its own `classifier_id` to the payload, and publishes the enriched event to the `tweets` topic exchange.

**Parameters:**

| Parameter         | Type | Default | Description                           |
| ----------------- | ---- | ------- | ------------------------------------- |
| `--invoke-amount` | int  | `1`     | Number of classifier threads to spawn |

---

### Subscribers

On startup, the subscriber prompts the user to select one or more topics. For each chosen topic, an **exclusive temporary queue** is declared and bound to the `tweets` exchange. All active subscribers on the same topic receive every event independently. When a subscriber disconnects, its queue is automatically deleted — no message history is retained.

**Install dependencies:**

```bash
pip install pika
```

**Example prompt:**

```
Choose the topics to subscribe to:
  1 - Sports       (tweets.sports)
  2 - Technology   (tweets.technology)
  3 - Daily Life   (tweets.dailylife)

Enter one or more options separated by commas (e.g. 1,3):
> 1,3
```

Invalid entries are silently skipped. At least one valid option is required to proceed.

---

## Message Payload

Each message flowing through the pipeline is a JSON object. Fields are added progressively as the message moves through the services.

```
After collector publishes:
{
  "collector_id": 2,
  "textID": "cb774db0d1",
  "text": "I love watching football on weekends",
  "sentiment": "positive"
}

After classifier enriches and publishes to exchange:
{
  "collector_id": 2,
  "classifier_id": 1,
  "textID": "cb774db0d1",
  "text": "I love watching football on weekends",
  "sentiment": "positive"
}
```

---

## Authors

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/GabrielCraco">
        <img src="https://github.com/GabrielCraco.png" width="80px" alt="Gabriel Craco Tasarz"/><br/>
        <sub><b>Gabriel Craco Tasarz</b></sub>
      </a>
    </td>
    <td align="center">
      <a href="https://github.com/leonardoozima">
        <img src="https://github.com/leonardoozima.png" width="80px" alt="Leonardo Jun'Ity Ozima"/><br/>
        <sub><b>Leonardo Jun'Ity Ozima</b></sub>
      </a>
    </td>
  </tr>
</table>
