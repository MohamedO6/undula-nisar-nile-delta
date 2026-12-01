# Table 5. Machine-learning benchmark (leave-one-site-out).

| Task (LOSO) | Model | Ablation | RMSE (mean over 5 folds) | R2 (mean over 5 folds) | Delta R2 vs A | Delta RMSE vs A |
| --- | --- | --- | --- | --- | --- | --- |
| NDVI anomaly | Ridge | A: Sentinel-1 only | 0.0999 | 0.214 |  |  |
| NDVI anomaly | Ridge | B: NISAR only | 0.1086 | 0.076 |  |  |
| NDVI anomaly | Ridge | C: Sentinel-1 + NISAR | 0.1010 | 0.197 |  |  |
| NDVI anomaly | Ridge | D: C + confounders | 0.0894 | 0.364 |  |  |
| NDVI anomaly | Ridge | Delta C − A (adding NISAR) |  |  | -0.017 | +0.0011 |
| NDVI anomaly | Ridge | Delta D − C (adding confounders) |  |  | +0.167 | -0.0116 |
| NDVI anomaly | HGB | A: Sentinel-1 only | 0.0941 | 0.303 |  |  |
| NDVI anomaly | HGB | B: NISAR only | 0.1015 | 0.192 |  |  |
| NDVI anomaly | HGB | C: Sentinel-1 + NISAR | 0.0900 | 0.363 |  |  |
| NDVI anomaly | HGB | D: C + confounders | 0.0783 | 0.513 |  |  |
| NDVI anomaly | HGB | Delta C − A (adding NISAR) |  |  | +0.060 | -0.0041 |
| NDVI anomaly | HGB | Delta D − C (adding confounders) |  |  | +0.150 | -0.0117 |
| First differences | Ridge | A: Sentinel-1 only | 0.0627 | 0.025 |  |  |
| First differences | Ridge | B: NISAR only | 0.0631 | 0.014 |  |  |
| First differences | Ridge | C: Sentinel-1 + NISAR | 0.0621 | 0.047 |  |  |
| First differences | Ridge | D: C + confounders | 0.0607 | 0.083 |  |  |
| First differences | Ridge | Delta C − A (adding NISAR) |  |  | +0.022 | -0.0006 |
| First differences | Ridge | Delta D − C (adding confounders) |  |  | +0.036 | -0.0014 |
| First differences | HGB | A: Sentinel-1 only | 0.0632 | -0.004 |  |  |
| First differences | HGB | B: NISAR only | 0.0638 | -0.007 |  |  |
| First differences | HGB | C: Sentinel-1 + NISAR | 0.0634 | -0.001 |  |  |
| First differences | HGB | D: C + confounders | 0.0619 | 0.041 |  |  |
| First differences | HGB | Delta C − A (adding NISAR) |  |  | +0.003 | +0.0001 |
| First differences | HGB | Delta D − C (adding confounders) |  |  | +0.042 | -0.0015 |
