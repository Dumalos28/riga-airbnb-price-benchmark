# System Explanation

## 1. Project purpose

Riga Airbnb Price Benchmark is a web-based decision-support system for short-term-rental hosts and property managers in Riga, Latvia. It compares listing characteristics with similar listings in the September 2026 Inside Airbnb snapshot and provides three types of estimates.

The application is educational. It does not book accommodation, access Airbnb accounts, estimate guaranteed revenue or establish legal compliance.

## 2. The three prediction tasks

### Task 1 — Neighbourhood-relative price segment (classification)

The label answers: is the listing's advertised nightly price strictly above the median price for its comparable peer group, or at/below it?

Peer groups are defined by neighbourhood, room type and capacity bands (1–2, 3–4, 5–6 and 7+ guests). When a group has fewer than five training records, the documented fallback hierarchy is applied. Peer reference medians are fitted from training records only. The listing price is used to construct the target, not as a model predictor.

### Task 2 — Annual advertised available nights (regression)

The target is the count of calendar days marked available across the next 365 days, with a valid range of 0–365. It describes advertised availability only. An unavailable day may represent a host block or a guest booking; the calendar does not distinguish these cases. The target is therefore not occupancy or confirmed reservations.

### Task 3 — Fair nightly price (business-driven regression)

This model predicts log(advertised nightly price) from listing characteristics. Its output is transformed back into a nightly price benchmark for comparison with a host's intended price.

## 3. Model inputs and leakage prevention

At prediction time, the model uses categorical and numeric listing characteristics such as room type, property type, neighbourhood, capacity, bedrooms, beds, bathrooms, amenities and host experience/listing count. The price field and price-derived values are excluded from model inputs. Calendar-derived availability summaries and review history are excluded from prediction features because they are unavailable for a new listing and/or directly reveal the availability target.

All imputers, encoders, scalers, models and peer-reference medians are fitted using the training split. The held-out test set is reserved for final comparison. Classification threshold selection is based on training-only out-of-fold prediction scores.

## 4. Saved project results

The submitted `artifacts/metrics.json` records a 2,306 / 577 train/test split (seed 42). The selected classification model is Gradient Boosting with threshold 0.42. Its held-out metrics are:

| Metric | Saved result |
|---|---:|
| Accuracy (computed from saved confusion matrix) | 65.9% |
| Balanced accuracy | 0.6587 |
| Precision | 0.6342 |
| Recall | 0.7465 |
| F1 | 0.6858 |
| ROC-AUC | 0.7476 |

The accuracy above is calculated from the saved confusion matrix: (165 + 215) / 577. It is not an independent rerun.

The selected annual advertised-availability model is Random Forest: R² 0.2449, MAE 76.3 nights, RMSE 98.7 nights. The fair-price model is Gradient Boosting: R² 0.5540 and MAE $22.5 per night. The monetary unit is shown as `$` in the source documentation; this documentation does not assert an externally verified currency conversion.

## 5. Application pages

- **Dashboard:** four headline classification KPIs (accuracy, precision, recall and ROC-AUC), key Riga market charts, review activity, advertised availability and the three selected model summaries.
- **Explore Riga:** interactive filters for neighbourhood, room type and capacity; market metrics, price distribution, location map and capacity comparison.
- **Price Check:** property-description form, predicted segment, probability, peer median, fair price and expected advertised availability; includes a what-if price comparison.
- **Bulk Analysis:** reads CSV/CSV.GZ files in chunks, applies the same inference function as Price Check, produces row-level results, running summary charts and downloadable output.
- **Model Evaluation:** displays model comparison tables, confusion matrix, threshold curve, model comparison chart and feature importance.
- **System Guide:** short explanation of the data flow, model roles and limitations.

## 6. Three selectable themes

The sidebar lets users choose:

1. **Midnight Blue** — dark blue-black panels and blue highlights.
2. **Ember Orange** — black panels and orange highlights.
3. **Violet Horizon** — deep violet panels and violet highlights.

Theme changes affect the dashboard presentation only. They do not modify the datasets, saved models or predictions.

## 7. High-level architecture

```text
Inside Airbnb source files
        |
        v
src/ingest.py  -> staged clean files / Parquet
        |
        v
src/etl.py     -> calendar + reviews aggregates (DuckDB or chunked pandas)
        |
        v
src/prep.py + src/features.py
        |       -> leakage-safe matrix, targets, train/test split, peer medians
        v
src/modeling.py -> selected classifier + two regressors + evaluation artifacts
        |
        v
artifacts/model_bundle.joblib + artifacts/riga_airbnb.duckdb + dash_*.csv
        |
        v
app.py -> src/core.py (single prediction path) / src/bigdata.py (chunked bulk scoring)
        |
        v
Streamlit dashboard
```

Normal web-app use is inference-only. The application does not read the 1.25 million calendar rows or raw reviews on every page view; it reads the saved model bundle and compact analytical tables.

## 8. Limitations

The dataset is a single historical snapshot. Listing descriptions do not capture every factor affecting price, including exact micro-location, renovation quality, photographs, views and host strategy. The availability target is ambiguous between blocks and bookings. The models can drift as market conditions and regulation change. Outputs should be used as comparison signals, not as guarantees or instructions to change prices.
