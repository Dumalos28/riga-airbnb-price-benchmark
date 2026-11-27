# Recommendation - Riga, Latvia (25 September 2026)
- Price-segment classifier: **Gradient Boosting** (threshold 0.42, tuned for balanced accuracy on training out-of-fold data). On the held-out test set: balanced accuracy 0.659, precision 0.634, recall 0.747, F1 0.686, ROC-AUC 0.748. Dummy balanced accuracy 0.500; Logistic Regression baseline: balanced accuracy 0.603, F1 0.578.
- Available-nights regression: **Random Forest**: R2 0.245, MAE 76.3 nights, RMSE 98.7 (Linear baseline R2 0.019; Dummy R2 -0.004).
- Fair-price model (BU-driven): **Gradient Boosting**: R2 0.554 on log price, MAE $22 per night (Dummy MAE $36).
- Descriptive finding: listings above their peer median advertise on average 224 available nights vs 223 for at/below-median listings (association only, not causation).
- Use: hosts should treat the predicted segment and fair price as a benchmark against comparable listings, then check their own demand; the system does not guarantee bookings or revenue.