"""Phase 7, step 2: predict which invoices are cleared more than 60 days after
the vendor's invoice date, using only facts known when the order is created.

Results are saved in docs/late_model.md and docs/charts/.
Run src/run_compliance.py first.

Run from the project folder:  python src/train_late_model.py
"""
from pathlib import Path

import duckdb
import lightgbm as lgb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

from report import to_markdown

PROJECT = Path(__file__).parent.parent
DATA = PROJECT / "data" / "processed"
CHARTS = PROJECT / "docs" / "charts"

# The inputs. All of them are known on the day the order is created.
TEXT_COLUMNS = [
    "vendor_id", "created_by", "creator_type", "item_category", "item_type", "company",
    "document_type", "spend_classification", "spend_area", "sub_spend_area",
]
NUMBER_COLUMNS = ["order_value_eur", "weekday", "day_of_month"]
HISTORY_COLUMNS = ["vendor_cleared_before", "vendor_late_share_before", "vendor_average_days_before"]

WITHOUT_HISTORY = TEXT_COLUMNS + NUMBER_COLUMNS
WITH_HISTORY = WITHOUT_HISTORY + HISTORY_COLUMNS


def split_by_time(data):
    """Cut the data into train, tune and test by the day of the order."""
    day = pd.to_datetime(data["created_date"])
    train = data[day < "2018-05-01"]
    tune = data[(day >= "2018-05-01") & (day < "2018-06-01")]
    # June and July are a gap and are not used
    test = data[(day >= "2018-08-01") & (day < "2018-10-01")]
    return train.copy(), tune.copy(), test.copy()


def prepare_categories(train, others):
    """Turn text into categories, using only the values seen in training."""
    for column in TEXT_COLUMNS:
        known_values = sorted(train[column].unique())
        # A value never seen in training becomes empty, as it would in real life
        for table in [train] + others:
            known_only = table[column].where(table[column].isin(known_values))
            table[column] = pd.Categorical(known_only, categories=known_values)


def vendor_baseline(train, table):
    """Simple guess: how often was this vendor late in the training months?"""
    overall = train["is_late"].mean()
    vendors = train.groupby("vendor_id", observed=True)["is_late"].agg(["sum", "count"])

    # Pull vendors with few items towards the overall rate, by pretending each
    # vendor has 10 extra average items. One late item is not "100% late".
    rate = (vendors["sum"] + 10 * overall) / (vendors["count"] + 10)

    # New vendors get the overall rate
    return table["vendor_id"].astype(object).map(rate).fillna(overall).astype(float)


def train_lightgbm(train, tune, columns, answers=None):
    """Train the model. It stops adding trees when May no longer improves."""
    model = lgb.LGBMClassifier(
        n_estimators=1000, learning_rate=0.05, num_leaves=31, min_child_samples=100,
        random_state=42, deterministic=True, force_row_wise=True, n_jobs=4, verbose=-1,
    )
    model.fit(
        train[columns], train["is_late"] if answers is None else answers,
        eval_X=tune[columns], eval_y=tune["is_late"],
        callbacks=[lgb.early_stopping(50, verbose=False)],
    )
    return model


def predict(model, table, columns):
    """Return the predicted chance of being late, between 0 and 1."""
    return model.predict_proba(table[columns])[:, 1]


def score(name, answers, chances):
    """Measure how good the predictions are."""
    # The fifth of the items with the highest predicted chance
    top = np.argsort(-np.asarray(chances), kind="stable")[: len(answers) // 5]
    return {
        "model": name,
        "PR_AUC": round(average_precision_score(answers, chances), 3),
        "ROC_AUC": round(roc_auc_score(answers, chances), 3),
        "Brier": round(brier_score_loss(answers, chances), 3),
        "late_percent_in_top_20": round(100 * np.asarray(answers)[top].mean(), 1),
    }


def calibration_table(answers, chances):
    """Compare predicted and real late rates in ten groups of equal size."""
    table = pd.DataFrame({"late": np.asarray(answers), "chance": np.asarray(chances)})
    # rank() makes the groups equal even when many items share one chance
    table["group"] = pd.qcut(table["chance"].rank(method="first"), 10, labels=range(1, 11))
    result = table.groupby("group", observed=True).agg(
        items=("late", "size"), predicted_percent=("chance", "mean"), real_percent=("late", "mean"))
    result[["predicted_percent", "real_percent"]] = (
        100 * result[["predicted_percent", "real_percent"]]).round(1)
    return result.reset_index().astype({"group": int})


def shap_table(model, table, columns):
    """Measure how much each input moves the predictions, on average."""
    # LightGBM calculates SHAP values itself. The last column is the starting point.
    values = model.predict_proba(table[columns], pred_contrib=True)[:, :-1]
    result = pd.DataFrame({"input": columns, "average_effect": np.abs(values).mean(axis=0).round(3)})
    return result.sort_values("average_effect", ascending=False, ignore_index=True)


def clean_axes(axes):
    """Give both charts the same quiet look."""
    axes.spines[["top", "right"]].set_visible(False)
    axes.spines[["left", "bottom"]].set_color("#c2c2c2")
    axes.tick_params(colors="#666666", length=0)
    axes.set_axisbelow(True)


def draw_calibration(table):
    """Draw predicted against real late rates."""
    figure, axes = plt.subplots(figsize=(6.5, 6))
    clean_axes(axes)
    axes.grid(color="#e7e7e7", linewidth=0.8)

    # On the dashed line, predictions are exactly right
    axes.plot([0, 100], [0, 100], color="#666666", linewidth=1.5, linestyle=(0, (6, 4)))
    axes.text(47, 40, "Dashed: perfect prediction", color="#666666")
    axes.plot(table["predicted_percent"], table["real_percent"], color="#257de0", linewidth=2,
              marker="o", markersize=9, markeredgecolor="white", markeredgewidth=2,
              clip_on=False, zorder=3)

    axes.set(xlim=(0, 100), ylim=(0, 100))
    axes.set_xlabel("Predicted late, percent", color="#666666")
    axes.set_ylabel("Really late, percent", color="#666666")
    axes.set_title("Predicted and real late rates\nTest orders, August and September 2018, in ten equal groups",
                   loc="left", fontsize=11, color="#191919")
    figure.tight_layout()
    figure.savefig(CHARTS / "late_model_calibration.png", dpi=130)
    plt.close(figure)


def draw_shap(table):
    """Draw the six most important inputs as bars. The rest are close to zero."""
    top = table.head(6).iloc[::-1]
    figure, axes = plt.subplots(figsize=(7.5, 3.6))
    clean_axes(axes)
    bars = axes.barh(top["input"].str.replace("_", " "), top["average_effect"], color="#257de0", height=0.55)

    # Every bar has its number, so the axis numbers are not needed
    axes.bar_label(bars, fmt="%.2f", padding=4, color="#191919")
    axes.set_xticks([])
    axes.spines["bottom"].set_visible(False)
    axes.set_title("Which inputs move the prediction most\nAverage size of the SHAP value, test orders",
                   loc="left", fontsize=11, color="#191919")
    figure.tight_layout()
    figure.savefig(CHARTS / "late_model_shap.png", dpi=130)
    plt.close(figure)


if __name__ == "__main__":
    # Build the model table and load it
    db = duckdb.connect(str(DATA / "p2p.duckdb"))
    db.execute((PROJECT / "sql" / "19_model_data.sql").read_text(encoding="utf-8"))
    data = db.execute("SELECT * FROM model_data ORDER BY created_date, case_id").df()
    db.close()

    # Split by time and count the unknown answers before leaving them out
    parts = dict(zip(["Train", "Tune", "Test"], split_by_time(data)))
    split_rows = []
    for name, part in parts.items():
        split_rows.append({
            "part": name, "from": str(part["created_date"].min())[:10], "to": str(part["created_date"].max())[:10],
            "items": len(part), "unknown_left_out": int(part["is_late"].isna().sum()),
            "late_percent": round(100 * part["is_late"].mean(), 1),
            "answer_not_known_on_1_august": int((pd.to_datetime(part["answer_known_date"]) >= "2018-08-01").sum()),
        })
    train, tune, test = [part.dropna(subset=["is_late"]).copy() for part in parts.values()]
    prepare_categories(train, [tune, test])

    # Choose between two versions using May only
    models, tune_rows = {}, [score("Vendor baseline", tune["is_late"], vendor_baseline(train, tune))]
    for name, columns in {"LightGBM without history": WITHOUT_HISTORY, "LightGBM with history": WITH_HISTORY}.items():
        models[name] = (train_lightgbm(train, tune, columns), columns)
        tune_rows.append(score(name, tune["is_late"], predict(models[name][0], tune, columns)))
    best_name = max(tune_rows[1:], key=lambda row: row["PR_AUC"])["model"]
    model, columns = models[best_name]

    # Use the test months once, for the chosen model and the simple guesses
    chances = predict(model, test, columns)
    baseline = vendor_baseline(train, test)
    test_rows = [
        score("Same guess for all", test["is_late"], np.full(len(test), train["is_late"].mean())),
        score("Vendor baseline", test["is_late"], baseline),
        score(best_name, test["is_late"], chances),
    ]
    # With one guess for all there is no real "top 20 percent"
    test_rows[0]["late_percent_in_top_20"] = round(100 * test["is_late"].mean(), 1)

    # Leakage check: with shuffled answers there is nothing to learn, so the
    # score must fall to the share of late items
    shuffled = train["is_late"].sample(frac=1, random_state=42).to_numpy()
    shuffled_model = train_lightgbm(train, tune, columns, answers=shuffled)
    leak_rows = [score("Trained on shuffled answers", test["is_late"], predict(shuffled_model, test, columns))]

    # Draw the charts
    CHARTS.mkdir(exist_ok=True)
    calibration, effects = calibration_table(test["is_late"], chances), shap_table(model, test, columns)
    draw_calibration(calibration)
    draw_shap(effects)

    # Save the predictions for Power BI
    pd.DataFrame({"case_id": test["case_id"], "is_late": test["is_late"].astype(int),
                  "late_chance": chances, "vendor_baseline": baseline}).to_parquet(
        DATA / "late_predictions.parquet", index=False)

    # Write the page: heading, then a title, a note and a table for each part
    sections = [
        ("Data by time", "Late means cleared more than 60 days after the vendor's invoice date. This is our definition, not a contract term.", split_rows),
        ("Choosing the version on May", "Higher PR_AUC is better. Only May was used for this choice.", tune_rows),
        ("Test results", f"August and September, used once. Chosen version: {best_name}, {model.best_iteration_} trees. "
                         "PR_AUC of a random guess equals the share of late items. Lower Brier is better.", test_rows),
        ("Leakage check", "PR_AUC should fall close to the share of late items, and ROC_AUC close to 0.5.", leak_rows),
        ("Calibration", "Test items in ten equal groups, from lowest to highest predicted chance. See charts/late_model_calibration.png.", calibration),
        ("What drives the predictions", "Average size of the SHAP value. It shows what the model uses, not what causes late clearing. See charts/late_model_shap.png.", effects),
    ]
    page = ["# Late-invoice model", "", "Created by `src/train_late_model.py`. Do not edit by hand.", ""]
    for title, note, table in sections:
        page += [f"## {title}", "", note, "", to_markdown(pd.DataFrame(table)), ""]
    (PROJECT / "docs" / "late_model.md").write_text("\n".join(page), encoding="utf-8")
    print(f"Saved docs/late_model.md. Chosen: {best_name}")
