from flask import Flask
from flask_cors import CORS
import os
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask import Flask, jsonify, request


# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()


def create_app(config=None):
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 6 * 1024 * 1024
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
        'SQLALCHEMY_DATABASE_URI'
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("SQLALCHEMY_DATABASE_URI")

    if config:
        app.config.update(config)

    # Initialize app with SQLAlchemy db and Migrate
    db.init_app(app)
    migrate.init_app(app, db)

    from app.board import Board
    from app.card import Card

    # Register Blueprints
    from app.images import images_bp
    app.register_blueprint(images_bp, url_prefix='/api')

    from app.board_routes import bp as boards_bp
    from app.card_routes import bp as cards_bp

    app.register_blueprint(boards_bp)
    app.register_blueprint(cards_bp)

    CORS(app)
    @app.errorhandler(413)
    def request_entity_too_large(error):
        return jsonify({
            'error': 'Request is too large. Maximum upload size is 5 MB.'
        }), 413

    return app
