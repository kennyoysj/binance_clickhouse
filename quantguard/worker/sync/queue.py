import json
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from confluent_kafka import Producer, Consumer, KafkaError

from quantguard.config import settings


logger = logging.getLogger(__name__)

class QueueSync:
    bootstrap_servers = f"{settings.KAFKA.HOST}:{settings.KAFKA.PORT}"
    _producer_config = {
        'bootstrap.servers': bootstrap_servers,
        'message.send.max.retries': 5,
        'retry.backoff.ms': 1000,
        'queue.buffering.max.messages': 100000,
        'queue.buffering.max.ms': 500,
        'compression.type': 'snappy',
        'default.topic.config': {'acks': 'all'}
    }
    producer = Producer(_producer_config)
    _consumer_config = {
        'bootstrap.servers': bootstrap_servers,
        'group.id': 'default_group',
        'auto.offset.reset': 'earliest',
        'enable.auto.commit': False,
        'max.poll.interval.ms': 300000,
        'session.timeout.ms': 10000,
    }
    thread_pool = ThreadPoolExecutor(max_workers=10)

    _stop_consumers = False

    @classmethod
    def stop_all_consumers(cls):
        cls._stop_consumers = True

    @classmethod
    def produce(cls, msg: Any, topic: str) -> bool:
        message_value = json.dumps(msg).encode('utf-8')
        cls.producer.produce(
            topic=topic,
            value=message_value
        )
        cls.producer.poll(0)
        return True

    # callback 为 callback_example 的方法
    @classmethod
    def consume(cls, callback: Any, topic: str) -> bool:
        group = "default_group"
        cls._consumer_config.update({
            'group.id': group
        })
        consumer = Consumer(cls._consumer_config)
        consumer.subscribe([topic])

        def consume_task():
            logger.info(f"Starting consumer for {topic}")
            while not cls._stop_consumers:
                try:
                    msg = consumer.poll(1.0)
                    if msg is None:
                        continue
                    if msg.error():
                        if msg.error().code() == KafkaError._PARTITION_EOF:
                            continue
                        logger.error(f"Consumer error: {msg.error()}")
                        continue
                    msg = json.loads(msg.value().decode('utf-8'))
                    ack = callback(msg)
                    if ack:
                        consumer.commit()
                except Exception as e:
                    logger.error(f"消费处理失败: {str(e)}", exc_info=True)
                    consumer.commit()

        thread = threading.Thread(
            target=consume_task,
            name=f"ConfluentConsumer-{topic}",
            daemon=True
        )
        thread.start()
        return True
