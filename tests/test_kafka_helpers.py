"""Broker-free tests of the Kafka runtime's fresh-broker retry logic."""
import pytest
from confluent_kafka import KafkaError, KafkaException, TopicPartition

from fedcast import kafka_runtime as kr


class FlakyConsumer:
    """Answers NOT_LEADER_FOR_PARTITION `fails` times, then returns watermarks."""

    def __init__(self, fails, code=KafkaError.NOT_LEADER_FOR_PARTITION):
        self.fails, self.code, self.calls = fails, code, 0

    def get_watermark_offsets(self, tp, timeout=None, cached=False):
        self.calls += 1
        if self.calls <= self.fails:
            raise KafkaException(KafkaError(self.code))
        return 0, 42


def test_watermarks_retry_while_leaders_are_elected(monkeypatch):
    monkeypatch.setattr(kr.time, "sleep", lambda s: None)
    c = FlakyConsumer(fails=3)
    assert kr._watermarks(c, TopicPartition("t", 0)) == (0, 42)
    assert c.calls == 4


def test_watermarks_give_up_on_permanent_errors(monkeypatch):
    monkeypatch.setattr(kr.time, "sleep", lambda s: None)
    c = FlakyConsumer(fails=5, code=KafkaError.TOPIC_AUTHORIZATION_FAILED)
    with pytest.raises(KafkaException):
        kr._watermarks(c, TopicPartition("t", 0))
    assert c.calls == 1
