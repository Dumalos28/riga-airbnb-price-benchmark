"""Deployment safety net: if the saved model cannot be loaded on the server (different library versions), rebuild it ONCE from the small
training table shipped with the app (artifacts/training_matrix.csv). Normal runs never retrain."""
import pandas as pd
import config as C

def find_matrix():
    for p in (C.ART / "training_matrix.csv", C.PROC / "training_matrix.csv", C.PROC / "training_matrix.parquet"):
        if p.exists(): return p
    return None

def rebuild(log=print):
    from src import prep, modeling
    p = find_matrix()
    if p is None:
        raise FileNotFoundError("No training_matrix found to rebuild the models from.")
    M = pd.read_csv(p) if p.suffix == ".csv" else pd.read_parquet(p)
    train, test, pt, info = prep.split_and_label(M, log)
    return modeling.train_all(train, test, pt, log=log)
