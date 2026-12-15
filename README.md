# Customer churn predictor

Team MLD · Introduction to Machine Learning · Project 17

This Streamlit app predicts whether a telecom customer will leave. Choose **Customer A** or **Customer B**, edit the profile and click **Predict churn**. The examples are held-out records: A is predicted to stay, B to leave. Predictions are classes, not probabilities.

## Run locally

Use Python 3.13. From the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Streamlit Community Cloud select `main`, `app.py`, Python 3.13 and public access. Neither a dataset nor credentials are needed at runtime.

## Project structure

| Path | Purpose |
| --- | --- |
| [`app.py`](app.py) | Streamlit entry point, input validation and inference |
| [`ml/`](ml/) | Saved SVM pipeline, preprocessing and offline training |
| [`ui/`](ui/) | HTML, CSS, JavaScript and local fonts |
| [`.streamlit/`](.streamlit/) | Theme and runtime settings |
| [`requirements.txt`](requirements.txt) | Pinned Python dependencies |

## How it works

The component in `ui/` sends the 12 fields to `app.py` for validation and inference. `st.cache_resource` loads the saved `ml/model.joblib` once per server process. Customer inputs are held in session state.

The [UCI Iranian Churn dataset](https://archive.ics.uci.edu/dataset/563/iranian+churn+dataset) has 3,150 records. We removed 300 duplicates before a stratified 80/20 split (seed 42). We dropped Age Group, encoded status and tariff, added a zero-usage indicator and average call duration, and standardized only nonbinary features using training statistics. The model is an RBF SVM with C = 100, selected by mean 5-fold training F1 (0.860).

Test set: 468 true negatives, 13 false positives, 13 false negatives and 76 true positives. Accuracy 95.4%, churn F1 0.854. These results are specific to this dataset.

Optional offline rebuild using the original CSV:

```sh
python -m ml.train_model "/path/to/Customer Churn.csv"
```

Space Grotesk is distributed under the [SIL Open Font License](ui/fonts/OFL.txt).
