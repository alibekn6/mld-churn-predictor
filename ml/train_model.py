"""Offline export only. Run with the original UCI Customer Churn.csv path."""
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import SVC

from .preprocessing import BINARY, FIELDS, features, scale


def export(csv):
    data = pd.read_csv(csv)
    data.columns = data.columns.str.strip().str.replace(r"\s+", " ", regex=True)
    unique = features(data).assign(Churn=data["Churn"]).drop_duplicates()
    train, test = train_test_split(unique, stratify=unique.Churn, test_size=.2, random_state=42)
    x = train.drop(columns="Churn")
    scaler = StandardScaler().fit(x.drop(columns=BINARY))
    svm = SVC(C=100, kernel="rbf").fit(scale(x, scaler), train.Churn)
    model = Pipeline([
        ("features", FunctionTransformer(features)),
        ("standardize", FunctionTransformer(scale, kw_args={"scaler": scaler})),
        ("svm", svm),
    ])
    predictions = model.predict(data.loc[test.index, FIELDS])
    matrix = confusion_matrix(test.Churn, predictions)
    print(matrix)
    if matrix.tolist() != [[468, 13], [13, 76]]:
        raise ValueError("Results differ from Week 4. Check dataset and versions.")
    joblib.dump(model, Path(__file__).with_name("model.joblib"), compress=3)


if __name__ == "__main__":
    export(sys.argv[1])
