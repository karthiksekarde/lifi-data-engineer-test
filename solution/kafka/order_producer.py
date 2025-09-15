

from datetime import datetime
import json
import logging
import time
from typing import Any, Dict
from confluent_kafka import Producer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer
from confluent_kafka.serialization import SerializationContext, MessageField, StringSerializer
from uuid import uuid4

class OrderProducer:
    def __init__(self, kafka_bootstrap_servers, schema_registry_url):
        # setup logger
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

        # setup kafka producer
        config = {
            "bootstrap.servers": kafka_bootstrap_servers,
            "acks": "all",
            "security.protocol": "PLAINTEXT",
            "retries": 5,
            "batch.size": 16384,
            "compression.type": "snappy"
        }

        self.producer = Producer(config)

        # Schema Registry Client
        self.schema_registry_url = schema_registry_url
        self.schema_registry_client = SchemaRegistryClient({"url": self.schema_registry_url})

        # setup avro serializer
        self.avro_serializer = self._setup_avro_serializer()
    
    def _setup_avro_serializer(self):

        with open("schemas/order.avsc", "r") as f:
            order_schema = f.read()
        
        avro_serializer = AvroSerializer(
            schema_registry_client=self.schema_registry_client,
            schema_str=order_schema
        )
        return avro_serializer
    

    def _delivery_report(self, err, msg):
        """Callback for delivery reports"""
        if err is not None:
            self.logger.error(f"Delivery failed for order {msg.key()}: {err}")
        else:
            self.logger.info(f"Order {msg.key()} delivered to topic {msg.topic()}")

    def send_order(self, order:Dict[str, Any], topic:str = 'orders') -> bool:

        converted_order = order.copy()
        # Convert timestamp to milliseconds if it's a string
        if isinstance(converted_order.get('timestamp'), str):
            dt = datetime.fromisoformat(converted_order['timestamp'].replace('Z', '+00:00'))
            timestamp_ms = int(dt.timestamp() * 1000)
        else:
            timestamp_ms = converted_order['timestamp']

        converted_order['timestamp'] = timestamp_ms

        """Send an order to the Kafka topic"""
        try:
            serialization_context = SerializationContext(topic, MessageField.VALUE)
            serialized_order = self.avro_serializer(converted_order, serialization_context)
            key_serializer = StringSerializer('utf-8')

            self.producer.produce(
                topic=topic,
                key=key_serializer(order['order_id']),
                value=serialized_order,
                callback=self._delivery_report
            )

            self.logger.info(f"Sent order {order['order_id']} to topic {topic}")

            self.producer.poll(0)

            return True
        except ValueError as e:
            self.logger.error(f"Invalid order data: {e}")
        except Exception as e:
            self.logger.error(f"Error sending order {order['order_id']}: {e}")
    
    def stream_orders_from_jsonl(self, file_path:str, topic:str = 'orders', delay_ms:int = 1000):

        success_count = 0
        failed_count = 0

        self.logger.info(f"Streaming orders from {file_path} to {topic}")

        try:
            with open(file_path, 'r') as f:
                for line_num, line in enumerate(f, start=1):
                    try:
                        order_data = json.loads(line)

                        if self.send_order(order_data, topic):
                            success_count += 1
                        else:
                            failed_count += 1
                        
                        if delay_ms > 0:
                            time.sleep(delay_ms / 1000)
                        
                    except json.JSONDecodeError as e:
                        self.logger.error(f"Invalid JSON on line {line_num}: {e}")
                        failed_count += 1
                    except Exception as e:
                        self.logger.error(f"Error processing order on line {line_num}: {e}")
                        failed_count += 1
        
        except FileNotFoundError:
            self.logger.error(f"File {file_path} not found")
            return 0, 0
        except Exception as e:
            self.logger.error(f"Error streaming orders: {e}")
            return 0, 0
        
        finally:
            self.producer.flush()

        self.logger.info(f"Streaming completed. Success: {success_count}, Failed: {failed_count}")
        return success_count, failed_count
    
    def close(self):
        self.producer.flush()
        self.producer = None
        self.logger.info("Producer closed")

if __name__ == "__main__":
    producer = OrderProducer(kafka_bootstrap_servers="localhost:9092", schema_registry_url="http://localhost:8081")

    try:
        success, errors = producer.stream_orders_from_jsonl("../../Evaluation-Files/orders_stream.jsonl", delay_ms=50)

        print(f"Streaming completed. Success: {success}, Errors: {errors}")

    except KeyboardInterrupt:
        producer.logger.info("Keyboard interrupt received. Closing producer...")
        producer.close()
    except Exception as e:
        producer.logger.error(f"Error streaming orders: {e}")
        producer.close()
    finally:
        producer.close()
