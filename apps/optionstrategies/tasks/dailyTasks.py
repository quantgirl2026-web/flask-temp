import pandas as pd
# from hazm import *
from datetime import datetime
import os
import sys
import inspect
currentDirectory = os.path.dirname(os.path.abspath(inspect.getfile(inspect.currentframe())))
parentDirectory = os.path.dirname(os.path.dirname(os.path.dirname(currentDirectory)))
sys.path.insert(0, parentDirectory)
from apps.main.utils.extensions import dailyScheduler
from apps.main.utils.logger import Logger
from apps.main.utils.flask_config import create_app
from apps.main.utils.config import TRADING_DAYS
# from apps.market.models import *
import pytz

schedulerLogger = Logger.getLogger("MarketScheduler")
indexIds = {'kane felez':13235969998952202,'shimi':33626672012415176,'kaghaz':30106839080444358,'nafti':12331083953323969,'lastic':36469751685735891,'felezat asasi':32453344048876642,'mahsoolat asasi':1123534346391630,'machinalat':11451389074113298,'bargh':33878047680249697,'khodro':20213770409093165,'ghandi':21948907150049163,'chand reshtee':40355846462826897,'tamin ab bargh gaz':40355846462826897,'ghazaee be joz ghand':15508900928481581,'daroo':3615666621538524,'kashi seramic':57616105980228781,'siman':70077233737515808,'kani gheyre felezi':14651627750314021,'sarmaye gozari':34295935482222451,'bank':72002976013856737,'sayer mali':25163959460949732,'haml o naghl':24187097921483699,'radioee':41867092385281437,'mali':61247168213690670,'edare bazarhaye mali':61985386521682984,'anboohsazi':4654922806626448,'rayaneh':8900726085939949,'etelaat o ertebatat':18780171241610744,'bemieh':59105676994811497,'shakhes 30 company':10523825119011581,'shakhes azad shenavar':49579049405614711,'shakhes bazar aval':62752761908615603,'shakhes bazar dovom':71704845530629737,'shakhes sanat':43754960038275285,'shakhes gheymat hamvazn':8384385859414435,'shakhes gheymat 50 sherkat':69932667409721265,'shakhes gheymat vazni arzeshi':5798407779416661,'shakhes kol':32097828799138957,'shakhes kol hamvazn':67130298613737946,'shakhes 50 sherkat':46342955726788357}
    
class DailyTasks():
    logger = Logger.getLogger("MarketDailyTasks")

# این ساعت ۲۱ هر روز اجرا میشه
    @classmethod
    def Run(cls, app=None):
        cls.logger.info("Check Today Status")
        if app ==None:
            cls.logger.debug("No App")
            app = create_app()
        with app.app_context():
            now = datetime.now(pytz.timezone('Asia/Tehran'))
            today = now.strftime('%Y%m%d %H:%M:%S')
            holiday = IntraDayTradeDataModel.CheckHoliday(today)
            if holiday:
                cls.logger.info("Today Is Holiday. Daily Tasks Is Not Required\n")
                cls.ClearTempTables()
                cls.ChangeFlagOfLastValidDay()
            else:
                cls.logger.info("Start Out Of Time Market Daily Tasks")
                cls.ClearTempTables(app)
                # cls.GetHistoricalTradesIncrementally(app)
                cls.UpdateHistoricalTableTasks(app)
                cls.update_intraday_daily_indexes(app)
                # cls.AddInstrumentsToDB()
                cls.logger.info("Market Daily Tasks Done\n")


    

    @classmethod
    def GetAllHistoricalIndexesData(cls, app=None):
        cls.logger.info("Get All Historical Indexes Data")
        # indexesInfoDBIds = IndexesInfoModel.GetAllIndexesTseId()
        for industryName in indexIds.keys():
            id = indexIds[industryName]
            ret, historicalInstrumentsIndexDataFrame = TSETMC.GetIndex(id)
            if ret:
                cls.logger.info("Got All Historical Indexes Data")
                if not historicalInstrumentsIndexDataFrame.empty:
                    cls.logger.info(f"Save All Indexes Data: {historicalInstrumentsIndexDataFrame.shape}")
                    if app == None:
                        cls.logger.info("No App")
                        app = create_app()
                    with app.app_context():
                        IndexModel.SaveDataFrameToDBForFirstTime(historicalInstrumentsIndexDataFrame)
            cls.logger.info("Done\n")


    @classmethod
    def ClearTempTables(cls, app=None):
        cls.logger.info("Clear Temp Tables")
        if app ==None:
            cls.logger.debug("No App")
            app = create_app()
        with app.app_context():
            try:
                IntraDayBestLimitsDataModel.ClearTable()
                IntraDayOptionDataModel.ClearTable()
                IntraDayClientTypeDataModel.ClearTable()
                IntraDayTradeDataModel.ClearTable()
            except Exception as e:
                cls.logger.error(f"Error Clear Temp Table: {e}")
        cls.logger.info("Done\n")
    
    @classmethod
    def update_intraday_daily_OHLC():
        historicalOHLC = HistoricalTradesModel.GetAllHistoricalTrades()
        now = datetime.now(pytz.timezone('Asia/Tehran'))
        currentdatetime = now.strftime('%Y%m%d')
        oldData = historicalOHLC[historicalOHLC['Date']!=currentdatetime]
        currentData = IntraDayTradeDataModel.GetAllTradeData()
        newData = currentData.groupby('tse_id').last()
        newData.reset_index(inplace=True)
        newData['Date'] = currentdatetime
        newData = newData[['Date', 'Open', 'High', 'Low', 'Close', 'Volume', 'Yesterday', 'tse_id',
            'highTh', 'lowTh']]
        newData = newData[newData['tse_id'].isin(oldData['tse_id'].astype('str'))]
        data = pd.concat([oldData,newData])
        HistoricalTradesModel.SaveDataFrameToDB(data)
    
    @classmethod
    def update_intraday_daily_indexes():
        historicalOHLC = IndexModel.GetAllIndexDataFrame()
        now = datetime.now(pytz.timezone('Asia/Tehran'))
        currentdatetime = now.strftime('%Y%m%d')
        oldData = historicalOHLC[historicalOHLC['Date']!=currentdatetime]
        currentData = pd.read_sql('intradayindexes',con=engine)
        currentData = IntradayIndexesModel.GetAllIndexes()
        newData = currentData.groupby('tse_id').last()
        newData.reset_index(inplace=True)
        newData['Date'] = currentdatetime
        allData = pd.concat([oldData,newData])
        IndexModel.SaveDataFrameToDB(allData)

    @classmethod
    def UpdateHistoricalTableTasks():
        app = dailyScheduler.app
        if app ==None:
            schedulerLogger.info("No App")
            app = create_app()
        with app.app_context():
            try:
                DailyTasks.update_intraday_daily_OHLC(app)
                DailyTasks.update_intraday_daily_indexes(app)
            except Exception as e:
                schedulerLogger.error(f"Error Weekly Clear Temp Table: {e}")
        schedulerLogger.info("Done\n")


    

# @dailyScheduler.task(id="RunMarketDailyTasks", trigger="cron", day_of_week=TRADING_DAYS, hour=21, minute=0)
def MarketRunDailyTasks():
        app = dailyScheduler.app
        if app ==None:
            schedulerLogger.info("No App")
            app = create_app()
        with app.app_context():
            try:
                DailyTasks.Run(app)
            except Exception as e:
                schedulerLogger.error(f"Error Run Daily Market Tasks: {e}")
        schedulerLogger.info("Done\n")


if __name__=="__main__":
    # DailyTasks.Run()
    print('ready!!')