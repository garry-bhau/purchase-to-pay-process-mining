# Late-invoice model

Created by `src/train_late_model.py`. Do not edit by hand.

## Data by time

Late means cleared more than 60 days after the vendor's invoice date. This is our definition, not a contract term.

| part | from | to | items | unknown_left_out | late_percent | answer_not_known_on_1_august |
|---|---|---|---|---|---|---|
| Train | 2018-01-01 | 2018-04-30 | 76,882 | 10 | 56.2 | 1,843 |
| Tune | 2018-05-01 | 2018-05-31 | 19,925 | 1 | 57 | 5,695 |
| Test | 2018-08-01 | 2018-09-30 | 31,757 | 434 | 58.6 | 31,704 |

## Choosing the version on May

Higher PR_AUC is better. Only May was used for this choice.

| model | PR_AUC | ROC_AUC | Brier | late_percent_in_top_20 |
|---|---|---|---|---|
| Vendor baseline | 0.93 | 0.913 | 0.114 | 99.5 |
| LightGBM without history | 0.952 | 0.933 | 0.103 | 100 |
| LightGBM with history | 0.946 | 0.926 | 0.107 | 100 |

## Test results

August and September, used once. Chosen version: LightGBM without history, 78 trees. PR_AUC of a random guess equals the share of late items. Lower Brier is better.

| model | PR_AUC | ROC_AUC | Brier | late_percent_in_top_20 |
|---|---|---|---|---|
| Same guess for all | 0.586 | 0.5 | 0.243 | 58.6 |
| Vendor baseline | 0.943 | 0.924 | 0.108 | 99.4 |
| LightGBM without history | 0.948 | 0.926 | 0.103 | 99.9 |

## Leakage check

PR_AUC should fall close to the share of late items, and ROC_AUC close to 0.5.

| model | PR_AUC | ROC_AUC | Brier | late_percent_in_top_20 |
|---|---|---|---|---|
| Trained on shuffled answers | 0.545 | 0.463 | 0.243 | 39.6 |

## Calibration

Test items in ten equal groups, from lowest to highest predicted chance. See charts/late_model_calibration.png.

| group | items | predicted_percent | real_percent |
|---|---|---|---|
| 1 | 3,133 | 1.7 | 6.9 |
| 2 | 3,132 | 5.1 | 9.8 |
| 3 | 3,132 | 12.8 | 13.4 |
| 4 | 3,132 | 28.8 | 27.8 |
| 5 | 3,133 | 60.7 | 67.1 |
| 6 | 3,132 | 80.5 | 78.9 |
| 7 | 3,132 | 90.1 | 94.6 |
| 8 | 3,132 | 97.5 | 88.1 |
| 9 | 3,132 | 99 | 99.9 |
| 10 | 3,133 | 99 | 99.9 |

## What drives the predictions

Average size of the SHAP value. It shows what the model uses, not what causes late clearing. See charts/late_model_shap.png.

| input | average_effect |
|---|---|
| vendor_id | 2.299 |
| created_by | 0.41 |
| day_of_month | 0.149 |
| sub_spend_area | 0.138 |
| weekday | 0.011 |
| order_value_eur | 0.005 |
| spend_area | 0.003 |
| item_type | 0.002 |
| spend_classification | 0.001 |
| item_category | 0 |
| creator_type | 0 |
| company | 0 |
| document_type | 0 |
