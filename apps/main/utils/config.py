import yaml
import os


with open("config/config.yml") as file:
    config = yaml.load(file, Loader=yaml.Loader)




class Config(object):
    _config = config


    @classmethod
    def get_property(cls, element, property_name):
        if element not in cls._config.keys():
            return None
        if property_name not in cls._config[element].keys():
            return None
        return cls._config[element][property_name]

class APIConfig:
    __element = "api"
    url : str = Config.get_property(__element, "url")
    userName : str = Config.get_property(__element, "userName")
    password : str = Config.get_property(__element, "password")

class DbConfig:
    __element = "db"
    host = Config.get_property(__element, "host")
    port = Config.get_property(__element, "port")
    database = Config.get_property(__element, "database")
    # user = Config.get_property(__element, "user")
    # password = Config.get_property(__element, "password")
    #local database user:
    # user = "postgres"
    #server database user:
    user = "didari"
    password = "Didari2162!!!"

class LoggerConfig:
    __element = "logger"
    file : str = Config.get_property(__element, "file")
    formatter : str = Config.get_property(__element, "formatter")

class RedisConfig:
    __element = "redis"
    host = Config.get_property(__element, "host")
    password : str = Config.get_property(__element, "password")
    port = Config.get_property(__element, "port")
    signalDb = Config.get_property(__element, "signalDb")
    dataDb = Config.get_property(__element, "dataDb")

class AppConfig:
    __element = "app"
    proxies = {} if not os.getenv("ENV") or os.getenv("ENV")=="development" else Config.get_property(__element, "proxies")

START_TIME = 90500
END_TIME = 153000
SIGNALS_VALIDATION_DATE = "20220101"
TRADING_DAYS="sat, sun, mon, tue, wed"
OPTION_PERIODIC_TIME= "9-13"
SECRET_KEY = "Fibo#!@(1123581321345589)"
API_URL = APIConfig.url
API_USERNAME = APIConfig.userName
API_PASSWORD = APIConfig.password