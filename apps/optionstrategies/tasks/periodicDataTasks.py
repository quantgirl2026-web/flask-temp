from datetime import datetime
import pandas as pd
import re
from apps.main.utils.logger import Logger
from apps.main.utils.extensions import periodicScheduler
from apps.main.utils.config import START_TIME, END_TIME, TRADING_DAYS
from apps.main.utils.utils import preparecalls,prepareputs,compute_greeks,prepare_coveredcall,prepare_longcallDF,prepare_bullspreadDF,prepare_shortcallDF,tomorrowpriceusingoptions,remainedposition
from apps.main.services import KimyaDataFeed
# from apps.market.models.intraDayData import IntraDayTradeDataModel,IntraDayOptionDataModel,IntraDayBestLimitsDataModel,IntraDayClientTypeDataModel,IntraDayLiveIndexDataModel,ShareDataModel
import pytz
from apps.optionstrategies.models import OptionInfo,OptionGreeks,OptionPositions,CallsData,PutsData,CoveredCallStrategies,LongCallStrategies,ShortCallStrategies,BullSpreadStrategies
from apps.main.utils.utils import optionwatchlist,bestlimits
# from apps.signals.models.signals.meanTrades import MeanTradesModel
# from apps.signals.logics.intraDaySignals import IntraDaySignals

indexIds = {'kane felez':13235969998952202,'shimi':33626672012415176,'kaghaz':30106839080444358,'nafti':12331083953323969,'lastic':36469751685735891,'felezat asasi':32453344048876642,'mahsoolat asasi':1123534346391630,'machinalat':11451389074113298,'bargh':33878047680249697,'khodro':20213770409093165,'ghandi':21948907150049163,'chand reshtee':40355846462826897,'tamin ab bargh gaz':40355846462826897,'ghazaee be joz ghand':15508900928481581,'daroo':3615666621538524,'kashi seramic':57616105980228781,'siman':70077233737515808,'kani gheyre felezi':14651627750314021,'sarmaye gozari':34295935482222451,'bank':72002976013856737,'sayer mali':25163959460949732,'haml o naghl':24187097921483699,'radioee':41867092385281437,'mali':61247168213690670,'edare bazarhaye mali':61985386521682984,'anboohsazi':4654922806626448,'rayaneh':8900726085939949,'etelaat o ertebatat':18780171241610744,'bemieh':59105676994811497,'shakhes 30 company':10523825119011581,'shakhes azad shenavar':49579049405614711,'shakhes bazar aval':62752761908615603,'shakhes bazar dovom':71704845530629737,'shakhes sanat':43754960038275285,'shakhes gheymat hamvazn':8384385859414435,'shakhes gheymat 50 sherkat':69932667409721265,'shakhes gheymat vazni arzeshi':5798407779416661,'shakhes kol':32097828799138957,'shakhes kol hamvazn':67130298613737946,'shakhes 50 sherkat':46342955726788357}

logger = Logger.getLogger("MarketPeriodicTask")


def preparecallsandputs(currentTime):
    timeStr = currentTime 
    options = optionwatchlist()
    bestlimit = bestlimits()
    calls_data = preparecalls(options,bestlimit)  
    puts_data = prepareputs(options,bestlimit)  
    CallsData.SaveDataFrameToDB(calls_data)
    PutsData.SaveDataFrameToDB(puts_data)
    logger.info("put calls Done\n")
    return True, {"message":"OK"}

def GetIntraDayGreeksData(currentTime):
    calls_data = CallsData.GetAllcallsDataFrame()
    puts_data = PutsData.GetAllputsDataFrame()
    calls_data,puts_data = compute_greeks(calls_data,puts_data)
    calls_data.rename(columns={'call_tse_id':'option_tse_id','call_symbol':'option_symbol'},inplace=True)
    puts_data.rename(columns={'put_tse_id':'option_tse_id','put_symbol':'option_symbol'},inplace=True)
    calls_data = calls_data[['mainsymbol','mainsymbol_tse_id','option_tse_id','option_symbol','BSprice','delta','rho','theta','vega','gamma','IV_bid','IV_ask','leverage_bid','leverage_ask','Date']]
    puts_data = puts_data[['mainsymbol','mainsymbol_tse_id','option_tse_id','option_symbol','BSprice','delta','rho','theta','vega','gamma','IV_bid','IV_ask','leverage_bid','leverage_ask','Date']]
    OptionGreeks.SaveDataFrameToDB(calls_data)
    OptionGreeks.SaveDataFrameToDB(puts_data)
    # should rename columns and drop extra
    logger.info("Greeks Computed!!!\n")
    return True, {"message":"ALL Done!!!"}

def GetIntraDayCoveredCall(currentTime):
    timeStr = currentTime   
    calls_data = CallsData.GetAllcallsDataFrame()
    strategy = prepare_coveredcall(calls_data) 
    CoveredCallStrategies.SaveDataFrameToDB(strategy)
    logger.info("CoveredCall computed\n")
    return True,{"message":"Done!!!"}

def GetIntraDayLongCall(currentTime):
    timeStr = currentTime   
    calls_data = CallsData.GetAllcallsDataFrame()
    strategy = prepare_longcallDF(calls_data) 
    LongCallStrategies.SaveDataFrameToDB(strategy)
    logger.info("LongCall computed\n")
    return True,{"message":"Done!!!"}

def GetIntraDayShortCall(currentTime):
    timeStr = currentTime   
    calls_data = CallsData.GetAllcallsDataFrame()
    strategy = prepare_shortcallDF(calls_data) 
    ShortCallStrategies.SaveDataFrameToDB(strategy)
    logger.info("ShortCall computed\n")
    return True,{"message":"Done!!!"}

def GetIntraDayBullSpread(currentTime):
    timeStr = currentTime   
    calls_data = CallsData.GetAllcallsDataFrame()
    strategy = prepare_bullspreadDF(calls_data) 
    BullSpreadStrategies.SaveDataFrameToDB(strategy)
    logger.info("BullSpread computed\n")
    return True,{"message":"Done!!!"}

# @periodicScheduler.task(id="GetPeriodicData", trigger="cron", day_of_week=TRADING_DAYS, minute="*/2")
def GetPeriodicData():
    logger.info("Run Periodic Tasks.")
    now = datetime.now(pytz.timezone('Asia/Tehran'))
    currentTime = now.strftime("%H%M%S")
    timeInt = int(currentTime)
    print(timeInt)
    if timeInt >= START_TIME and timeInt <= END_TIME:
        logger.info("Get OptionsData")
        ret,optionDataFrame = preparecallsandputs(currentTime)
        if ret:
            logger.info("Done\n")
        else:
            logger.error("Error getting Data!!!")
        logger.info("Get Best Limits")
        ret,bestLimitsDataFrame = GetIntraDayGreeksData(currentTime)
        if ret:
            logger.info("Done\n")
        else:
            logger.error("Error getting Data!!!")
        logger.info("Get Trade Data")
        ret, intraDayDataDataFrame = GetIntraDayCoveredCall(currentTime)
        if ret:
            logger.info("Done\n")
        else:
            logger.error("Error getting Data!!!")
        logger.info("Get Client Type Data")
        ret, intraDayDataDataFrame = GetIntraDayLongCall(currentTime)
        if ret:
            logger.info("Done\n")
        else:
            logger.error("Error getting Data!!!")
        logger.info("Get Share Info Data")
        ret, intraDayDataDataFrame = GetIntraDayShortCall(currentTime)
        if ret:
            logger.info("Done\n")
        else:
            logger.error("Error getting Data!!!")
        ret, intraDayDataDataFrame = GetIntraDayBullSpread(currentTime)
        if ret:
            logger.info("Done\n")
        else:
            logger.error("Error getting Data!!!")

if __name__=="__main__":
    GetPeriodicData()