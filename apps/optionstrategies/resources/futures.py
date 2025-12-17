import pandas as pd
from flask_smorest import Blueprint, abort
from flask.views import MethodView
from apps.main.services.options import KimyaDataFeed
from apps.main.services.futures import KimyaPortfolio
from apps.main.utils.logger import Logger
from sqlalchemy import create_engine
from datetime import datetime
from apps.main.utils.utils import calculate_futures
from apps.optionstrategies.models.funds import *
from apps.main.services.options import KimyaDataFeed
from apps.optionstrategies.models.futures import FuturesInfo
futuresBp = Blueprint("Futures", "futures", url_prefix="/futures", description="Operations For futures")




################################################ Best Limits ####################################
@futuresBp.route("/arbitrage")
class FuturesArbitrageResource(MethodView):
    logger = Logger.getLogger("FuturesArbitrageResource")
    def post(self):
        df = calculate_futures()
        FuturesInfo.SaveDataFrameToDB(df)
        return df.to_json(),200
    
    
    def get(self):        
        df = FuturesInfo.GetAllFuturesIfoDataFrame()
        return df.to_json(),200
   
