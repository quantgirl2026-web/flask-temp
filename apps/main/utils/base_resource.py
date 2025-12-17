from typing import Type
from flask.views import MethodView
from flask_smorest import abort
from apps.main.utils.base_model import BaseModel
from apps.main.utils.base_schema import BaseSchema
from apps.main.utils.logger import Logger


class BaseResource(MethodView):
	logger = None
	model: BaseModel = None
	schema_class: Type[BaseSchema] = None
 
	@classmethod
	def get_filtered_args(cls, args, model):
		filtered_args = {k: v for k, v in args.items() if v is not None}
		filtered_list = []
		for attribute, value in filtered_args.items():

			if attribute.endswith('_gt'):
				item = getattr(model, attribute.replace('_gt', '')) >= value
			elif attribute.endswith('_lt'):
				item = getattr(model, attribute.replace('_lt', '')) <= value
			else:
				item = getattr(model, attribute) == value
			filtered_list.append(item)

		# filters = [getattr(model, attribute) == value for attribute, value in filtered_args.items() if attribute.endswith('gt') or]

		return filtered_list

	@classmethod
	def get_logger(cls):
		if cls.logger is None:
			cls.logger = Logger.getLogger(cls.__name__)
		return cls.logger


class BaseDetailResource(BaseResource):
	def get(cls, pk):
		cls.get_logger().info(f"get /{cls.model.__tablename__}/{pk}")
		obj = cls.model.get_by_id(pk)
		if obj:
			return obj
		else:
			abort(422, message="Object not found.")


class BaseListResource(BaseResource):
	def get(cls, *args, **kwargs):
		cls.get_logger().info(f"get /{cls.model.__tablename__}")

		# TODO: default limit is 50 make it configurable
		objs = cls.model.get_all()[:50]
		return objs


__all__ = ['BaseDetailResource', 'BaseListResource']
