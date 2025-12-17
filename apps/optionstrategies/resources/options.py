import pandas as pd
from flask_smorest import Blueprint, abort
from flask.views import MethodView
from apps.main.services.options import KimyaDataFeed
from apps.main.utils.logger import Logger
from sqlalchemy import create_engine
from datetime import datetime
from apps.optionstrategies.models.options import *
from apps.optionstrategies.models.funds import *
from apps.main.services.options import KimyaDataFeed
from apps.main.utils.utils import remainedposition,navcomputation
import numpy as np
from apps.main.utils.utils import preparecalls,prepareputs,compute_greeks,prepare_coveredcall,prepare_longcallDF,prepare_bullspreadDF,prepare_shortcallDF,tomorrowpriceusingoptions,remainedposition,optionwatchlist,bestlimits

optionsBp = Blueprint("Options", "options", url_prefix="/options", description="Operations For options")


@optionsBp.route("/options/updateputcalls/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("Update Put Call Resources")  
    def post(self):  
        self.logger.info("post /options/putcallsdata")
        options = optionwatchlist()
        bestlimit = bestlimits()
        calls_data = preparecalls(options,bestlimit)
        puts_data = prepareputs(options,bestlimit)   
        calls_data.to_csv('calls.csv')      
        if calls_data.shape[0]>0 and puts_data.shape[0]>0:
            self.logger.info("Got remained Data")
            CallsData.SaveDataFrameToDB(calls_data)
            PutsData.SaveDataFrameToDB(puts_data)
            return {"message":"puts and calls updated!!!"}, 200
        return {"message":"there is a problem!!!"}, 500  

@optionsBp.route("/options/getcalls/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("Update Put Call Resources")  
    def get(self):  
        self.logger.info("get /options/callsdata")
        calls_data = CallsData.GetAllcallsDataFrame()
        if calls_data.shape[0]>0:
            self.logger.info("Got calls Data")
            return calls_data.to_json(), 200
        return {"message":"there is a problem!!!"}, 500  

@optionsBp.route("/options/getputs/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("Update Put put Resources")  
    def get(self):  
        self.logger.info("get /options/putsdata")
        puts_data = PutsData.GetAllputsDataFrame()
        if puts_data.shape[0]>0:
            self.logger.info("Got puts Data")
            return puts_data.to_json(), 200
        return {"message":"there is a problem!!!"}, 500  

@optionsBp.route("/options/greeks/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("Update greeks Resources")  
    def post(self):  
        self.logger.info("post /options/greeks")
        puts_data = PutsData.GetAllputsDataFrame()
        calls_data = CallsData.GetAllcallsDataFrame()
        if calls_data.shape[0]>0 and puts_data.shape[0]>0:
            calls_data,puts_data = compute_greeks(calls_data,puts_data)
            calls_data.rename(columns={'call_tse_id':'option_tse_id','call_symbol':'option_symbol'},inplace=True)
            puts_data.rename(columns={'put_tse_id':'option_tse_id','put_symbol':'option_symbol'},inplace=True)
            calls_data = calls_data[['mainsymbol','mainsymbol_tse_id','option_tse_id','option_symbol','BSprice','delta','rho','theta','vega','gamma','IV_bid','IV_ask','leverage_bid','leverage_ask','Date']]
            puts_data = puts_data[['mainsymbol','mainsymbol_tse_id','option_tse_id','option_symbol','BSprice','delta','rho','theta','vega','gamma','IV_bid','IV_ask','leverage_bid','leverage_ask','Date']]
            OptionGreeks.SaveDataFrameToDB(calls_data)
            OptionGreeks.SaveDataFrameToDB(puts_data)
            self.logger.info("Got puts Data")
            return {"message":"all done!!!"}, 200
        return {"message":"there is a problem!!!"}, 500  
    
    def get(self):  
        self.logger.info("post /options/greeks")
        greeksDf = OptionGreeks.GetAlloptioninfoDataFrame()
        if greeksDf.shape[0]>0:
            self.logger.info("Got greeks Data")
            return {"message":"all done!!!"}, 200
        return {"message":"there is a problem!!!"}, 500 

@optionsBp.route("/options/coveredcall/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("Update coveredcall Resources")  
    def post(self):  
        self.logger.info("post /options/coveredcall")
        calls_data = CallsData.GetAllcallsDataFrame()
        if calls_data.shape[0]>0:
            strategy = prepare_coveredcall(calls_data) 
            CoveredCallStrategies.SaveDataFrameToDB(strategy)
            self.logger.info("Got puts Data")
            return {"message":"all done!!!"}, 200
        return {"message":"there is a problem!!!"}, 500  

@optionsBp.route("/options/longcall/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("Update longcall Resources")  
    def post(self):  
        self.logger.info("post /options/longcall")
        calls_data = CallsData.GetAllcallsDataFrame()
        if calls_data.shape[0]>0:
            strategy = prepare_longcallDF(calls_data) 
            LongCallStrategies.SaveDataFrameToDB(strategy)
            self.logger.info("Got puts Data")
            return {"message":"all done!!!"}, 200
        return {"message":"there is a problem!!!"}, 500  

@optionsBp.route("/options/shortcall/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("Update shortcall Resources")  
    def post(self):  
        self.logger.info("post /options/shortcall")
        calls_data = CallsData.GetAllcallsDataFrame()
        if calls_data.shape[0]>0:
            strategy = prepare_shortcallDF(calls_data) 
            ShortCallStrategies.SaveDataFrameToDB(strategy)
            self.logger.info("Got puts Data")
            return {"message":"all done!!!"}, 200
        return {"message":"there is a problem!!!"}, 500  

@optionsBp.route("/options/bullspread/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("Update bullspread Resources")  
    def post(self):  
        self.logger.info("post /options/bullspread")
        calls_data = CallsData.GetAllcallsDataFrame()
        if calls_data.shape[0]>0:
            strategy = prepare_bullspreadDF(calls_data) 
            BullSpreadStrategies.SaveDataFrameToDB(strategy)
            self.logger.info("Got puts Data")
            return {"message":"all done!!!"}, 200
        return {"message":"there is a problem!!!"}, 500 
################################################ Best Limits ####################################
@optionsBp.route("/options/remainedpositions/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("remainedpositionsResource")
    def post(self):  
        self.logger.info("get /optionsmonitoring/remained positions-data")
        data = remainedposition('17914401175772326',2250000)
        if data.shape[0]>0:
            self.logger.info("Got remained Data")
            data['mainsymbol_tse_id'] = '17914401175772326'
            data = data[['remainedDay','max_open_interest','max_possible_open_interest','mainsymbol_tse_id']]
            OptionPositions.SaveDataFrameToDB(data)
            return data.to_json(), 200
        return data, 500
    
    def get(self):  
        self.logger.info("get /optionsmonitoring/remained positions-data")
        data = OptionPositions.GetAlloptionpositionDataFrame()
        data['diff'] = data['max_possible_open_interest'] - data['max_open_interest']
        data['diffpercent'] = data['diff']/data['max_possible_open_interest']
        data.rename(columns={'remainedDay':'تعداد روزهای باقیمانده','max_open_interest':'موقعیت‌های باز','max_possible_open_interest':'سقف موقعیت‌های باز','diff':'تعداد موقعیت‌های مانده','diffpercent':'درصد موقعیت‌های مانده'},inplace=True)
        if data.shape[0]>0:
            self.logger.info("Got remained Data")
            return data.to_json(), 200
        return data, 500



################################################ Best Limits ####################################
@optionsBp.route("/options/fund_nav/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("fund_navResource")
    def post(self):  
        self.logger.info("get /optionsmonitoring/remained positions-data")
        data = navcomputation()
        if data.shape[0]>0:
            self.logger.info("Got remained Data")
            data['mainsymbol_tse_id'] = '17914401175772326'
            FundsDataModel.SaveDataFrameToDB(data)
            return data.to_json(), 200
        return data, 500
    
    def get(self):  
        self.logger.info("get /optionsmonitoring/remained positions-data")
        data = FundsDataModel.Getfundsissuesdata()
        if data.shape[0]>0:
            self.logger.info("Got remained Data")
            data.rename(columns={'funds':'صندوق','nav_sodoor':'ناو صدور','last_price':'آخرین قیمت','volume':'حجم صدور'},inplace=True)
            data['آخرین قیمت به ناو'] = data['آخرین قیمت']/data['ناو صدور']
            data['امکان صدور'] = np.where(data['آخرین قیمت به ناو']>1,'دارد','ندارد')
            data.sort_values('آخرین قیمت به ناو',inplace=True,ascending=False)
            data = data[['صندوق', 'ناو صدور', 'آخرین قیمت', 'آخرین قیمت به ناو','امکان صدور', 'حجم صدور']]
            return data.to_json(), 200
        return data, 500
    
    
@optionsBp.route("/options/last/")
class optionmonitoringDataResource(MethodView):
    logger = Logger.getLogger("fund_navResource")
    def get(self):  
        self.logger.info("get /optionsmonitoring/remained positions-data")
        data = optionwatchlist()
        if data.shape[0]>0:
            self.logger.info("Got remained Data")
            data.to_csv("data56.csv")
            return data.to_json(), 200
        return data, 500