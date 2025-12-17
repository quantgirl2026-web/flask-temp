from apps.main.utils.db import db, engine, modelsLogger
from apps.main.utils.base_model import BaseModel
import pandas as pd
from typing import List
from datetime import datetime, timedelta
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import declarative_base, relationship, Session

from sqlalchemy import text
# Create your models here.
class FuturesInfo(BaseModel):
    __tablename__ = "futuresinfo"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    commodity = db.Column(db.String(50))
    commodityid = db.Column(db.Integer)
    settelmentprice = db.Column(db.Integer)
    initialmargin = db.Column(db.Integer)
    maintenancemargin = db.Column(db.Integer)
    openinterest = db.Column(db.Integer)
    mainsymbol_closing_price = db.Column(db.Integer)
    mainsymbol_last_price = db.Column(db.Integer)
    maturity = db.Column(db.String(15))
    remainedday = db.Column(db.Integer)
    annualisedrate_r = db.Column(db.Float)
    annualisedrate_return = db.Column(db.Float)
    ratio = db.Column(db.Float)
    signal = db.Column(db.String(15),nullable=True)

    @classmethod
    def GetAllFuturesIfoDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Intraday Option Data df: {df.shape} to DB")
        cls.metadata.create_all(engine)
        try:
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
                db.session.close()
        except Exception as e:
            modelsLogger.error(f"Error Saving Intraday Option Data: {e}")
