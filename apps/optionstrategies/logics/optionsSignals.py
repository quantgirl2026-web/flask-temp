import pandas as pd
import numpy as np
from cmath import nan
from scipy.signal import argrelextrema
import ta
from apps.main.utils.logger import Logger
from apps.main.utils.flask_config import create_app
from apps.signals.models.signals import *
from apps.data.models.divergenceIndicatorsForResearch import DivergenceIndicatorsForResearchModel
from py_vollib.black_scholes import black_scholes as bs
from py_vollib.black_scholes.implied_volatility import implied_volatility as iv
from py_vollib.black_scholes.greeks.analytical import delta, gamma, rho, theta, vega
from apps.main.services.options import KimyaDataFeed
from apps.main.utils.logger import Logger
from sqlalchemy import create_engine
from datetime import datetime
from apps.optionstrategies.models.funds import *

class Monitoring():
    def __init__(self, app=None):
        self.app = app
    
    


class Signal():

    logger = Logger.getLogger("Signals Computations")

    def __init__(self, historicalTradeData, today, app=None):
        self.historicalTradeData = historicalTradeData
        self.today = today
        self.historicalTradeData['open'] = self.historicalTradeData['open'] * self.historicalTradeData['adjusted_ratio']
        self.historicalTradeData['high'] = self.historicalTradeData['high'] * self.historicalTradeData['adjusted_ratio']
        self.historicalTradeData['low'] = self.historicalTradeData['low'] * self.historicalTradeData['adjusted_ratio']
        self.historicalTradeData['closing_price'] = self.historicalTradeData['closing_price'] * self.historicalTradeData['adjusted_ratio']
        self.historicalTradeData['last'] = self.historicalTradeData['last'] * self.historicalTradeData['adjusted_ratio']
        self.historicalTradeData = self.historicalTradeData[['date','tse_id','symbol','open','high','low','closing_price','last','volume','yesterday_closing_price', 'adjusted_ratio']]
        self.historicalTradeData = self.historicalTradeData.sort_values(by="date")
        self.weeklyHistoricalTradeData = self.historicalTradeData.groupby('tse_id').apply(lambda x:self.__get_weekly_candle(x)).reset_index()
        self.app = app

    def __get_weekly_candle(self, historicalTradeData: pd.DataFrame):
        historicalTradeData["new_date"] = historicalTradeData["date"].apply(lambda x:f"{str(x)[:4]}-{str(x)[4:6]}-{str(x)[6:]}")
        historicalTradeData["day"] = (pd.to_datetime(historicalTradeData["new_date"]).astype(int)/(86400*10**9))
        historicalTradeData["gr"] = np.floor((historicalTradeData["day"]-2)/7)
        df = pd.DataFrame([])
        df["date"] = historicalTradeData[['gr', 'date']].groupby('gr').last()['date']
        df["open"] = historicalTradeData[['gr', 'open']].groupby('gr').first()
        df["last"] = historicalTradeData[['gr', 'last']].groupby('gr').last()
        df["low"] = historicalTradeData[['gr', 'low']].groupby('gr').min()
        df["high"] = historicalTradeData[['gr', 'high']].groupby('gr').max()
        df["closing_price"] = historicalTradeData[['gr', 'closing_price']].groupby('gr').last()
        return df

    def __compute_moving_averages(self, historicalTradeData):
        WINDOW_SIZE = np.array([5, 10, 20, 50, 100, 200])
        df = pd.DataFrame([], columns=["tse_id"])
        for fastWindow in WINDOW_SIZE:
            for slowWindow in WINDOW_SIZE[WINDOW_SIZE>fastWindow]:
                self.logger.debug(f"Compute {fastWindow}-{slowWindow} Moving Averages")
                simplePosStr = f"simple_positive_ma_cross_{fastWindow}_{slowWindow}"
                simpleNegStr = f"simple_negative_ma_cross_{fastWindow}_{slowWindow}"
                expPosStr = f"exponential_positive_ma_cross_{fastWindow}_{slowWindow}"
                expNegStr = f"exponential_negative_ma_cross_{fastWindow}_{slowWindow}"
                simplePos = historicalTradeData.groupby('tse_id').apply(lambda x: self.__positive_moving_average_cross(x, fastWindow, slowWindow,'simple')).reset_index()
                simplePos.columns = ["tse_id", simplePosStr]
                simpleNeg = historicalTradeData.groupby('tse_id').apply(lambda x: self.__negative_moving_average_cross(x, fastWindow, slowWindow,'simple')).reset_index()
                simpleNeg.columns = ["tse_id", simpleNegStr]
                exponentialPos = historicalTradeData.groupby('tse_id').apply(lambda x: self.__positive_moving_average_cross(x, fastWindow, slowWindow,'exponential')).reset_index()
                exponentialPos.columns = ["tse_id", expPosStr]
                exponentialNeg = historicalTradeData.groupby('tse_id').apply(lambda x: self.__negative_moving_average_cross(x, fastWindow, slowWindow,'exponential')).reset_index()
                exponentialNeg.columns = ["tse_id", expNegStr]
                df = pd.merge(df, simplePos, on="tse_id", how="outer")
                df = pd.merge(df, simpleNeg, on="tse_id", how="outer")
                df = pd.merge(df, exponentialPos, on="tse_id", how="outer")
                df = pd.merge(df, exponentialNeg, on="tse_id", how="outer")
        return df