from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func
from models import db
from models.user import User
from models.prediction import Prediction
from utils.decorators import admin_required

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
@admin_required
def stats():
    total_users = User.query.count()
    total_predictions = Prediction.query.count()

    high_risk = Prediction.query.filter(Prediction.prediction_probability >= 0.7).count()
    medium_risk = Prediction.query.filter(
        Prediction.prediction_probability >= 0.4,
        Prediction.prediction_probability < 0.7
    ).count()
    low_risk = Prediction.query.filter(Prediction.prediction_probability < 0.4).count()

    predictions_per_day = db.session.query(
        func.date(Prediction.created_at).label('date'),
        func.count(Prediction.id).label('count')
    ).group_by(func.date(Prediction.created_at)) \
     .order_by(func.date(Prediction.created_at).desc()) \
     .limit(30).all()

    return jsonify({
        'total_users': total_users,
        'total_predictions': total_predictions,
        'risk_distribution': {
            'high': high_risk,
            'medium': medium_risk,
            'low': low_risk,
        },
        'predictions_per_day': [
            {'date': str(row.date), 'count': row.count}
            for row in reversed(predictions_per_day)
        ],
    }), 200


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def get_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    paginated = User.query.order_by(User.created_at.desc()) \
        .paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'users': [u.to_dict() for u in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': paginated.page,
    }), 200


@admin_bp.route('/users/<int:user_id>/role', methods=['PUT'])
@jwt_required()
@admin_required
def update_user_role(user_id):
    data = request.get_json()
    role = data.get('role')

    if role not in ('user', 'admin'):
        return jsonify({'error': 'Role must be "user" or "admin"'}), 400

    current_user_id = int(get_jwt_identity())
    if user_id == current_user_id:
        return jsonify({'error': 'You cannot change your own role'}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404

    user.role = role
    db.session.commit()
    return jsonify({'user': user.to_dict()}), 200


@admin_bp.route('/predictions', methods=['GET'])
@jwt_required()
@admin_required
def get_all_predictions():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    paginated = Prediction.query.order_by(Prediction.created_at.desc()) \
        .paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'predictions': [p.to_dict() for p in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': paginated.page,
    }), 200
