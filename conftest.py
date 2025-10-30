import pytest
from pyspark.sql import SparkSession
from kafka import KafkaProducer, KafkaConsumer
@pytest.fixture(scope="module")
def spark_session():
    spark = SparkSession.builder \
        .appName("TestDataProcessor") \
        .config("spark.drive.extraClassPath", "C:/hadoop/share/hadoop/common/*") \
        .getOrCreate()
    yield spark
    spark.stop()



