import pandas as pd
from pipeline.bronze_agent import bronze_clean
from pipeline.silver_agent import silver_transform
from pipeline.gold_agent import gold_aggregate
from google.cloud import storage
import tempfile, os

def run_pipeline(event, context):
    client = storage.Client()
    bucket_name = event['bucket']
    file_name = event['name']

    bronze_bucket = client.bucket(bucket_name)
    silver_bucket = client.bucket('silver-bucket')
    gold_bucket = client.bucket('gold-bucket')

    _, temp_local_path = tempfile.mkstemp(suffix=".csv")
    blob = bronze_bucket.blob(file_name)
    blob.download_to_filename(temp_local_path)

    raw_data = pd.read_csv(temp_local_path)
    bronze_df = bronze_clean(raw_data)
    silver_df = silver_transform(bronze_df)
    gold_df = gold_aggregate(silver_df)

    silver_file_name = f"silver_{file_name}"
    silver_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
    silver_df.to_csv(silver_temp.name, index=False)
    silver_blob = silver_bucket.blob(silver_file_name)
    silver_blob.upload_from_filename(silver_temp.name)
    os.unlink(silver_temp.name)

    gold_file_name = f"gold_{file_name}"
    gold_temp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
    gold_df.to_csv(gold_temp.name, index=False)
    gold_blob = gold_bucket.blob(gold_file_name)
    gold_blob.upload_from_filename(gold_temp.name)
    os.unlink(gold_temp.name)

    print(f"Processed file {file_name} -> silver and gold buckets")
