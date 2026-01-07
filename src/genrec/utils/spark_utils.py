from pyspark.sql import SparkSession
from src.genrec.utils.config_loader import config
import os

def get_spark_session(app_name=None):
    """获取或创建 SparkSession"""
    name = app_name or config.get("spark", {}).get("app_name", "GenRec")
    master = config.get("spark", {}).get("master", "local[*]")
    driver_memory = config.get("spark", {}).get("driver_memory", "4g")
    
    # 确保本地 Hadoop 目录配置 (Windows需要，Mac有时候也需要避免一些warning，虽然前面warning已确认无害)
    # os.environ['HADOOP_HOME'] = ... 暂不需要
    
    spark = SparkSession.builder \
        .appName(name) \
        .master(master) \
        .config("spark.driver.memory", driver_memory) \
        .config("spark.sql.caseSensitive", "false") \
        .config("spark.ui.showConsoleProgress", "true") \
        .getOrCreate()
        
    return spark
