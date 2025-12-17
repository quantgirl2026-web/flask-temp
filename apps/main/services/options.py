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

from py_vollib.black_scholes import black_scholes as bs
from py_vollib.black_scholes.implied_volatility import implied_volatility as iv
from py_vollib.black_scholes.greeks.analytical import delta, gamma, rho, theta, vega

currentDirectory = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentDirectory = os.path.dirname(os.path.dirname(os.path.dirname(currentDirectory)))
sys.path.insert(0, parentDirectory)
from datetime import datetime
from apps.main.utils.logger import Logger
from apps.main.utils.config import AppConfig


class KimyaDataFeed():
    proxyDict = AppConfig.proxies
    BASE_URL = "79.127.54.62:5010"
    logger = Logger.getLogger("OMEXOMS")
    @classmethod
    def get_optionlastwatchlist(cls,page_number):
        url = f"http://79.127.54.62:5010/intraday/Options_last_watchlist/{page_number}"

        payload = {}
        headers = {
        'accept': 'application/json'
        }

        response = requests.request("GET", url, headers=headers, data=payload)
        return response

    @classmethod
    def get_shareoptions(cls,tse_id,page_number):
        url = f"http://79.127.54.62:5010/intraday/{tse_id}/all_options_watchlist/{page_number}/"

        payload = {}
        headers = {
        'accept': 'application/json'
        }

        response = requests.request("GET", url, headers=headers, data=payload)
        return response

    @classmethod
    def get_shareinfo(cls):

        url = "http://79.127.54.62:5010/intraday/share_info"

        payload = {}
        headers = {
        'accept': 'application/json'
        }

        response = requests.request("GET", url, headers=headers, data=payload)

        return response

    @classmethod
    def get_last_trades(cls,page_number):
        url = f"http://79.127.54.62:5010/intraday/last_trades/{page_number}/"

        payload = {}
        headers = {
        'accept': 'application/json'
        }

        response = requests.request("GET", url, headers=headers, data=payload)

        return response
    @classmethod
    def get_last_bestlimits(cls,page_number):
        url = f"http://79.127.54.62:5010/intraday/last_best_limits/{page_number}/"

        payload = {}
        headers = {
        'accept': 'application/json'
        }

        response = requests.request("GET", url, headers=headers, data=payload)

        return response
    
    # @classmethod
    # def get_today_trades(cls):
    #     url = "http://79.127.54.62:5010/intraday/all_trades"

    #     payload = {}
    #     headers = {
    #     'accept': 'application/json'
    #     }

    #     response = requests.request("GET", url, headers=headers, data=payload)
    

    #     return response



