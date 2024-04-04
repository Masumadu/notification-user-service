import json

from kafka import KafkaProducer
from kafka.errors import KafkaError
from loguru import logger

from app.core.exceptions import AppException
from config import settings


def json_serializer(data):
    return json.dumps(data).encode("UTF-8")


def get_partition(key, all, available):
    return 0


def on_success(value):
    logger.info(f"{value} successfully published to topic {value.topic}")


def on_error(exc):
    logger.error(f"{exc} occurred while publishing to kafka")


def publish_to_kafka(topic, value):
    try:
        producer = KafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap_servers.split("|"),
            value_serializer=json_serializer,
            partitioner=get_partition,
            security_protocol="SASL_PLAINTEXT",
            sasl_mechanism="SCRAM-SHA-256",
            sasl_plain_username=settings.kafka_server_username,
            sasl_plain_password=settings.kafka_server_password,
        )
        producer.send(topic=topic, value=value).add_callback(on_success).add_errback(
            on_error
        )
        return True
    except KafkaError as exc:
        raise AppException.InternalServerException(
            error_message=f"kafka error with error {exc}"
        )
