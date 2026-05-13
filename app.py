from flask import Flask, request, render_template
import pandas as pd
import datetime
import warnings
import numpy as np
import tensorflow as tf
import joblib
import json
import os

# Suppress TensorFlow warnings and info messages
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # Suppress TensorFlow logging
tf.get_logger().setLevel('ERROR')  # Only show errors
warnings.filterwarnings('ignore')  # Suppress other warnings

app = Flask(__name__)

import h5py
import json

app = Flask(__name__)

# Create a custom Dense layer that accepts quantization_config
class CustomDense(tf.keras.layers.Dense):
    def __init__(self, *args, quantization_config=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.quantization_config = quantization_config

# Define the R2Score custom metric for loading the model
class R2Score(tf.keras.metrics.Metric):
    def __init__(self, name='R2Score', **kwargs):
        super().__init__(name=name, **kwargs)
        self.ss_res = self.add_weight(name='ss_res', initializer='zeros')
        self.ss_tot = self.add_weight(name='ss_tot', initializer='zeros')
        self.count = self.add_weight(name='count', initializer='zeros')
        self.y_true_mean = self.add_weight(name='y_true_mean', initializer='zeros')

    @tf.function
    def update_state(self, y_true, y_pred, sample_weight=None):
        y_true = tf.cast(y_true, dtype=tf.float32)
        y_pred = tf.cast(y_pred, dtype=tf.float32)

        tf.cond(
            tf.equal(self.count, 0),
            lambda: self.y_true_mean.assign(tf.reduce_mean(y_true)),
            lambda: tf.identity(self.y_true_mean)
        )

        current_ss_res = tf.reduce_sum(tf.square(y_true - y_pred))
        current_ss_tot = tf.reduce_sum(tf.square(y_true - self.y_true_mean))

        self.ss_res.assign_add(current_ss_res)
        self.ss_tot.assign_add(current_ss_tot)
        self.count.assign_add(tf.cast(tf.shape(y_true)[0], dtype=tf.float32))

    @tf.function
    def result(self):
        return tf.cond(
            tf.equal(self.ss_tot, 0.0),
            lambda: tf.constant(0.0, dtype=tf.float32),
            lambda: 1.0 - (self.ss_res / self.ss_tot)
        )

    def reset_state(self):
        self.ss_res.assign(0.0)
        self.ss_tot.assign(0.0)
        self.y_true_mean.assign(0.0)

# Load the trained model and scaler
try:
    model_1 = tf.keras.models.load_model('model_1.h5', custom_objects={'R2Score': R2Score, 'Dense': CustomDense})
except Exception as e:
    print(f"Error loading model: {e}")
    raise
scaler = joblib.load('scaler.pkl')

# Load feature_columns
with open('feature_columns.json', 'r') as f:
    feature_columns = json.load(f)

# Load transmission_map
with open('transmission_map.json', 'r') as f:
    transmission_map = json.load(f)

# Load mean_price_per_cc
with open('mean_price_per_cc.txt', 'r') as f:
    mean_price_per_cc = float(f.read())

# You also need the `predict_new_car_price_ann` function copied from your notebook
# Place it here, ensuring it uses the globally loaded `model_1`, `scaler`, `feature_columns`, `mean_price_per_cc`, `transmission_map`
# For brevity, I'm not including the full function here again, but you would copy it from cell `646bf724`
def predict_new_car_price_ann(new_car_details):
    # This function's content should be copied directly from cell `646bf724`
    # Ensure it uses the globally loaded `model_1`, `scaler`, `feature_columns`, `mean_price_per_cc`, `transmission_map`
    # ... (full function code here) ...
    # 1. Convert input to DataFrame
    input_df = pd.DataFrame([new_car_details])

    # 2. Apply initial standardization (lowercase, strip) as done in preprocessing
    for col in ['Brand', 'Body Type', 'Transmission Type', 'Condition', 'Assembly']:
        if col in input_df.columns and input_df[col].dtype == 'object':
            input_df[col] = input_df[col].str.lower().str.strip()

    # Replicate specific replacements (as done in f1e419ce)
    input_df['Body Type'] = input_df['Body Type'].replace({
        'mini van': 'minivan', 'micro van': 'microvan', 'suv ': 'suv',
        'double cabin pickup': 'double cabin', 'single cabin pickup': 'single cabin',
        'compact suv': 'suv', 'mini crossover suv': 'crossover', 'crossover suv': 'crossover',
        '4 door dual cab pickup': 'double cabin'
    })
    input_df['Transmission Type'] = input_df['Transmission Type'].replace({
        '7 speed sport cvt': 'cvt', 'm-cvt': 'cvt', 'll-cvt': 'cvt', 'e-cvt': 'cvt',
        'semi-automatic': 'automatic'  # As done in 5gInOb6qYi9s
    })
    input_df['Brand'] = input_df['Brand'].replace('mercedes-benz', 'mercedes benz')
    input_df['Brand'] = input_df['Brand'].replace('poton', 'proton')

    # 3. Apply binary encoding ('Condition', 'Assembly')
    input_df['Condition'] = input_df['Condition'].map({'used': 0, 'new': 1})
    input_df['Assembly'] = input_df['Assembly'].map({'local': 0, 'imported': 1})

    # 4. Apply ordinal encoding ('Transmission Type')
    input_df['Transmission Type'] = input_df['Transmission Type'].map(transmission_map)

    # 5. Feature Engineering: car_age
    current_year_val = datetime.datetime.now().year
    input_df['car_age'] = current_year_val - input_df['Year of Release']
    input_df.drop('Year of Release', axis=1, inplace=True)

    # 6. Feature Engineering: engine_type, car_size, price_per_cc
    def engine_category(cc):
        if cc < 1000: return 0  # small
        elif cc < 1800: return 1  # medium
        else: return 2  # large
    input_df['engine_type'] = input_df['Engine Capacity'].apply(engine_category)

    input_df['price_per_cc'] = mean_price_per_cc

    input_df.drop('Engine Capacity', axis=1, inplace=True)

    def car_size(seats):
        if seats <= 5: return 0  # small car
        else: return 1  # large car
    input_df['car_size'] = input_df['Seating Capacity'].apply(car_size)
    input_df.drop('Seating Capacity', axis=1, inplace=True)

    # 7. One-Hot Encoding for remaining categorical columns ('Brand', 'Body Type', 'EngineType')
    engine_type_dummies = pd.get_dummies(input_df['EngineType'], prefix='EngineType')
    input_df = pd.concat([input_df, engine_type_dummies], axis=1)
    input_df.drop('EngineType', axis=1, inplace=True)

    input_df = pd.get_dummies(input_df, columns=['Brand', 'Body Type'], drop_first=False)

    for col_prefix in ['EngineType_', 'Brand_', 'Body Type_']:
        for col in input_df.columns:
            if col.startswith(col_prefix) and input_df[col].dtype == 'bool':
                input_df[col] = input_df[col].astype(int)

    # 8. Align columns with training data
    processed_input = input_df.reindex(columns=feature_columns, fill_value=0)

    # 9. Standardize numerical features using the *fitted* scaler
    numerical_cols_for_scaling = ['No. of Doors', 'car_age', 'price_per_cc']
    processed_input[numerical_cols_for_scaling] = scaler.transform(processed_input[numerical_cols_for_scaling])

    input_data_tensor = tf.convert_to_tensor(processed_input[feature_columns].values, dtype=tf.float32)

    # 10. Predict using the best ANN model (model_1)
    predicted_price = model_1.predict(input_data_tensor)
    return predicted_price[0][0]

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    if request.method == 'POST':
        try:
            user_input_ann = {
                'Brand': request.form['Brand'],
                'Year of Release': int(request.form['Year_of_Release']),
                'EngineType': request.form['EngineType'],
                'Engine Capacity': int(request.form['Engine_Capacity']),
                'Body Type': request.form['Body_Type'],
                'No. of Doors': int(request.form['No_of_Doors']),
                'Seating Capacity': int(request.form['Seating_Capacity']),
                'Transmission Type': request.form['Transmission_Type'],
                'Condition': request.form['Condition'],
                'Assembly': request.form['Assembly']
            }

            predicted_price_ann = predict_new_car_price_ann(user_input_ann)
            return render_template('result.html', prediction_text=f'Predicted price for the entered car: {predicted_price_ann:.2f} lacs')
        except Exception as e:
            return render_template('result.html', prediction_text=f'An error occurred: {e}. Please check your inputs.')

if __name__ == '__main__':
    app.run(debug=True, port=5000)