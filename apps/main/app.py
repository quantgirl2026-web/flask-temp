from flask import Flask
from flask_smorest import Api
from apps.main.utils.commands import init_commands
from apps.main.utils.extensions import migrate, jwt, ma, dailyScheduler, periodicScheduler
from apps.main.utils.db import db
from apps.main.utils.flask_config import FlaskConfig
from apps.optionstrategies.resources import *
from flask_apscheduler import APScheduler
from apscheduler.schedulers.background import BackgroundScheduler
from apps.main.services.options import KimyaDataFeed
from apps.main.services.futures import KimyaPortfolio
from apps.main.utils.logger import Logger
from apps.main.utils.extensions import periodicScheduler
from apps.main.utils.config import START_TIME, END_TIME, TRADING_DAYS
from apps.optionstrategies.tasks import GetPeriodicData,MarketRunDailyTasks
# from apps.market.models.intraDayData import IntraDayTradeDataModel,IntraDayOptionDataModel,IntraDayBestLimitsDataModel,IntraDayClientTypeDataModel,IntraDayLiveIndexDataModel,ShareDataModel
# from apps.market.tasks import GetPeriodicData,MarketRunDailyTasks


def create_app():
    app = Flask(__name__, template_folder='../../templates', static_folder='../../static')
    scheduler = APScheduler()
    scheduler.add_job(id='Get Periodic Data task', func=GetPeriodicData, trigger='cron',day_of_week='sat,sun,mon,tue,wed', hour='0-6',minute='*/6')
    # scheduler.add_job(id='Get Daily task',func=MarketRunDailyTasks, trigger = 'cron', day_of_week='sat,sun,mon,thu,wed', hour=15)
    
    scheduler.start()
    app.config.from_object(FlaskConfig())
    api = Api(app)
    configure_extensions(app)
    register_blueprints(api)
    configure_cli(app)
    return app

def create_test_app():
    app = Flask(__name__, template_folder='../../templates', static_folder='../../static')
    app.config.from_object(FlaskConfig())
    api = Api(app)
    configure_extensions(app, test=True)
    register_blueprints(api)
    configure_cli(app)
    return app


def configure_cli(app):
    init_commands(app)


def configure_extensions(app, test=False):
    """Configure flask extensions"""
    jwt.init_app(app)
    db.init_app(app)
    migrate.init_app(app, db)
    ma.init_app(app)
    app.json.sort_keys = False
    # print(FlaskConfig.__dict__)
    # print("____________________",FlaskConfig.RUNNER,"********************")
    # if not test and FlaskConfig.SCHEDULER and FlaskConfig.RUNNER != "GUNICORN":
    #     configure_scheduler(app)


def configure_scheduler(app):
    periodicScheduler.init_app(app)
    dailyScheduler.init_app(app)
    periodicScheduler.start()
    dailyScheduler.start()


def register_blueprints(api):
    """Register all blueprints for application"""
    # api.register_blueprint(instrumentsBp)
    # api.register_blueprint(intradayBp)
    # api.register_blueprint(historicaldataBp)
    api.register_blueprint(optionsBp)
    api.register_blueprint(futuresBp)