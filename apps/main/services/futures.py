import requests
import json
import time
import pandas as pd
# from hazm import *
from datetime import datetime
from bs4 import BeautifulSoup
import os
import sys
import inspect
import pytz
from datetime import timedelta

currentDirectory = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentDirectory = os.path.dirname(os.path.dirname(os.path.dirname(currentDirectory)))
sys.path.insert(0, parentDirectory)
from datetime import datetime
from apps.main.utils.logger import Logger
from apps.main.utils.config import AppConfig


class KimyaPortfolio():
    proxyDict = AppConfig.proxies
    BASE_URL = "79.127.54.62:5000"
    logger = Logger.getLogger("OMEXOMS")
    @classmethod
    def get_futuresdata(cls):
        url = "http://79.127.54.62:5000/omex/omex_future_market_view"

        payload = {}
        headers = {
        'accept': 'application/json'
        }

        response = requests.request("GET", url, headers=headers, data=payload)

        return pd.DataFrame(response.json())

    @classmethod
    def get_commodities(cls):

        url = "http://79.127.54.62:5000/omex/get_commodities"

        payload = {}
        headers = {
        'accept': 'application/json'
        }

        response = requests.request("GET", url, headers=headers, data=payload)
        return pd.DataFrame(response.json())
    @classmethod
    def get_contracts(cls):
        url = "http://79.127.54.62:5000/omex/get_contracts"

        payload = {}
        headers = {
        'accept': 'application/json'
        }

        response = requests.request("GET", url, headers=headers, data=payload)

        return pd.DataFrame(response.json())


