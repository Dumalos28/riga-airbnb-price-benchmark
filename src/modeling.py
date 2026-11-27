"""STAGES 4-5 - MODELING and EVALUATION. Three tasks, every model compared with its baseline on the SAME held-out test set.
  T1 CLASSIFICATION (assigned): is the listing priced ABOVE its local peer median?  Dummy | Logistic (baseline) | Decision Tree | Random Forest + higher models
  T2 REGRESSION (ours)        : annual advertised AVAILABLE NIGHTS (calendar-built)  Dummy | Linear (baseline)   | Decision Tree | Random Forest + higher models
  T3 BU-DRIVEN (ours)         : log(fair nightly price)  -> pricing benchmark for hosts (same model set)
DEFAULT hyper-parameters only: NO tuning of any model (course scope). The decision THRESHOLD is tuned on TRAINING out-of-fold
probabilities, never on the test set.   LECTURE LINK: Weeks 9, 11-12 (models), Weeks 9-12 (evaluation, baselines, thresholds)."""
import json, time, warnings
from datetime import datetime
import numpy as np, pandas as pd, joblib
import config as C
from src.features import CAT, NUM, FEATURES
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import (ExtraTreesClassifier, ExtraTreesRegressor, HistGradientBoostingClassifier,
                              HistGradientBoostingRegressor, RandomForestClassifier, RandomForestRegressor)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (balanced_accuracy_score, confusion_matrix, f1_score, mean_absolute_error, mean_squared_error, precision_score,
                             r2_score, recall_score, roc_auc_score)
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

BASELINE_CLF, BASELINE_REG = "Logistic Regression", "Linear Regression"
_XGB_NOTE = False
SEED = C.SEED

def _ohe():
    try:
        return OneHotEncoder(handle_unknown="ignore", min_frequency=5, sparse_output=False)
    except TypeError:                                   # older scikit-learn
        return OneHotEncoder(handle_unknown="ignore", sparse=False)

def make_pipe(model, scale=False):
    num = [("imp", SimpleImputer(strategy="median"))] + ([("sc", StandardScaler())] if scale else [])
    prep = ColumnTransformer([("num", Pipeline(num), NUM),
                              ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("oh", _ohe())]), CAT)])
    return Pipeline([("prep", prep), ("model", model)])

def clf_zoo():
    z = {"Dummy baseline": (DummyClassifier(strategy="prior"), False),
         "Logistic Regression": (LogisticRegression(max_iter=1000), True),
         "Decision Tree": (DecisionTreeClassifier(random_state=SEED), False),
         "Random Forest": (RandomForestClassifier(random_state=SEED, n_jobs=-1), False),
         "Extra Trees": (ExtraTreesClassifier(random_state=SEED, n_jobs=-1), False),
         "Gradient Boosting": (HistGradientBoostingClassifier(random_state=SEED), False)}
    try:
        from xgboost import XGBClassifier
        z["XGBoost"] = (XGBClassifier(eval_metric="logloss", random_state=SEED, n_jobs=-1), False)
    except Exception:
        global _XGB_NOTE
        if not _XGB_NOTE:
            print("  [info] xgboost not installed - skipped (pip install xgboost to include it)"); _XGB_NOTE = True
    return z

def reg_zoo():
    z = {"Dummy baseline": (DummyRegressor(), False), "Linear Regression": (LinearRegression(), True),
         "Decision Tree": (DecisionTreeRegressor(random_state=SEED), False),
         "Random Forest": (RandomForestRegressor(random_state=SEED, n_jobs=-1), False),
         "Extra Trees": (ExtraTreesRegressor(random_state=SEED, n_jobs=-1), False),
         "Gradient Boosting": (HistGradientBoostingRegressor(random_state=SEED), False)}
    try:
        from xgboost import XGBRegressor
        z["XGBoost"] = (XGBRegressor(random_state=SEED, n_jobs=-1), False)
    except Exception:
        pass
    return z

# ------------------------------------------------------------------------------------------ classification
def tune_threshold(y, p):
    """Business rule: a wrong 'above-market' flag and a wrong 'at/below' flag mislead the host equally, so the threshold maximises
    BALANCED ACCURACY (mean recall of both segments) on TRAINING out-of-fold probabilities. (F1 alone would reward 'flag everything'.)"""
    grid = np.round(np.arange(0.30, 0.701, 0.01), 2)
    f = [balanced_accuracy_score(y, p >= g) for g in grid]
    i = int(np.argmax(f)); return float(grid[i]), float(f[i]), grid, np.array(f)

def run_classification(train, test, log=print):
    Xtr, ytr, Xte, yte = train[FEATURES], train.y_above.values, test[FEATURES], test.y_above.values
    cv = StratifiedKFold(5, shuffle=True, random_state=SEED); rows, fitted, cms, thr_curve = [], {}, {}, None
    for name, (m, sc) in clf_zoo().items():
        t0 = time.time(); p = make_pipe(m, sc)
        oof = cross_val_predict(make_pipe(*clf_zoo()[name]), Xtr, ytr, cv=cv, method="predict_proba")[:, 1]
        thr, cvf1, grid, fcurve = tune_threshold(ytr, oof) if name != "Dummy baseline" else (0.5, balanced_accuracy_score(ytr, oof >= 0.5), None, None)
        p.fit(Xtr, ytr); pr = p.predict_proba(Xte)[:, 1]; pred = (pr >= thr).astype(int)
        rows.append(dict(model=name, threshold=thr, cv_bal_acc=round(cvf1, 4), bal_acc=round(balanced_accuracy_score(yte, pred), 4), precision=round(precision_score(yte, pred, zero_division=0), 4),
                         recall=round(recall_score(yte, pred), 4), f1=round(f1_score(yte, pred, zero_division=0), 4),
                         roc_auc=round(0.5 if name == "Dummy baseline" else roc_auc_score(yte, pr), 4), seconds=round(time.time() - t0, 1)))
        fitted[name] = (p, thr); cms[name] = confusion_matrix(yte, pred).tolist()
        log(f"  CLF {name:<20} thr={thr:.2f}  cv_balAcc={cvf1:.3f}  test: P={rows[-1]['precision']:.3f} R={rows[-1]['recall']:.3f} F1={rows[-1]['f1']:.3f} AUC={rows[-1]['roc_auc']:.3f}")
    tab = pd.DataFrame(rows)
    best = tab[tab.model != "Dummy baseline"].sort_values("cv_bal_acc", ascending=False).iloc[0].model     # chosen on TRAIN CV, not on test
    oof = cross_val_predict(make_pipe(*clf_zoo()[best]), Xtr, ytr, cv=cv, method="predict_proba")[:, 1]
    _, _, grid, fcurve = tune_threshold(ytr, oof)
    curve = pd.DataFrame({"threshold": grid, "precision": [precision_score(ytr, oof >= g, zero_division=0) for g in grid],
                          "recall": [recall_score(ytr, oof >= g) for g in grid], "balanced_accuracy": fcurve}).round(4)
    return {"table": tab, "fitted": fitted, "best": best, "cms": cms, "curve": curve}

# ------------------------------------------------------------------------------------------ regression
def run_regression(train, test, target, back, label, log=print, baseline=BASELINE_REG):
    Xtr, ytr, Xte, yte = train[FEATURES], target(train), test[FEATURES], target(test)
    cv = KFold(5, shuffle=True, random_state=SEED); rows, fitted = [], {}
    for name, (m, sc) in reg_zoo().items():
        t0 = time.time(); p = make_pipe(m, sc)
        cvr2 = cross_val_score(make_pipe(*reg_zoo()[name]), Xtr, ytr, cv=cv, scoring="r2").mean()
        p.fit(Xtr, ytr); pr = p.predict(Xte)
        rows.append(dict(model=name, cv_r2=round(cvr2, 4), r2=round(r2_score(yte, pr), 4), mae=round(mean_absolute_error(yte, pr), 4),
                         rmse=round(float(np.sqrt(mean_squared_error(yte, pr))), 4),
                         mae_orig=round(mean_absolute_error(back(yte), back(pr)), 1), seconds=round(time.time() - t0, 1)))
        fitted[name] = p
        log(f"  {label} {name:<20} cv_r2={cvr2:.3f}  test: R2={rows[-1]['r2']:.3f} MAE={rows[-1]['mae']:.3f} RMSE={rows[-1]['rmse']:.3f} MAE_orig={rows[-1]['mae_orig']:.1f}")
    tab = pd.DataFrame(rows)
    best = tab[tab.model != "Dummy baseline"].sort_values("cv_r2", ascending=False).iloc[0].model
    return {"table": tab, "fitted": fitted, "best": best}

# ------------------------------------------------------------------------------------------ everything
def train_all(train, test, pt, art_dir=None, log=print):
    warnings.filterwarnings("ignore"); art = art_dir or C.ART
    log("T1  CLASSIFICATION - above local peer median (assigned)")
    clf = run_classification(train, test, log)
    log("T2  REGRESSION - annual advertised available nights (0-365)")
    reg = run_regression(train, test, lambda d: d.avail_nights.values, lambda v: v, "REG", log)
    log("T3  BU-DRIVEN - fair nightly price (log scale), all listings")
    bu = run_regression(train, test, lambda d: np.log(d.price.values), np.exp, "BU ", log)

    best_c, thr = clf["best"], clf["fitted"][clf["best"]][1]
    imp = pd.DataFrame()
    for nm in ["Random Forest", best_c]:
        if nm in clf["fitted"] and hasattr(clf["fitted"][nm][0].named_steps["model"], "feature_importances_"):
            pipe = clf["fitted"][nm][0]
            imp = pd.DataFrame({"feature": pipe.named_steps["prep"].get_feature_names_out(),
                                "importance": pipe.named_steps["model"].feature_importances_}).sort_values("importance", ascending=False).head(15)
            imp["model"] = nm; break
    def gain(tab, col, base):                              # improvement of the winner over its baseline
        b = tab[tab.model == base][col].iloc[0]; return b
    ct, rt, bt = clf["table"], reg["table"], bu["table"]
    metrics = {
        "version": C.MODEL_VERSION, "trained_at": datetime.now().isoformat(timespec="seconds"), "city": C.CITY, "snapshot": C.SNAPSHOT_LABEL,
        "split": f"{int((1 - C.TEST_SIZE) * 100)}/{int(C.TEST_SIZE * 100)} stratified, random_state={C.SEED}; 5-fold CV on the training part; default hyper-parameters (no tuning)",
        "n_train": int(len(train)), "n_test": int(len(test)), 
        "clf": {"best": best_c, "threshold": thr, "above_rate_train": float(train.y_above.mean()), "above_rate_test": float(test.y_above.mean()),
                "winner": ct[ct.model == best_c].iloc[0].to_dict(), "baseline_logreg": ct[ct.model == BASELINE_CLF].iloc[0].to_dict(),
                "dummy": ct[ct.model == "Dummy baseline"].iloc[0].to_dict(), "confusion_matrix_winner": clf["cms"][best_c]},
        "reg": {"best": reg["best"], "winner": rt[rt.model == reg["best"]].iloc[0].to_dict(), "baseline_linear": rt[rt.model == BASELINE_REG].iloc[0].to_dict(),
                "dummy": rt[rt.model == "Dummy baseline"].iloc[0].to_dict()},
        "bu": {"best": bu["best"], "winner": bt[bt.model == bu["best"]].iloc[0].to_dict(), "baseline_linear": bt[bt.model == BASELINE_REG].iloc[0].to_dict(),
               "dummy": bt[bt.model == "Dummy baseline"].iloc[0].to_dict()},
        "versions": _versions(),
    }
    # ---- bundle for the web app (models trained on the TRAIN split = exactly the models evaluated above) ----
    defaults = {c: float(train[c].median()) for c in NUM}
    defaults.update({c: train[c].mode().iloc[0] for c in CAT})
    bundle = {"version": C.MODEL_VERSION, "trained_at": metrics["trained_at"], "features": FEATURES, "cat": CAT, "num": NUM,
              "clf": clf["fitted"][best_c][0], "threshold": thr, "clf_name": best_c,
              "reg": reg["fitted"][reg["best"]], "reg_name": reg["best"], "bu": bu["fitted"][bu["best"]], "bu_name": bu["best"],
              "peer_tables": pt, "defaults": defaults, "cat_options": {c: sorted(train[c].dropna().unique().tolist()) for c in CAT},
              "bounds": {c: (float(train[c].quantile(.01)), float(train[c].quantile(.99))) for c in NUM},
              "labels": {"above": C.LABEL_ABOVE, "below": C.LABEL_BELOW}, "metrics": metrics}
    joblib.dump(bundle, art / "model_bundle.joblib", compress=3)
    joblib.dump(clf["fitted"][best_c][0], art / "model_clf.pkl", compress=3); joblib.dump(reg["fitted"][reg["best"]], art / "model_reg.pkl", compress=3)
    joblib.dump(bu["fitted"][bu["best"]], art / "model_bu.pkl", compress=3)
    (art / "feature_columns.json").write_text(json.dumps(FEATURES))
    (art / "metrics.json").write_text(json.dumps(metrics, indent=2, default=float))
    ct.to_csv(art / "compare_classification.csv", index=False); rt.to_csv(art / "compare_regression.csv", index=False)
    bt.to_csv(art / "compare_bu_price.csv", index=False); clf["curve"].to_csv(art / "threshold_curve.csv", index=False)
    if len(imp): imp.to_csv(art / "feature_importance.csv", index=False)
    log(f"  saved models + metrics to {art}")
    return {"clf": clf, "reg": reg, "bu": bu, "metrics": metrics, "importance": imp}

def _versions():
    import sys, sklearn
    v = {"python": sys.version.split()[0], "scikit-learn": sklearn.__version__, "pandas": pd.__version__, "numpy": np.__version__}
    for m in ["duckdb", "xgboost", "pymongo", "streamlit"]:
        try: v[m] = __import__(m).__version__
        except Exception: v[m] = "not installed"
    return v
