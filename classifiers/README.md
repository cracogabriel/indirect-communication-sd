mvn package -q

# 1 classifier (default)

java -jar target/classifier-1.0-SNAPSHOT.jar

# 3 simultaneous classifiers

java -jar target/classifier-1.0-SNAPSHOT.jar --invoke-amount 3
