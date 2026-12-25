# Credit card fraud detection | How many alerts should analysts review?

**Python · NumPy · DuckDB SQL · Snowflake · Power BI**

In a 12-hour historical test, doubling the review queue from five to ten payments per hour surfaced **26 additional fraud cases**. Analysts would also have investigated **34 more legitimate payments**. This project measures what a larger queue buys a fraud team when staff time is limited.

Download the repository using **Code → Download ZIP** and open **Dashboard.html** locally to compare eight review limits. The screenshots below show two views of the interactive HTML dashboard.

[Interactive dashboard](Dashboard.html) · [Model code](05_Python/train.py) · [SQL ranking](04_SQL/hourly.sql) · [Power BI](07_Power_BI/Fraud.pbip) · [QA](09_Documentation/QA.md)

![Five reviews per hour](10_Dashboard_Screenshots/Overview.png)

## Should the team expand the queue?

Evaluate ten reviews per hour in a longer shadow trial. On this 12-hour holdout the larger queue surfaced 26 more frauds at the cost of 34 additional false alerts. Staffing and investigation costs are unknown. Keep decisions with analysts until performance is tested over longer periods with realistic label delays.

| Reviews/hour | Reviews | Found | Missed | False alerts | Precision | Recall |
|---:|---:|---:|---:|---:|---:|---:|
| 5 | 60 | 45 | 70 | 15 | 75.0% | 39.1% |
| 10 | 120 | 71 | 44 | 49 | 59.2% | 61.7% |
| 20 | 240 | 89 | 26 | 151 | 37.1% | 77.4% |

The five-review limit caps detection even with perfect ordering. Hour 42 alone had 18 frauds. At hour 45, all five reviewed transactions were legitimate. Investigate capacity allocation across hours in a future test. The amount-only baseline found zero frauds at the five-review limit on this particular holdout.

![Review capacity scenario](10_Dashboard_Screenshots/Capacity.png)

## How the ranking was tested

The [MLG–ULB benchmark](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud) contains 284,807 anonymized transactions with 492 fraud labels. The [TensorFlow tutorial](https://www.tensorflow.org/tutorials/structured_data/imbalanced_data) provides the CSV mirror. See [input notes](02_Raw_Data/Source.md).

Train on hours 0–23. Compare unweighted and 10× positive-weight logistic regression and ranking by amount on hours 24–35. Choose the most frauds found under the five-review limit, breaking ties by average precision. Weighted logistic found 29 versus 28 for unweighted and zero for amount. Retain that fitted model and evaluate once on hours 36–47. Other budgets are exploratory.

The holdout contained 92,576 transactions and 115 frauds. Average precision was 0.6774 and ROC AUC was 0.9459. Precision answers how many reviewed alerts carried a fraud label. Recall answers how many fraud labels the team saw. Ranking scores are uncalibrated.

## Run locally

Open Dashboard.html offline. Select a review budget to change the cards. The lower chart stays at the five-review benchmark.

From the extracted folder with Python 3.12 run the following commands. The training script retrieves the original CSV if absent and checks its SHA-256 digest. Raw transactions and Desktop caches are excluded.

```powershell
python -m pip install -r requirements.txt
python 05_Python/train.py
python 05_Python/dashboard.py
```

For a relocated copy run `python 05_Python/powerbi.py` before opening Fraud.pbip and refreshing. The generator rewrites report definitions and binds hourly.csv to the current folder. Preserve any custom edits first. Power BI displays the fixed benchmark. [Snowflake verification SQL](06_Snowflake/Check.sql) recomputes totals from the 12 aggregate rows only.

[Capacity comparison](03_Results/capacity.csv) · [Validation](03_Results/validation.csv) · [Metrics](03_Results/metrics.json)
