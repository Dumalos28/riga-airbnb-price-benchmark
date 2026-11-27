"""Figures for the paper and the notebook (matplotlib only)."""
import matplotlib
import numpy as np, pandas as pd
import config as C

def make_all(res, show=False):
    import matplotlib.pyplot as plt
    out = C.ART / "figures"; out.mkdir(exist_ok=True); m = res["metrics"]; paths = []
    # 1 confusion matrix of the winner
    cm = np.array(m["clf"]["confusion_matrix_winner"]); fig, ax = plt.subplots(figsize=(4.6, 3.8))
    ax.imshow(cm, cmap="Blues"); ax.set_xticks([0, 1], ["At/below", "Above"]); ax.set_yticks([0, 1], ["At/below", "Above"])
    for i in range(2):
        for j in range(2): ax.text(j, i, f"{cm[i, j]}", ha="center", va="center", fontsize=14, color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set_xlabel("Predicted segment"); ax.set_ylabel("Actual segment"); ax.set_title(f"Confusion matrix - {m['clf']['best']}\n(held-out test, threshold {m['clf']['threshold']:.2f})", fontsize=10)
    fig.tight_layout(); p = out / "fig_confusion_matrix.png"; fig.savefig(p, dpi=170); paths.append(p); plt.show() if show else plt.close(fig)
    # 2 threshold trade-off
    th = res["clf"]["curve"]; fig, ax = plt.subplots(figsize=(6, 3.8))
    for c, col in [("precision", "#1d6fa5"), ("recall", "#e76f51"), ("balanced_accuracy", "#2a9d8f")]: ax.plot(th.threshold, th[c], label=c.replace("_", " "), color=col)
    ax.axvline(m["clf"]["threshold"], ls="--", color="gray"); ax.set_xlabel("Decision threshold"); ax.set_ylabel("Score (training out-of-fold)")
    ax.set_title("Threshold trade-off (chosen on training data only)", fontsize=10); ax.legend(); fig.tight_layout()
    p = out / "fig_threshold_tradeoff.png"; fig.savefig(p, dpi=170); paths.append(p); plt.show() if show else plt.close(fig)
    # 3 classification model comparison
    ct = res["clf"]["table"]; fig, ax = plt.subplots(figsize=(7, 3.8)); x = np.arange(len(ct)); w = .38
    ax.bar(x - w / 2, ct.bal_acc, w, label="balanced accuracy", color="#1d6fa5"); ax.bar(x + w / 2, ct.f1, w, label="F1", color="#2a9d8f")
    ax.set_xticks(x, ct.model, rotation=25, ha="right"); ax.set_ylim(0, 1); ax.set_title("Held-out classification comparison", fontsize=10); ax.legend(); fig.tight_layout()
    p = out / "fig_model_comparison.png"; fig.savefig(p, dpi=170); paths.append(p); plt.show() if show else plt.close(fig)
    # 4 feature importance
    imp = res["importance"]
    if len(imp):
        fig, ax = plt.subplots(figsize=(6.4, 4.4)); d = imp.iloc[::-1]; ax.barh(d.feature.str.replace("cat__", "").str.replace("num__", ""), d.importance, color="#1d6fa5")
        ax.set_title(f"Top features ({imp.model.iloc[0]})", fontsize=10); fig.tight_layout()
        p = out / "fig_feature_importance.png"; fig.savefig(p, dpi=170); paths.append(p); plt.show() if show else plt.close(fig)
    return paths
