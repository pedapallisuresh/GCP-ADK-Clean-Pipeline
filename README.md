# 🧹 GCP ADK Clean Pipeline

Google Cloud Function implementing **Medallion Architecture** (Bronze → Silver → Gold) for automated data cleaning pipeline.

Triggered by GCS file upload → Raw CSV processed → Silver/Gold outputs uploaded.

## 🏗️ Architecture

```
GCS Bronze Bucket (raw CSV upload)
       ↓ trigger
Cloud Function (main.py)
  ├── pipeline.bronze_agent: dedup, dropna, trim
  ├── pipeline.silver_agent: type conv, date parse, impute
  └── pipeline.gold_agent: groupby aggregations
       ↓ outputs
GCS Silver Bucket (cleaned)
GCS Gold Bucket (aggregated)
```

## 🚀 Deploy to GCP

### Prerequisites
```bash
gcloud auth login
gcloud config set project YOUR-PROJECT-ID
gsutil mb -p $GOOGLE_CLOUD_PROJECT gs://bronze-bucket gs://silver-bucket gs://gold-bucket
```

### Deploy Function
```bash
cd cloud_function
gcloud functions deploy gcp-adk-clean-pipeline \
  --gen2 \
  --runtime=python312 \
  --region=us-central1 \
  --source=. \
  --entry-point=run_pipeline \
  --trigger-event=google.storage.object.finalize \
  --trigger-resource-bucket=bronze-bucket \
  --allow-unauthenticated \
  --timeout=540s \
  --memory=512MB
```

## 🧪 Local Testing

Create `test_local.py`:
```python
from main import run_pipeline
event = {'bucket': 'bronze-bucket', 'name': 'test.csv'}
context = {}
run_pipeline(event, context)
```

```bash
pip install -r requirements.txt
python test_local.py  # (mock GCS)
```

## 📦 Files
- `main.py`: GCF handler
- `pipeline/`: Bronze/Silver/Gold agents
- `requirements.txt`: pandas, google-cloud-storage

## 📥 Releases &amp; Downloads

Download release artifacts, sample data, and additional resources from the [latest releases](https://github.com/pedapallisuresh/GCP-ADK-Clean-Pipeline/releases).

## 🔧 Customization
Edit agents in `pipeline/*.py` for domain logic.

## 📄 License
MIT - see LICENSE
