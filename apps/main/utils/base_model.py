from flask import session
from apps.main.utils.db import db, modelsLogger


class BaseModel(db.Model):
	__abstract__ = True

	def Save(self) -> bool:
		try:
			db.session.add(self)
			db.session.commit()
			return True
		except Exception as e:
			modelsLogger.error(f"Error Save: {e}")
			return False

	def Delete(self) -> bool:
		try:
			db.session.delete(self)
			db.session.commit()
			return True
		except Exception as e:
			modelsLogger.error(f"Error Delete: {e}")
			return False

	def Update(self, **kwargs) -> bool:
		try:
			for key, value in kwargs.items():
				setattr(self, key, value)
			db.session.commit()
			return True
		except Exception as e:
			modelsLogger.error(f"Error Update: {e}")
			return False

	@classmethod
	def get_by_id(cls, obj_id: int):
		return cls.query.get(obj_id)

	@classmethod
	def get_all(cls):
		return cls.query.all()

	@classmethod
	def bulk_update_or_create(cls, object_list) -> bool:
		try:
			session = db.session()
			session.bulk_save_objects(object_list, update_changed_only=True)
			session.commit()
			return True
		except Exception as e:
			modelsLogger.error(f"Error Update: {e}")
			return False

	@classmethod
	def last_update(cls):
		return cls.query.with_entities(cls.updated_at).first()

	@classmethod
	def delete_old_rows(cls, data_dict, schema, field, ):
		import pandas as pd
		df = pd.DataFrame(data_dict)
		objects = cls.query.all()
		object_list = schema().dump(obj=objects, many=True)
		df_as = pd.DataFrame(object_list, columns=[field, ])
		df_as = df_as[~df_as[field].isin(df[field].unique())]
		cls.query.filter(cls.unique_field().in_(df_as[field].unique())).delete()

	@classmethod
	def custom_bulk_update_or_create(cls, data_dict, model_name, schema, field_name):
		import pandas as pd
		session = db.session()
		objects = model_name.query.all()
		schema = schema()
		object_list = schema.dump(objects, many=True)
		df = pd.DataFrame(object_list, columns=[field_name, ])
		dataframe = pd.DataFrame(data_dict)
		data_df_update = dataframe[dataframe[field_name].isin(df[field_name].unique())]
		data_df_insert = dataframe[~ dataframe[field_name].isin(df[field_name].unique())]
		data_dict_update = data_df_update.to_dict('records')
		data_dict_insert = data_df_insert.to_dict('records')
		session.bulk_insert_mappings(model_name, data_dict_insert)
		for key, field in zip(data_dict_update, model_name.query.all()):
			key['id'] = field.id
		session.bulk_update_mappings(model_name, data_dict_update)
		session.commit()
		return True
