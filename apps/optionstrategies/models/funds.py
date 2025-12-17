from apps.main.utils.db import db, engine, modelsLogger
from apps.main.utils.base_model import BaseModel
import pandas as pd
from typing import List
from datetime import datetime, timedelta
from sqlalchemy.dialects.postgresql import JSON
from sqlalchemy import text

class FundsDataModel(BaseModel):
    __tablename__ = "Funds"
    id = db.Column(db.Integer, primary_key=True,autoincrement=True)
    funds = db.Column(db.Integer)
    nav_sodoor = db.Column(db.String(20))
    last_price = db.Column(db.Float)
    volume = db.Column(db.Float)
    mainsymbol_tse_id = db.Column(db.String(20))
    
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
    
    @classmethod
    def Getfundsissuesdata(cls):
        modelsLogger.info(f'Get All Futures trade Data')
        try:
            data = pd.read_sql(f'SELECT * FROM "{cls.__tablename__}"', engine)
            modelsLogger.info(f"Get  From Db: {data.shape}")
            return data
        finally:
            db.session.close()
    
    
    @classmethod
    def ClearTable(cls):
        modelsLogger.info("Clear Futures trade Data")
        try:
            cls.query.delete()
            db.session.commit()
        except Exception as e:
            modelsLogger.error(f"Error Clear Futures trade Data Table: {e}")
