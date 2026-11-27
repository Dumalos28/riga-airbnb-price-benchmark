"""STAGE 6 - Evaluation -> business recommendation, written from the ACTUAL results (no invented numbers)."""
import pandas as pd
import config as C

def write(m, log=print):
    c, r, b = m["clf"], m["reg"], m["bu"]
    w, base, dm = c["winner"], c["baseline_logreg"], c["dummy"]
    seg = pd.read_csv(C.ART / "dash_segment_availability.csv").set_index("segment")
    a, o = seg.loc[C.LABEL_ABOVE], seg.loc[C.LABEL_BELOW]
    lines = [
        f"# Recommendation - {C.CITY}, {C.COUNTRY} ({C.SNAPSHOT_LABEL})",
        f"- Price-segment classifier: **{c['best']}** (threshold {c['threshold']:.2f}, tuned for balanced accuracy on training out-of-fold data). On the held-out test set: balanced accuracy {w['bal_acc']:.3f}, precision {w['precision']:.3f}, recall {w['recall']:.3f}, F1 {w['f1']:.3f}, ROC-AUC {w['roc_auc']:.3f}. "
        f"Dummy balanced accuracy {dm['bal_acc']:.3f}; Logistic Regression baseline: balanced accuracy {base['bal_acc']:.3f}, F1 {base['f1']:.3f}.",
        f"- Available-nights regression: **{r['best']}**: R2 {r['winner']['r2']:.3f}, MAE {r['winner']['mae']:.1f} nights, RMSE {r['winner']['rmse']:.1f} (Linear baseline R2 {r['baseline_linear']['r2']:.3f}; Dummy R2 {r['dummy']['r2']:.3f}).",
        f"- Fair-price model (BU-driven): **{b['best']}**: R2 {b['winner']['r2']:.3f} on log price, MAE {C.CURRENCY}{b['winner']['mae_orig']:.0f} per night (Dummy MAE {C.CURRENCY}{b['dummy']['mae_orig']:.0f}).",
        f"- Descriptive finding: listings above their peer median advertise on average {a.mean_available_nights:.0f} available nights vs {o.mean_available_nights:.0f} for at/below-median listings (association only, not causation).",
        "- Use: hosts should treat the predicted segment and fair price as a benchmark against comparable listings, then check their own demand; the system does not guarantee bookings or revenue.",
    ]
    txt = "\n".join(lines); (C.ART / "recommendation.md").write_text(txt, encoding="utf-8"); log(txt); return txt
