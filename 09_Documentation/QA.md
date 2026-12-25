# Model and control notes

No missing or infinite values were found. All amounts were nonnegative. Time orders the batches and Class evaluates outcomes. Both stay outside the predictors. Log-transform amount with log1p, standardize using training means and standard deviations, and clip transformed values to ±20. Fit an L2-regularized logistic model with an unpenalized intercept by Newton iterations. Break tied scores by source row order. No raw row-level predictions are distributed.

There are 1,081 identical repeated rows including 378 in the test interval. Retain them because source IDs are unavailable. Excluding repeats only in the holdout still surfaces 45 of 114 frauds (39.47%). This sensitivity test does not retrain the model. Without card IDs, overlap between cardholders across periods cannot be ruled out.

At five per hour the test confusion matrix is TP 45, FP 15, FN 70 and TN 92,446. SQL window ranking agrees with pandas on the four review counts. Desktop showed 45 detected, 70 missed, 75.0% precision and 39.1% recall. The dashboard scenarios are fixed historical comparisons. Two days provide limited evidence for seasonality, source transformations or future drift. The experiment assumes training labels available at the split. No prospective performance claims.

Windows blocked a compiled scikit-learn dependency. The reproducible implementation uses NumPy for fitting and grouped score thresholds for average precision and ROC integration.

## Snowflake verification | 2026-12-25

P03_Fraud_Verification.sql reproduced the totals from 12 hourly summaries. Across 92,576 transactions, 60 reviews yielded 45 detections and 15 false alerts. Of 115 frauds, 70 were missed. Precision was 75.00% and recall was 39.13%. This checks aggregation only. Individual predictions were not recomputed in Snowflake.
