from datetime import datetime, timedelta
from airflow import DAG
from airflow.providers.docker.operators.docker import DockerOperator
from docker.types import Mount

default_args = {
    'owner': 'omni-store',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'spark_recommender_batch',
    default_args=default_args,
    description='Run Spark ALS Recommendation Batch Job using Maven',
    schedule_interval='@daily',  # 每天執行一次
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['spark', 'recommendation'],
) as dag:

    # 由於我們掛載了 docker.sock，DockerOperator 會在您的宿主機上啟動新容器
    run_spark_batch = DockerOperator(
        task_id='run_als_batch_job',
        image='maven:3.9.6-eclipse-temurin-17',
        api_version='auto',
        auto_remove='force',  # 執行完畢後自動刪除暫時的 Maven 容器
        command='bash -c "mvn compile exec:java -Dmaven.compiler.release=17 -Dexec.mainClass=com.omni.recommender.spark.RecommenderBatchJob"',
        docker_url='unix://var/run/docker.sock',
        network_mode='ecommerce_ecommerce-network',  # 讓新容器能夠存取 Redis 和 MinIO
        environment={
            'MINIO_ENDPOINT': 'http://ecommerce-minio:9000',
            'REDIS_HOST': 'ecommerce-redis',
            'JAVA_TOOL_OPTIONS': '--add-opens=java.base/sun.nio.ch=ALL-UNNAMED --add-opens=java.base/java.nio=ALL-UNNAMED --add-opens=java.base/java.util=ALL-UNNAMED --add-opens=java.base/java.lang=ALL-UNNAMED --add-opens=java.base/java.lang.invoke=ALL-UNNAMED'
        },
        mounts=[
            Mount(
                source='D:/桌面/MonoRepository/e-commerce-platform',
                target='/workspace',
                type='bind'
            )
        ],
        working_dir='/workspace/spark-recommender',
        mount_tmp_dir=False
    )

    run_spark_batch
