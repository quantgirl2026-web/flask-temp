from flask_apscheduler import APScheduler
from flask_jwt_extended import JWTManager
from flask_marshmallow import Marshmallow
from flask_migrate import Migrate


ma = Marshmallow()
migrate = Migrate()
jwt = JWTManager()
dailyScheduler = APScheduler()
periodicScheduler = APScheduler()