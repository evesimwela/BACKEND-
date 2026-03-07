import json
from datetime import datetime
from . import db


class Prediction(db.Model):
    __tablename__ = 'predictions'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Personal info
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    bmi = db.Column(db.Float)
    residence = db.Column(db.String(20))

    # Lifestyle
    smoking_status = db.Column(db.String(20))
    physical_activity_level = db.Column(db.String(20))
    occupation_type = db.Column(db.String(50))
    air_pollution_level = db.Column(db.String(20))

    # Medical history
    family_history = db.Column(db.Integer)
    allergies = db.Column(db.String(20))
    comorbidities = db.Column(db.String(50))
    history_of_allergies = db.Column(db.Integer)

    # Symptoms
    wheezing = db.Column(db.Integer)
    shortness_of_breath = db.Column(db.Integer)
    chest_tightness = db.Column(db.Integer)
    chronic_cough = db.Column(db.Integer)
    night_symptoms = db.Column(db.Integer)
    symptoms_triggered_by_exercise = db.Column(db.Integer)
    symptoms_triggered_by_dust = db.Column(db.Integer)
    respiratory_rate = db.Column(db.Integer)

    # Results
    prediction_result = db.Column(db.Integer)
    prediction_probability = db.Column(db.Float)
    risk_score = db.Column(db.Float)
    symptom_count = db.Column(db.Integer)
    recommendations = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'age': self.age,
            'gender': self.gender,
            'bmi': self.bmi,
            'residence': self.residence,
            'smoking_status': self.smoking_status,
            'physical_activity_level': self.physical_activity_level,
            'occupation_type': self.occupation_type,
            'air_pollution_level': self.air_pollution_level,
            'family_history': self.family_history,
            'allergies': self.allergies,
            'comorbidities': self.comorbidities,
            'history_of_allergies': self.history_of_allergies,
            'wheezing': self.wheezing,
            'shortness_of_breath': self.shortness_of_breath,
            'chest_tightness': self.chest_tightness,
            'chronic_cough': self.chronic_cough,
            'night_symptoms': self.night_symptoms,
            'symptoms_triggered_by_exercise': self.symptoms_triggered_by_exercise,
            'symptoms_triggered_by_dust': self.symptoms_triggered_by_dust,
            'respiratory_rate': self.respiratory_rate,
            'prediction_result': self.prediction_result,
            'prediction_probability': self.prediction_probability,
            'risk_score': self.risk_score,
            'symptom_count': self.symptom_count,
            'recommendations': json.loads(self.recommendations) if self.recommendations else [],
            'created_at': self.created_at.isoformat(),
        }
