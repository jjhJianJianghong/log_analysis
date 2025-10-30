import pytest
from pyspark.sql import SparkSession
from src.processors.data_processor import DataProcessor
import winutils  # 确保winutils可用


@pytest.fixture(scope="session")
def spark_session():
    """配置Spark会话"""
    spark = SparkSession.builder \
        .appName("TestDataCleaning") \
        .config("spark.driver.extraClassPath", "C:/Hadoop/winutils.jar") \
        .master("local[2]") \
        .getOrCreate()
    yield spark
    spark.stop()


def create_test_data(tmp_path):
    """创建测试数据文件"""
    data = [
        {"log_id": 1, "status": 200},
        {"log_id": 1, "status": 404},
        {"log_id": 2, "status": 500}
    ]
    df = spark.createDataFrame(data)
    input_path = tmp_path / "test_data.csv"
    df.write.csv(str(input_path), header=True)
    return str(input_path)


def test_deduplication(spark_session, tmp_path):
    input_path = create_test_data(tmp_path)

    processor = DataProcessor(spark_session)
    result_df = processor.clean_data(spark_session.read.csv(input_path))

    # 验证去重结果
    assert result_df.count() == 3
    assert result_df.select("log_id").distinct().count() == 2


def test_anomaly_detection(spark_session, tmp_path):
    input_path = create_test_data(tmp_path)

    processor = DataProcessor(spark_session)
    anomalies = processor.detect_anomalies(
        spark_session.read.csv(input_path)
    )

    # 验证异常检测
    assert anomalies.filter("alert = 'ERROR'").count() == 1