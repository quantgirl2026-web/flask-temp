from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from marshmallow import Schema, fields


class BaseSchema(SQLAlchemyAutoSchema):
	pass

class BaseMessageSchema(Schema):
    message = fields.Str()