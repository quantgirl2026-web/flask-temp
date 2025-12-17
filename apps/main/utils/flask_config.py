import os
from flask import Flask
from apps.main.utils.db import db, SQLALCHEMY_DATABASE_URI
from apps.main.utils.config import SECRET_KEY


class FlaskConfig:
	ENV = os.getenv("ENV")
	DEBUG = ENV == "development"
	SCHEDULER = False if os.getenv("SCHEDULER") == '0' else True
	SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI
	SQLALCHEMY_TRACK_MODIFICATIONS = False
	PROPAGATE_EXCEPTIONS = True
	API_TITLE = "Prisma Options REST API"
	API_VERSION = "v1"
	OPENAPI_VERSION = "3.0.3"
	SECRET_KEY = SECRET_KEY
	SESSION_TYPE = 'sqlalchemy'
	SCHEDULER_TIMEZONE = "Asia/Tehran"
	RUNNER = os.environ.get("RUNNER") or "werkzeug"

	OPENAPI_VERSION = "3.0.3"
	OPENAPI_URL_PREFIX = "/"
	OPENAPI_SWAGGER_UI_PATH = "/docs"
	OPENAPI_SWAGGER_UI_URL = "./static/"


def create_app():
	app = Flask(__name__)
	app.config["SQLALCHEMY_DATABASE_URI"] = SQLALCHEMY_DATABASE_URI
	app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
	app.config["PROPAGATE_EXCEPTIONS"] = True
	app.config["SECRET_KEY"] = SECRET_KEY
	db.init_app(app)
	runner = os.environ.get("RUNNER")
	print(f"server run on {runner} as ")
	return app
