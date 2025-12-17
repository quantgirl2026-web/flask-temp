import pandas as pd
from flask_smorest import Blueprint, abort
from flask.views import MethodView
from apps.main.services.options import KimyaDataFeed
from apps.main.utils.logger import Logger
from sqlalchemy import create_engine
from datetime import datetime
from apps.optionstrategies.models.funds import *
omexBp = Blueprint("Omex", "omex", url_prefix="/omex", description="Operations For omex")




################################################ Best Limits ####################################
@omexBp.route("/get_commodities")
class OmexCommoditiesResource(MethodView):
    logger = Logger.getLogger("OmexCommoditiesResource")
    def post(self):
        pass
    
    def get(self):        
        pass
   