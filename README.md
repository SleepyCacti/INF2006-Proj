# INF2006 Analytics Dashboard (Enhanced)

A cloud-ready Streamlit dashboard for your INF2006 project with filters, KPIs, multiple charts, and optional Spark preprocessing.

## Features
- Dataset auto-discovery and CSV/Excel upload
- Date & category filters
- KPI tiles (rows, sum/avg metric, unique categories)
- Charts (Matplotlib-only): line, bar (Top-N), correlation heatmap
- Export filtered data as CSV
- Dockerized for easy cloud deploy
- Optional PySpark preprocessing job

## Local Run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Docker
```bash
docker build -t inf2006-dashboard .
docker run -p 8501:8501 inf2006-dashboard
```
Open http://localhost:8501

## Cloud Hints
- **AWS App Runner** or **Cloud Run**: build from Dockerfile, set port 8501.
- **AWS EC2**: install Docker or Python and run as above.
- Add storage (S3/GCS) if you want persistent datasets.

## Spark Preprocessing (Optional Bonus)
```bash
# Example
spark-submit spark_preprocess.py /path/to/input.csv ./output_parquet date_col metric_col
```
Then point the dashboard to the processed Parquet (convert to CSV first if needed).

## Notes
- Charts use Matplotlib (one chart per figure, default colors) per assignment guidance.
- The app auto-detects date-like columns and numeric metrics.
- You can upload new datasets directly in the sidebar.
