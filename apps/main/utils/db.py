from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import engine, create_engine
from apps.main.utils.config import DbConfig
from apps.main.utils.logger import Logger

SQLALCHEMY_DATABASE_URI = engine.URL.create(
    "postgresql",
    username=DbConfig.user,
    password=DbConfig.password,
    host=DbConfig.host,
    port=DbConfig.port,
    database=DbConfig.database
    )

db : SQLAlchemy = SQLAlchemy()
engine = create_engine(SQLALCHEMY_DATABASE_URI, client_encoding="utf8", pool_pre_ping=True)
modelsLogger = Logger.getLogger("Models")