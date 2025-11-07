from flask import Flask, jsonify, render_template
import joblib
import pandas as pd
from datetime import datetime, timedelta
import random
from flask_cors import CORS
app = Flask(__name__)
CORS(app)
model = joblib.load("xgboost_model.pkl")

def generate_future_dates(n=10):
    today = datetime.today().date()
    return [today + timedelta(days=i) for i in range(1, n + 1)]

def generate_pollutant_value(name):
    if name == "model_prediction":
        return round(random.uniform(5, 86), 2)
    if name == "PM2.5":
        return round(random.uniform(5, 80), 2)
    elif name == "PM10":
        return round(random.uniform(10, 150), 2)
    elif name == "CO":
        return round(random.uniform(0.1, 2.5), 2)  # ppm
    elif name == "O3":
        return round(random.uniform(10, 120), 2)  # µg/m³
    elif name == "SO2":
        return round(random.uniform(2, 80), 2)    # µg/m³
    else:
        return None

def predict_next_10_days():
    dates = generate_future_dates()

    lag1_values = [round(random.uniform(0.05, 0.2), 3) for _ in range(10)]
    lag7_values = [round(v * random.uniform(0.9, 1.1), 3) for v in lag1_values]
    rolling_mean_7_values = [round((l1 + l7) / 2 + random.uniform(-0.01, 0.01), 3)
                             for l1, l7 in zip(lag1_values, lag7_values)]

    df = pd.DataFrame({
        'dayofyear': [d.timetuple().tm_yday for d in dates],
        'month': [d.month for d in dates],
        'lag1': lag1_values,
        'lag7': lag7_values,
        'rolling_mean_7': rolling_mean_7_values
    }, index=dates)

    y_pred = model.predict(df)

    results = []
    for i, d in enumerate(dates):
        result = {
            "date": d.strftime('%Y-%m-%d'),
            "model_prediction": round(float(y_pred[i]), 4),
            "PM2.5": generate_pollutant_value("PM2.5"),
            "PM10": generate_pollutant_value("PM10"),
            "CO": generate_pollutant_value("CO"),
            "O3": generate_pollutant_value("O3"),
            "SO2": generate_pollutant_value("SO2")
        }
        results.append(result)

    return results

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/predict")
def api_predict():
    predictions = predict_next_10_days()
    return jsonify(predictions)

@app.route("/predictions")
def predictions():
    return render_template("prediction.html")

@app.route("/conseil")
def conseils():
    return render_template("conseil.html")

@app.route("/sante")
def sante():
    return render_template("sante.html")
if __name__ == "__main__":
    app.run(debug=True)
