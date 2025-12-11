import numpy as np
import pandas as pd
import pickle

from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

# Optionnel : XGBoost si dispo
try:
    from xgboost import XGBClassifier
    HAS_XGB = True
except Exception:
    HAS_XGB = False

# ----------------------
# 1) Load & clean dataset
# ----------------------
data = pd.read_csv('smoking_driking_dataset_Ver01.csv')
data_df = data.copy()
data_df.drop_duplicates(inplace=True)

# ----------------------
# 2) Encode categorical variables
# ----------------------
encoder = LabelEncoder()
data_df['sex'] = encoder.fit_transform(data_df['sex'])
data_df['DRK_YN'] = encoder.fit_transform(data_df['DRK_YN'])

# ----------------------
# 3) Split X and y
# ----------------------
y = data_df['DRK_YN']
X = data_df.drop(["DRK_YN"], axis=1)

# ----------------------
# 4) Normalize / Scale
# ----------------------
scaler = StandardScaler()
scaled_data = scaler.fit_transform(X)

# ----------------------
# 5) PCA
# ----------------------
pca = PCA(n_components=None, random_state=42)
pca.fit(scaled_data)
explained_variance = pca.explained_variance_ratio_
cumulative_variance = np.cumsum(explained_variance)
# keep components that explain at least 40%
n_components = np.argmax(cumulative_variance >= 0.40) + 1
reduced_data = pca.transform(scaled_data)[:, :n_components]

# ----------------------
# 6) Train/Test split
# ----------------------
X_train, X_test, y_train, y_test = train_test_split(
    reduced_data, y, test_size=0.2, random_state=42, stratify=y
)

# ----------------------
# 7) Define candidate models
# ----------------------
models = {
    "RandomForest": RandomForestClassifier(
        n_estimators=200, max_depth=None, criterion="entropy", random_state=42, n_jobs=-1
    ),
    "GradientBoosting": GradientBoostingClassifier(random_state=42),
    "ExtraTrees": ExtraTreesClassifier(
        n_estimators=300, max_depth=None, random_state=42, n_jobs=-1
    ),
    "LogisticRegression": LogisticRegression(
        max_iter=500, n_jobs=-1
    ),
}
if HAS_XGB:
    models["XGBoost"] = XGBClassifier(
        n_estimators=400,
        learning_rate=0.05,
        max_depth=6,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        tree_method="hist"
    )

# ----------------------
# 8) Cross-val & fit on train, keep best
# ----------------------
best_name, best_model, best_cv = None, None, -1
for name, clf in models.items():
    cv_scores = cross_val_score(clf, X_train, y_train, cv=3, n_jobs=-1)
    cv_mean = cv_scores.mean()
    print(f"{name} CV-accuracy (3-fold): {cv_mean:.4f}")
    clf.fit(X_train, y_train)
    acc = accuracy_score(y_test, clf.predict(X_test))
    print(f"{name} hold-out accuracy: {acc:.4f}")
    if cv_mean > best_cv:
        best_cv = cv_mean
        best_name = name
        best_model = clf

print(f"\nSelected model: {best_name} (CV={best_cv:.4f})")

# ----------------------
# 9) Save best model + preprocessing artifacts

