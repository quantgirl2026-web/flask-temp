from datetime import datetime
from apps.main.utils.extensions import ma
from marshmallow import fields, validates_schema, ValidationError, validates

class BrokerSchema(ma.Schema):
    address = fields.Str(required=True)
    origin = fields.Str(required=True)
    name = fields.Str(required=True)
    faName = fields.Str(required=True)
    
    @validates_schema
    def validate_date(self, data, **kwargs):
        pass

class PortfolioSchema(ma.Schema):
    portfolioId = fields.Int(required=True)
    portfolio_manager = fields.Int(required=True)
    portfolio_owner = fields.Int(required=True)
    username = fields.Str(required=True)
    password = fields.Str(required=True)
    group = fields.Str(required=True)
    broker = fields.Int(required=True)
    
    @validates_schema
    def validate_date(self, data, **kwargs):
        pass


class InstrumentsAndWeightsSchema(ma.Schema):
    shares = fields.List(fields.Str(), required=True)
    weights = fields.List(fields.Float(), required=True)

    @validates_schema
    def validate_len(self, data, **kwargs):
        if len(data["shares"]) != len(data["weights"]):
            raise ValidationError("Invalid input, List length miss match!")


class InstrumentListSchema(ma.Schema):
    shares = fields.List(fields.Str(), required=True)
    startDate = fields.Str(required=False)
    endDate = fields.Str(required=False)

    @validates_schema
    def validate_date_if_exists(self, data, **kwargs):
        if "startDate" in data and "endDate" in data:
            if data["startDate"] > data["endDate"]:
                raise ValidationError("Start date should not be bigger than end date!")
        if "startDate" not in data and "endDate" in data:
            if "20000101" > data["endDate"]:
                raise ValidationError("End date should be bigger than 20000101!")
        if "startDate" in data and "endDate" not in data:
            today = str(datetime.now().date().strftime("%Y%m%d"))
            if data["startDate"] >= today:
                raise ValidationError("Start date should be smaller than today!")


class IndexSchema(ma.Schema):
    startDate = fields.Str(required=False)
    endDate = fields.Str(required=False)
    num = fields.Int(required=False)

    @validates_schema
    def validate_date(self, data, **kwargs):
        if "startDate" in data and "endDate" in data:
            if data["startDate"] > data["endDate"]:
                raise ValidationError("Start date should not be bigger than end date!")
            if data["startDate"] == data["endDate"]:
                raise ValidationError("Start date and end date should not be equal!")
        if "num" not in data:
            if "startDate" not in data or "endDate" not in data:
                raise ValidationError("Should enter both start date and end date")

    @validates_schema
    def validate_num(self, data, **kwargs):
        if "num" in data:
            if data["num"]<1:
                raise ValidationError("Number should be upper than zero!")

class HasTradesSchema(ma.Schema):
    days = fields.Int(required=True)

    @validates("days")
    def validate_days(self, days):
        if days <= 0:
            raise ValidationError("Invalid input: days")

class InstrumentIdSchema(ma.Schema):
    tseId = fields.Str(required=True)

