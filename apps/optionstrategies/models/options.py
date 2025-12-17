from apps.main.utils.db import db, engine, modelsLogger
from apps.main.utils.base_model import BaseModel
import pandas as pd
from typing import List
from datetime import datetime, timedelta
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy.orm import declarative_base, relationship, Session

from sqlalchemy import text
# Create your models here.
class OptionInfo(BaseModel):
    __tablename__ = "optioninfo"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    tomorrowprice = db.Column(db.Integer)
    closingprice = db.Column(db.Integer)
    IV = db.Column(db.Float)
    callTradeValue = db.Column(db.Integer)
    putTradeValue = db.Column(db.Integer)
    time = db.Column(db.String(12))

    @classmethod
    def GetAlloptioninfoDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Historical Trade Data df: {df.shape} to DB")
        session = db.session
        try:
            # حذف جدول موجود
            session.execute(text(f'DROP TABLE IF EXISTS "{cls.__tablename__}" CASCADE'))
            session.commit()

            # ایجاد جدول جدید با ساختار صحیح
            cls.metadata.create_all(engine)

            # اضافه کردن داده از دیتافریم
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
            
            session.close()
        except Exception as e:
            session.rollback()
            modelsLogger.error(f"Error Saving Historical Trade Data: {e}")
class OptionGreeks(BaseModel):
    __tablename__ = "optionsgreeks"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)    
    mainsymbol = db.Column(db.String(30))
    mainsymbol_tse_id = db.Column(db.String(20))
    option_tse_id = db.Column(db.String(20))
    option_symbol = db.Column(db.String(20))
    BSprice = db.Column(db.Integer)
    delta = db.Column(db.Float)
    rho = db.Column(db.Float)
    theta = db.Column(db.Float)
    vega = db.Column(db.Float)
    gamma = db.Column(db.Float)
    IV_bid = db.Column(db.Float)
    IV_ask = db.Column(db.Float)
    leverage_bid = db.Column(db.Float)
    leverage_ask = db.Column(db.Float)
    Date = db.Column(db.String(20))


    @classmethod
    def GetAlloptioninfoDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Historical Trade Data df: {df.shape} to DB")
        session = db.session
        try:
            # حذف جدول موجود
            session.execute(text(f'DROP TABLE IF EXISTS "{cls.__tablename__}" CASCADE'))
            session.commit()

            # ایجاد جدول جدید با ساختار صحیح
            cls.metadata.create_all(engine)

            # اضافه کردن داده از دیتافریم
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
            
            session.close()
        except Exception as e:
            session.rollback()
            modelsLogger.error(f"Error Saving Historical Trade Data: {e}")
    

class OptionPositions(BaseModel):
    __tablename__ = "optionpositions"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    max_possible_open_interest = db.Column(db.BigInteger,nullable=True)
    max_open_interest = db.Column(db.BigInteger,nullable=True)
    remainedDay = db.Column(db.Integer)
    mainsymbol_tse_id = db.Column(db.String(20))


    @classmethod
    def GetAlloptionpositionDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Historical Trade Data df: {df.shape} to DB")
        session = db.session
        try:
            # حذف جدول موجود
            session.execute(text(f'DROP TABLE IF EXISTS "{cls.__tablename__}" CASCADE'))
            session.commit()

            # ایجاد جدول جدید با ساختار صحیح
            cls.metadata.create_all(engine)

            # اضافه کردن داده از دیتافریم
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
            
            session.close()
        except Exception as e:
            session.rollback()
            modelsLogger.error(f"Error Saving Historical Trade Data: {e}") 

class CallsData(BaseModel):
    __tablename__ = "calldatas"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    call_tse_id = db.Column(db.String(20))
    call_symbol = db.Column(db.String(20))
    contractSize = db.Column(db.Integer)
    mainsymbol_tse_id = db.Column(db.String(20))
    mainsymbol = db.Column(db.String(20))
    mainsymbol_close = db.Column(db.BigInteger)
    maturity_date = db.Column(db.String(12))
    remainedDay = db.Column(db.BigInteger)
    strikePrice = db.Column(db.BigInteger)
    call_trade_count = db.Column(db.BigInteger)
    call_trade_volume = db.Column(db.BigInteger)
    call_trade_value = db.Column(db.BigInteger)
    call_open_interest = db.Column(db.BigInteger)
    call_bid_price = db.Column(db.BigInteger)
    call_bid_volume = db.Column(db.BigInteger)
    call_ask_price = db.Column(db.BigInteger)
    call_ask_volume = db.Column(db.BigInteger)
    call_last_price = db.Column(db.BigInteger)
    call_close = db.Column(db.BigInteger)
    call_yesterday = db.Column(db.BigInteger)
    call_notion_value = db.Column(db.BigInteger)
    mainsymbol_yesterday = db.Column(db.BigInteger)
    mainsymbol_bid_price = db.Column(db.BigInteger)
    mainsymbol_ask_price = db.Column(db.BigInteger)
    Date = db.Column(db.String(20))
    
    @classmethod
    def GetAllcallsDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Historical Trade Data df: {df.shape} to DB")
        session = db.session
        try:
            # حذف جدول موجود
            session.execute(text(f'DROP TABLE IF EXISTS "{cls.__tablename__}" CASCADE'))
            session.commit()

            # ایجاد جدول جدید با ساختار صحیح
            cls.metadata.create_all(engine)

            # اضافه کردن داده از دیتافریم
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
            
            session.close()
        except Exception as e:
            session.rollback()
            modelsLogger.error(f"Error Saving Historical Trade Data: {e}")

class PutsData(BaseModel):
    __tablename__ = "putdatas"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    put_tse_id = db.Column(db.String(20))
    put_symbol = db.Column(db.String(20))
    contractSize = db.Column(db.Integer)
    mainsymbol_tse_id = db.Column(db.String(20))
    mainsymbol = db.Column(db.String(20))
    mainsymbol_close = db.Column(db.BigInteger)
    maturity_date = db.Column(db.String(12))
    remainedDay = db.Column(db.BigInteger)
    strikePrice = db.Column(db.BigInteger)
    put_trade_count = db.Column(db.BigInteger)
    put_trade_volume = db.Column(db.BigInteger)
    put_trade_value = db.Column(db.BigInteger)
    put_open_interest = db.Column(db.BigInteger)
    put_bid_price = db.Column(db.BigInteger)
    put_bid_volume = db.Column(db.BigInteger)
    put_ask_price = db.Column(db.BigInteger)
    put_ask_volume = db.Column(db.BigInteger)
    put_last_price = db.Column(db.BigInteger)
    put_close = db.Column(db.BigInteger)
    put_yesterday = db.Column(db.BigInteger)
    put_notion_value = db.Column(db.BigInteger)
    mainsymbol_yesterday = db.Column(db.BigInteger)
    mainsymbol_bid_price = db.Column(db.BigInteger)
    mainsymbol_ask_price = db.Column(db.BigInteger)
    Date = db.Column(db.String(20))
    
    @classmethod
    def GetAllputsDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Historical Trade Data df: {df.shape} to DB")
        session = db.session
        try:
            # حذف جدول موجود
            session.execute(text(f'DROP TABLE IF EXISTS "{cls.__tablename__}" CASCADE'))
            session.commit()

            # ایجاد جدول جدید با ساختار صحیح
            cls.metadata.create_all(engine)

            # اضافه کردن داده از دیتافریم
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
            
            session.close()
        except Exception as e:
            session.rollback()
            modelsLogger.error(f"Error Saving Historical Trade Data: {e}")
  
class CoveredCallStrategies(BaseModel):
    __tablename__ = "coveredcallstrategies"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    leg1 = db.Column(db.String(20))
    leg1bid = db.Column(db.Integer)
    leg1strike = db.Column(db.Integer)
    mainsymbol_ask = db.Column(db.Integer)
    be = db.Column(db.Integer)
    maxloss = db.Column(db.Integer)
    maxprofit = db.Column(db.Integer)
    remainedDay = db.Column(db.Integer)
    cost = db.Column(db.Integer)
    profit_rate = db.Column(db.Float)
    be_rate = db.Column(db.Float)
    strike_rate = db.Column(db.Float)


    @classmethod
    def GetAlloptioninfoDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Broker Data df: {df.shape} to DB")
        cls.metadata.create_all(engine)
        try:
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="replace", index=False)
        except Exception as e:
            modelsLogger.error(f"Error Saving Broker Data: {e}")
class LongCallStrategies(BaseModel):
    __tablename__ = "longcallstrategies"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    leg1 = db.Column(db.String(20))
    leg1ask = db.Column(db.BigInteger)
    leg1strike = db.Column(db.BigInteger)
    mainsymbol_close = db.Column(db.BigInteger)
    be = db.Column(db.BigInteger)
    maxloss = db.Column(db.Float)
    maxprofit = db.Column(db.Float)
    remainedDay = db.Column(db.BigInteger)
    cost = db.Column(db.BigInteger)
    profit_rate = db.Column(db.Float)
    be_rate = db.Column(db.Float)
    strike_rate = db.Column(db.Float)

    @classmethod
    def GetAlloptioninfoDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df            
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Historical Trade Data df: {df.shape} to DB")
        session = db.session
        try:
            # حذف جدول موجود
            session.execute(text(f'DROP TABLE IF EXISTS "{cls.__tablename__}" CASCADE'))
            session.commit()

            # ایجاد جدول جدید با ساختار صحیح
            cls.metadata.create_all(engine)

            # اضافه کردن داده از دیتافریم
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
            
            session.close()
        except Exception as e:
            session.rollback()
            modelsLogger.error(f"Error Saving Historical Trade Data: {e}")

class ShortCallStrategies(BaseModel):
    __tablename__ = "shortcallstrategies"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    leg1 = db.Column(db.String(20))
    leg1bid = db.Column(db.Integer)
    leg1strike = db.Column(db.Integer)
    mainsymbol_close = db.Column(db.Integer)
    be = db.Column(db.Integer)
    maxloss = db.Column(db.Float)
    maxprofit = db.Column(db.Float)
    remainedDay = db.Column(db.Integer)
    cost = db.Column(db.Float)
    profit_rate = db.Column(db.Float)
    be_rate = db.Column(db.Float)
    strike_rate = db.Column(db.Float)

    @classmethod
    def GetAlloptioninfoDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Historical Trade Data df: {df.shape} to DB")
        session = db.session
        try:
            # حذف جدول موجود
            session.execute(text(f'DROP TABLE IF EXISTS "{cls.__tablename__}" CASCADE'))
            session.commit()

            # ایجاد جدول جدید با ساختار صحیح
            cls.metadata.create_all(engine)

            # اضافه کردن داده از دیتافریم
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
            
            session.close()
        except Exception as e:
            session.rollback()
            modelsLogger.error(f"Error Saving Historical Trade Data: {e}")

class BullSpreadStrategies(BaseModel):
    __tablename__ = "bullspreadstrategies"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    leg1 = db.Column(db.String(20))
    leg1_ask = db.Column(db.Integer)
    leg1_strike = db.Column(db.Integer)
    leg2 = db.Column(db.String(20))
    leg2_bid = db.Column(db.Integer)
    leg2_strike = db.Column(db.Integer)
    mainsymbol_close = db.Column(db.Integer)
    be = db.Column(db.Integer)
    maxloss = db.Column(db.Integer)
    maxprofit = db.Column(db.Integer)
    remainedDay = db.Column(db.Integer)
    cost = db.Column(db.Integer)
    profit_rate = db.Column(db.Float)
    be_rate = db.Column(db.Float)
    strike_rate = db.Column(db.Float)

    @classmethod
    def GetAlloptioninfoDataFrame(cls) -> pd.DataFrame:
        modelsLogger.info("Get All Users Data Frame From Db")
        try:
            df = pd.read_sql(f"SELECT * FROM {cls.__tablename__}", engine)
            return df
        finally:
            db.session.close()
    
    @classmethod
    def SaveDataFrameToDB(cls, df: pd.DataFrame):
        modelsLogger.info(f"Save Historical Trade Data df: {df.shape} to DB")
        session = db.session
        try:
            # حذف جدول موجود
            session.execute(text(f'DROP TABLE IF EXISTS "{cls.__tablename__}" CASCADE'))
            session.commit()

            # ایجاد جدول جدید با ساختار صحیح
            cls.metadata.create_all(engine)

            # اضافه کردن داده از دیتافریم
            if not df.empty:
                df.to_sql(name=cls.__tablename__, con=engine, if_exists="append", index=False)
            
            session.close()
        except Exception as e:
            session.rollback()
            modelsLogger.error(f"Error Saving Historical Trade Data: {e}")
