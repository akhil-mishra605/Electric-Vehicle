import os
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib

DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "ev_data.csv")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")

def load_data(path=DATA_PATH):
    # Basic loader. Assumes CSV with columns like:
    # 'speed_kmph', 'temperature_c', 'elevation_gain_m', 'payload_kg', 'battery_health_pct', 'hvac_on', 'range_km'
    df = pd.read_csv(path)
    return df

def preprocess(df):
    # Keep a set of expected features and fill missing values
    features = ['speed_kmph','temperature_c','elevation_gain_m','payload_kg','battery_health_pct','hvac_on']
    for f in features:
        if f not in df.columns:
            df[f] = 0
    X = df[features].fillna(0)
    y = df['range_km'] if 'range_km' in df.columns else None
    return X, y

def train():
    df = load_data()
    X, y = preprocess(df)
    if y is None:
        raise ValueError("No target column 'range_km' found in dataset. Please provide it.")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    print("MAE:", mean_absolute_error(y_test, preds))
    print("RMSE:", mean_squared_error(y_test, preds, squared=False))
    print("R2:", r2_score(y_test, preds))
    joblib.dump(model, MODEL_PATH)
    print("Saved model to", MODEL_PATH)

if __name__ == '__main__':
    train()
