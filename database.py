# database.py
# Gestion de la connexion à la base de données SQLAlchemy

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from config import DB_CONFIG
from models import Base


engine_url = (
    f"mysql+mysqlconnector://{DB_CONFIG['user']}:"
    f"{DB_CONFIG['password']}@"
    f"{DB_CONFIG['host']}:"
    f"{DB_CONFIG['port']}/"
    f"{DB_CONFIG['db']}"
)

engine = create_engine(
    engine_url,
    pool_pre_ping=True
)

Base.metadata.bind = engine

Session = sessionmaker(bind=engine)
