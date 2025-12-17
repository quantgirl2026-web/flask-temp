import os
import logging
import sys
from logging.handlers import TimedRotatingFileHandler
from apps.main.utils.config import LoggerConfig


class Logger:
    LOG_FILE = LoggerConfig.file
    if not os.path.exists(os.path.dirname(LOG_FILE)):
        os.makedirs(os.path.dirname(LOG_FILE))
    formatter = logging.Formatter(LoggerConfig.formatter)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    file_handler = TimedRotatingFileHandler(LOG_FILE, when="midnight", interval=1)
    file_handler.setFormatter(formatter)
    gunicorn_error_logger = logging.getLogger('gunicorn.error')
    gunicorn_error_logger.addHandler(file_handler)
    gunicorn_error_logger.addHandler(console_handler)
    logging.basicConfig(level=logging.INFO,    
                        format=LoggerConfig.formatter,
                        handlers=[console_handler ,file_handler])

    @classmethod
    def get_console_handler(cls):
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(cls.formatter)
        return console_handler

    @classmethod
    def get_file_handler(cls):
        cls.file_handler.setLevel(logging.DEBUG)
        return cls.file_handler

    @classmethod
    def getLogger(cls, logger_name):
        logger = logging.getLogger(logger_name)
        logger.addHandler(cls.get_console_handler())
        logger.addHandler(cls.get_file_handler())
        logger.setLevel(logging.DEBUG)
        logger.propagate = False
        return logger