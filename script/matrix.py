"""Matrix operations: a risk score for each big seller."""
import numpy as np

from cleaning import big_sellers

# 1. Turn the table into a matrix: 210 sellers x 3 columns
data = big_sellers[["late_rate", "avg_scores", "sales"]]
X = data.to_numpy()

# 2. Put all columns on the same scale
Z = (X - X.mean(axis=0)) / X.std(axis=0)

# 3. Matrix x vector: one risk score per seller
weights = np.array([0.5, -0.3, 0.2])
risk = Z @ weights

result = data.copy()
result["risk_score"] = risk
print("Matrix shape:", X.shape)
print(result.sort_values("risk_score", ascending=False).head(10).round(2))

# 4. Transpose and multiply: the correlation matrix
correlation = Z.T @ Z / len(Z)
print(correlation.round(2))