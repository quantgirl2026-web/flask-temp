import click
import shutil
from flask.cli import with_appcontext
from sqlalchemy import MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy_utils import database_exists
from apps.main.utils.logger import Logger
from apps.main.utils.db import db, engine, SQLALCHEMY_DATABASE_URI
# from apps.market.tasks.initialTasks import FillInitialTables
# from apps.market.models import *
# from apps.market.tasks import dailyTasks
from flask_migrate import Migrate
from alembic import command


logger = Logger.getLogger("Commands")
migrate = Migrate(compare_type=True)

@click.command("create-db")
def create_db():
    """Creates database"""
    db.create_all()

@click.command("create-models-table")
def create_models_table():
    """ Create model tables in the database """
    datafeedFlag = database_exists(SQLALCHEMY_DATABASE_URI)
    if not datafeedFlag:
        logger.error("Datafeed db not exists -> Create Datafeed DB")
    else:
        dbModels = [CompanyModel, GroupsModel, HistoricalTradesModel, IndexesInfoModel, IndexModel]
        for model in dbModels:
            try:
                model.__table__.create(engine)
            except Exception:
                logger.warning(f"table {model.__table__} is already exists")
        logger.info("db tables created\n")
        return True

@click.command("drop-alembic-version")
def drop_alembic_version():
    """ Drop alembic_version tables in the databases and remove migrations folder"""
    table_name = "alembic_version"
    base = declarative_base()
    dbMeta = MetaData()
    dbMeta.reflect(bind=engine)
    dbTable = dbMeta.tables.get(table_name)
    if dbTable is not None:
        logger.debug(f'Deleting {table_name} datafeed db table')
        base.metadata.drop_all(engine, [dbTable], checkfirst=True)
    shutil.rmtree('migrations')

@click.command("fill_historical_data_and_computations")
@with_appcontext
def fill_historical_data_and_computations():
    dailyTasks.GetHistoricalTrades()
    logger.info("Historical Data And Computations Done")

@click.command("seed-data")
def seed_data():
    """Seed Initial Tables: Group, IndexesInfo and Index"""
    FillInitialTables()
    logger.info("Initial Tables Filled\n")

@click.command("init-app")
@click.pass_context
def init_app(ctx):
    """Init app for first use"""
    logger.info("Init app for first use\n")
    created = ctx.invoke(create_models_table)
    if created:
        ctx.invoke(seed_data)
        # ctx.invoke(fill_historical_data_and_computations)
        logger.info("Done\n")

def init_commands(app):
    # add multiple commands in a bulk
    for command in [create_db, create_models_table, drop_alembic_version, init_app, seed_data, fill_historical_data_and_computations]:
        try:
            app.cli.add_command(command)
        except Exception as e:
            logger.error(f"Except Command: {e}")