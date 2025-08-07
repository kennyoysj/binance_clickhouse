import json
import os
import threading
import time
import unittest
from unittest.mock import patch, MagicMock
from confluent_kafka import KafkaError
from quantguard.worker.sync.queue import QueueSync
import logging


class TestQueueSync(unittest.TestCase):

    def setUp(self):
        # 在每个测试前重置mock
        self.producer_patcher = patch('confluent_kafka.Producer')
        self.consumer_patcher = patch('confluent_kafka.Consumer')

        self.MockProducer = self.producer_patcher.start()
        self.MockConsumer = self.consumer_patcher.start()

        self.mock_producer = MagicMock()
        self.mock_consumer = MagicMock()

        self.MockProducer.return_value = self.mock_producer
        self.MockConsumer.return_value = self.mock_consumer

    def tearDown(self):
        # 停止所有patcher
        self.producer_patcher.stop()
        self.consumer_patcher.stop()
        # 确保所有消费者停止
        QueueSync.stop_all_consumers()

    @patch('quantguard.worker.sync.queue.QueueSync.producer', new_callable=MagicMock)
    def test_produce_success(self, mock_producer):
        """测试消息生产成功"""
        test_msg = {"key": "value"}
        test_topic = "test_topic"

        # 配置mock行为
        mock_producer.produce.return_value = None
        mock_producer.poll.return_value = None

        result = QueueSync.produce(test_msg, test_topic)

        self.assertTrue(result)
        mock_producer.produce.assert_called_once_with(
            topic=test_topic,
            value=json.dumps(test_msg).encode('utf-8'))
        mock_producer.poll.assert_called_once_with(0)

    def test_produce_serialization_error(self):
        """测试消息序列化失败"""

        class Unserializable:
            pass

        test_msg = Unserializable()
        test_topic = "test_topic"

        with self.assertRaises(TypeError):
            QueueSync.produce(test_msg, test_topic)

    @patch('quantguard.worker.sync.queue.Consumer')
    def test_consume_success(self, mock_consumer_class):
        QueueSync._stop_consumers = False
        """测试消息消费成功"""
        # 配置mock
        mock_consumer_instance = MagicMock()
        mock_consumer_class.return_value = mock_consumer_instance

        # 模拟消息和poll行为
        mock_msg = MagicMock()
        mock_msg.error.return_value = None
        mock_msg.value.return_value = json.dumps({"key": "value"}).encode('utf-8')

        poll_counter = 0

        def poll_side_effect(*args, **kwargs):
            nonlocal poll_counter
            poll_counter += 1
            if poll_counter == 1:
                return mock_msg
            elif poll_counter == 2:
                QueueSync.stop_all_consumers()
            return None

        mock_consumer_instance.poll.side_effect = poll_side_effect

        # 测试回调
        callback_mock = MagicMock(return_value=True)
        result = QueueSync.consume(callback_mock, "test_topic")

        # 等待处理完成
        time.sleep(0.5)

        # 验证结果
        self.assertTrue(result)
        mock_consumer_class.assert_called_once_with({
            'bootstrap.servers': QueueSync.bootstrap_servers,
            'group.id': 'default_group',
            'auto.offset.reset': 'earliest',
            'enable.auto.commit': False,
            'max.poll.interval.ms': 300000,
            'session.timeout.ms': 10000,
        })
        mock_consumer_instance.subscribe.assert_called_once_with(["test_topic"])
        callback_mock.assert_called_once_with({"key": "value"})
        mock_consumer_instance.commit.assert_called_once()

    @patch('quantguard.worker.sync.queue.Consumer')
    def test_consume_with_kafka_error(self, mock_consumer_class):
        QueueSync._stop_consumers = False
        """测试消费遇到Kafka错误"""
        mock_consumer_instance = MagicMock()
        mock_consumer_class.return_value = mock_consumer_instance

        # 模拟错误消息
        mock_error_msg = MagicMock()
        mock_error_msg.error.return_value = KafkaError(KafkaError._ALL_BROKERS_DOWN)

        poll_counter = 0

        def poll_side_effect(*args, **kwargs):
            nonlocal poll_counter
            poll_counter += 1
            if poll_counter == 1:
                return mock_error_msg
            elif poll_counter == 2:
                QueueSync.stop_all_consumers()
            return None

        mock_consumer_instance.poll.side_effect = poll_side_effect

        callback_mock = MagicMock()
        QueueSync.consume(callback_mock, "test_topic")

        time.sleep(0.5)
        callback_mock.assert_not_called()

    @patch('quantguard.worker.sync.queue.Consumer')
    def test_consume_callback_failure(self, mock_consumer_class):
        QueueSync._stop_consumers = False
        """测试回调函数失败情况"""
        mock_consumer_instance = MagicMock()
        mock_consumer_class.return_value = mock_consumer_instance

        # 模拟消息
        mock_msg = MagicMock()
        mock_msg.error.return_value = None
        mock_msg.value.return_value = json.dumps({"test": "data"}).encode('utf-8')

        poll_counter = 0

        def poll_side_effect(*args, **kwargs):
            nonlocal poll_counter
            poll_counter += 1
            if poll_counter == 1:
                return mock_msg
            elif poll_counter == 2:
                QueueSync.stop_all_consumers()
            return None

        mock_consumer_instance.poll.side_effect = poll_side_effect

        logger = logging.getLogger('quantguard.worker.sync.queue')
        with self.assertLogs(logger, level='ERROR') as cm:
            QueueSync.consume(lambda x: 1 / 0, "test_topic")
            time.sleep(0.5)
            self.assertTrue(any("division by zero" in log for log in cm.output))
            mock_consumer_instance.commit.assert_called_once()

    @patch('quantguard.worker.sync.queue.Consumer')
    def test_consume_partition_eof(self, mock_consumer_class):
        QueueSync._stop_consumers = False
        """测试消费到达分区末尾"""
        mock_consumer_instance = MagicMock()
        mock_consumer_class.return_value = mock_consumer_instance

        # 模拟分区末尾消息
        mock_eof_msg = MagicMock()
        mock_eof_msg.error.return_value = KafkaError(KafkaError._PARTITION_EOF)

        poll_counter = 0

        def poll_side_effect(*args, **kwargs):
            nonlocal poll_counter
            poll_counter += 1
            if poll_counter == 1:
                return mock_eof_msg
            elif poll_counter == 2:
                QueueSync.stop_all_consumers()
            return None

        mock_consumer_instance.poll.side_effect = poll_side_effect

        callback_mock = MagicMock()
        QueueSync.consume(callback_mock, "test_topic")

        time.sleep(0.5)
        callback_mock.assert_not_called()
        mock_consumer_instance.commit.assert_not_called()


@unittest.skipUnless(os.getenv('INTEGRATION_TEST'), "需要Kafka环境")
class TestQueueSyncIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_topic = f"test_topic_{int(time.time())}"

    def test_produce_and_consume(self):
        """集成测试：生产和消费消息"""
        test_message = {"test": "data"}
        received_messages = []
        event = threading.Event()

        def callback(msg):
            received_messages.append(msg)
            event.set()
            return True

        # 启动消费者
        QueueSync.consume(callback, self.test_topic)
        # 生产消息
        QueueSync.produce(test_message, self.test_topic)
        # 等待消息被消费
        event.wait(5)

        self.assertEqual(len(received_messages), 1)
        self.assertEqual(received_messages[0], test_message)


if __name__ == '__main__':
    unittest.main()