import os
import joblib
import numpy as np
import pandas as pd

MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'asthma_prediction_model.pkl')
PIPELINE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'preprocessing_pipeline.pkl')

model = None
pipeline = None

# Exact categories the pipeline expects:
# Smoking_Status: ['Current Smoker', 'Ex-Smoker', 'Non-Smoker']
# Air_Pollution_Level: ['Low', 'Moderate', 'High']
# Physical_Activity_Level: ['Low', 'Moderate', 'High']
# BMI_Category: ['Underweight', 'Normal', 'Overweight', 'Obese']
# Age_Group: ['Child', 'Teenager', 'Young_Adult', 'Adult', 'Senior']
# Gender: ['Female', 'Male', 'Other']
# Family_History: ['No', 'Yes']
# Allergies: ['Dust', 'Food', 'Missing', 'Multiple', 'Pets', 'Pollen']
# Occupation_Type: ['Indoor', 'Mixed', 'Outdoor']
# Comorbidities: ['Both', 'Diabetes', 'Hypertension', 'Missing']
# Residence: ['Rural', 'Urban']


def load_model():
    global model, pipeline
    model = joblib.load(MODEL_PATH)
    pipeline = joblib.load(PIPELINE_PATH)


def compute_bmi_category(bmi):
    if bmi < 18.5:
        return 'Underweight'
    elif bmi < 25:
        return 'Normal'
    elif bmi < 30:
        return 'Overweight'
    else:
        return 'Obese'


def compute_age_group(age):
    if age <= 12:
        return 'Child'
    elif age <= 19:
        return 'Teenager'
    elif age <= 35:
        return 'Young_Adult'
    elif age <= 55:
        return 'Adult'
    else:
        return 'Senior'


def compute_symptom_count(data):
    symptom_fields = [
        'wheezing', 'shortness_of_breath', 'chest_tightness',
        'chronic_cough', 'night_symptoms',
        'symptoms_triggered_by_exercise', 'symptoms_triggered_by_dust'
    ]
    return sum(int(data.get(f, 0)) for f in symptom_fields)


def compute_risk_score(data):
    smoking_map = {'Non-Smoker': 0, 'Ex-Smoker': 1, 'Current Smoker': 2}
    allergies_map = {'Missing': 0, 'Dust': 1, 'Food': 1, 'Pollen': 1, 'Pets': 1, 'Multiple': 2}
    pollution_map = {'Low': 0, 'Moderate': 1, 'High': 2}

    smoking = data.get('smoking_status', 'Non-Smoker')
    allergies = data.get('allergies', 'Missing')
    pollution = data.get('air_pollution_level', 'Low')
    family = 1 if data.get('family_history', 'No') == 'Yes' else 0

    score = (
        smoking_map.get(smoking, 0)
        + family * 2
        + allergies_map.get(allergies, 0)
        + pollution_map.get(pollution, 0)
    )
    return score


def predict(data):
    if model is None:
        load_model()

    # Compute engineered features
    symptom_count = compute_symptom_count(data)
    risk_score = compute_risk_score(data)
    bmi_category = compute_bmi_category(float(data.get('bmi', 25)))
    age_group = compute_age_group(int(data.get('age', 30)))

    # Build DataFrame with exact column names and values the pipeline expects
    input_data = {
        'Age': int(data.get('age', 30)),
        'Gender': data.get('gender', 'Male'),
        'BMI': float(data.get('bmi', 25)),
        'Smoking_Status': data.get('smoking_status', 'Non-Smoker'),
        'Family_History': data.get('family_history', 'No'),
        'Allergies': data.get('allergies', 'Missing'),
        'Air_Pollution_Level': data.get('air_pollution_level', 'Low'),
        'Physical_Activity_Level': data.get('physical_activity_level', 'Moderate'),
        'Occupation_Type': data.get('occupation_type', 'Indoor'),
        'Comorbidities': data.get('comorbidities', 'Missing'),
        'Residence': data.get('residence', 'Urban'),
        'History_of_Allergies': int(data.get('history_of_allergies', 0)),
        'Wheezing': int(data.get('wheezing', 0)),
        'Shortness_of_Breath': int(data.get('shortness_of_breath', 0)),
        'Chest_Tightness': int(data.get('chest_tightness', 0)),
        'Chronic_Cough': int(data.get('chronic_cough', 0)),
        'Night_Symptoms': int(data.get('night_symptoms', 0)),
        'Symptoms_Triggered_by_Exercise': int(data.get('symptoms_triggered_by_exercise', 0)),
        'Symptoms_Triggered_by_Dust': int(data.get('symptoms_triggered_by_dust', 0)),
        'Respiratory_Rate': int(data.get('respiratory_rate', 20)),
        'BMI_Category': bmi_category,
        'Age_Group': age_group,
        'Symptom_Count': symptom_count,
        'Risk_Score': risk_score,
    }

    df = pd.DataFrame([input_data])

    # Transform and predict
    X_transformed = pipeline.transform(df)
    prediction_result = int(model.predict(X_transformed)[0])
    prediction_probability = float(model.predict_proba(X_transformed)[0][1])

    return {
        'prediction_result': prediction_result,
        'prediction_probability': round(prediction_probability, 4),
        'risk_score': risk_score,
        'symptom_count': symptom_count,
    }
