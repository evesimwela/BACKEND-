import json
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db
from models.prediction import Prediction
from services.ml_service import predict
from services.recommendation_service import generate_recommendations

predict_bp = Blueprint('predict', __name__)


@predict_bp.route('/', methods=['POST'])
@jwt_required()
def make_prediction():
    user_id = int(get_jwt_identity())
    data = request.get_json()

    required_fields = [
        'age', 'gender', 'bmi', 'smoking_status', 'family_history',
        'allergies', 'air_pollution_level', 'physical_activity_level',
        'occupation_type', 'comorbidities', 'residence',
        'history_of_allergies', 'wheezing', 'shortness_of_breath',
        'chest_tightness', 'chronic_cough', 'night_symptoms',
        'symptoms_triggered_by_exercise', 'symptoms_triggered_by_dust',
        'respiratory_rate'
    ]

    missing = [f for f in required_fields if f not in data]
    if missing:
        return jsonify({'error': f'Missing fields: {", ".join(missing)}'}), 400

    result = predict(data)
    recommendations = generate_recommendations(data, result['prediction_result'], result['symptom_count'])

    prediction = Prediction(
        user_id=user_id,
        age=int(data['age']),
        gender=data['gender'],
        bmi=float(data['bmi']),
        residence=data['residence'],
        smoking_status=data['smoking_status'],
        physical_activity_level=data['physical_activity_level'],
        occupation_type=data['occupation_type'],
        air_pollution_level=data['air_pollution_level'],
        family_history=1 if data['family_history'] == 'Yes' else 0,
        allergies=data['allergies'],
        comorbidities=data['comorbidities'],
        history_of_allergies=int(data['history_of_allergies']),
        wheezing=int(data['wheezing']),
        shortness_of_breath=int(data['shortness_of_breath']),
        chest_tightness=int(data['chest_tightness']),
        chronic_cough=int(data['chronic_cough']),
        night_symptoms=int(data['night_symptoms']),
        symptoms_triggered_by_exercise=int(data['symptoms_triggered_by_exercise']),
        symptoms_triggered_by_dust=int(data['symptoms_triggered_by_dust']),
        respiratory_rate=int(data['respiratory_rate']),
        prediction_result=result['prediction_result'],
        prediction_probability=result['prediction_probability'],
        risk_score=result['risk_score'],
        symptom_count=result['symptom_count'],
        recommendations=json.dumps(recommendations),
    )

    db.session.add(prediction)
    db.session.commit()

    return jsonify({
        'prediction': prediction.to_dict(),
    }), 201


@predict_bp.route('/history', methods=['GET'])
@jwt_required()
def history():
    user_id = int(get_jwt_identity())
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    paginated = Prediction.query.filter_by(user_id=user_id) \
        .order_by(Prediction.created_at.desc()) \
        .paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'predictions': [p.to_dict() for p in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': paginated.page,
    }), 200


@predict_bp.route('/<int:prediction_id>', methods=['GET'])
@jwt_required()
def get_prediction(prediction_id):
    user_id = int(get_jwt_identity())
    prediction = Prediction.query.get(prediction_id)

    if not prediction:
        return jsonify({'error': 'Prediction not found'}), 404

    if prediction.user_id != user_id:
        user = __import__('models.user', fromlist=['User']).User.query.get(user_id)
        if not user or user.role != 'admin':
            return jsonify({'error': 'Access denied'}), 403

    return jsonify({'prediction': prediction.to_dict()}), 200
