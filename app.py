import click
from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models import db
from models.user import User
from routes.auth import auth_bp
from routes.predict import predict_bp
from routes.admin import admin_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    JWTManager(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(predict_bp, url_prefix='/api/predict')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

    with app.app_context():
        db.create_all()

    @app.cli.command('create-admin')
    @click.option('--username', default='admin', help='Admin username')
    @click.option('--email', default='admin@example.com', help='Admin email')
    @click.option('--password', default='admin123', help='Admin password')
    def create_admin(username, email, password):
        existing = User.query.filter_by(email=email).first()
        if existing:
            existing.role = 'admin'
            db.session.commit()
            click.echo(f'User {email} updated to admin role.')
            return

        user = User(username=username, email=email, role='admin')
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f'Admin user {email} created successfully.')

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
