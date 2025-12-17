import pandas as pd
from datetime import datetime
from apps.main.utils.logger import Logger
# from apps.market.models.groups import GroupsModel
# from apps.market.models.IndexesInfo import IndexesInfoModel
# from apps.market.models.index import IndexModel
from apps.main.utils.flask_config import create_app
from apps.main.utils.config import END_TIME
import pytz


logger = Logger.getLogger("InitialTasks")

def FillGroups(app=None):
    logger.info("Fill Groups")
    if app == None:
        logger.debug("No App")
        app = create_app()
    with app.app_context():
        groupsIsEmpty = GroupsModel.GroupsIsEmpty()
        if groupsIsEmpty:
            logger.debug("Groups is Empty")
            groupsDf = pd.read_csv("config/Groups.csv")
            GroupsModel.SaveDataFrameToDB(groupsDf)
            logger.info("Done\n")

def DeleteOldDataRelatedToIndex(app=None):
    logger.info("Delete Old Data In Index And IndexesInfo Tables.")
    if app == None:
        logger.debug("No App")
        app = create_app()
    with app.app_context():
        IndexModel.DeleteAllData()
        IndexesInfoModel.DeleteAllData()
        logger.info("Done\n")

def FillIndexesInfo(app=None):
    logger.info("Fill IndexesInfo")
    if app == None:
        logger.debug("No App")
        app = create_app()
    with app.app_context():
        indexesInfoIsEmpty = IndexesInfoModel.IndexesInfoIsEmpty()
        if indexesInfoIsEmpty:
            logger.debug("IndexesInfo is Empty")
            ret, indexesInfoDf = TSETMC.GetIndexesInfo()
            if ret:
                IndexesInfoModel.SaveDataFrameToDB(indexesInfoDf)
                logger.info("Done\n")

def FillIndex(app=None):
    logger.info("Fill Index")
    if app == None:
        logger.debug("No App")
        app = create_app()
    with app.app_context():
        indexIsEmpty = IndexModel.IndexIsEmpty()
        if indexIsEmpty:
            logger.debug("Index is Empty")
            indexesIdsList = IndexesInfoModel.GetAllIndexesTseId()
            ret, historicalInstrumentsIndexDataFrame = TSETMC.GetHistoricalInstrumentsIndex(indexesIdsList)
            if ret:
                logger.debug(f"Historical Indexes: {historicalInstrumentsIndexDataFrame.shape}")
                if not historicalInstrumentsIndexDataFrame.empty:
                    now = datetime.now(pytz.timezone('Asia/Tehran'))
                    timeInt = int(now.strftime('%Y%m%d'))
                    if timeInt <= END_TIME:
                        today = str(datetime.now().date().strftime("%Y%m%d"))
                        historicalInstrumentsIndexDataFrame = historicalInstrumentsIndexDataFrame.query('date != @today')
                    IndexModel.SaveDataFrameToDB(historicalInstrumentsIndexDataFrame)
        logger.info("Done\n")

def FillInitialTables(app=None):
    logger.info("Fill Initial Tables")
    if app == None:
        logger.debug("No App")
        app = create_app()
    with app.app_context():
        FillGroups(app)
        DeleteOldDataRelatedToIndex(app)
        FillIndexesInfo(app)
        FillIndex(app)
        logger.info("Done\n")

if __name__=="__main__":
    print('ready')