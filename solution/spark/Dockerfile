FROM docker.io/bitnami/spark:3.5.6

# Install confluent-kafka with Avro and Schema Registry support
USER root
RUN pip install confluent-kafka[avro,schemaregistry]==2.11.1
