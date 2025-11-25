import os
from dotenv import load_dotenv
load_dotenv()
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# --- configuracoin de dato ---
USUARIO = os.environ.get("USUARIO")
PASSWORD =os.environ.get("PASSWORD")
HOST = os.environ.get("HOST")
PORT = os.environ.get("PORT")
DATABASE_NAME = os.environ.get("DATABASE_NAME")

# creamos la cadena de conexión 
# la estructura es: mysql+driver://usuario:contraseña@host:puerto/nombre_db
SQLALCHEMY_DATABASE_URL = f"mysql+pymysql://{USUARIO}:{PASSWORD}@{HOST}:{PORT}/{DATABASE_NAME}"

# 1. Creamos el "Engine"
# esel punto de entrda principal a la db
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# 2. creamos la clase "SessionLocal"
# cada vez que alguien use tu API, crearemos una instancia de esto.
#Es como abrir una "pestaña" nueva para hacer consultas sin interferir con otros.
SessionLocal = sessionmaker(autocommit=False,autoflush=False,bind=engine)

# 3. creamos la clase "Base"
# esta es una clase especial de la que heredarán los modelos (tablas).
# sirve para que sqlalchemy sepa qué tablas tiene que crear.
Base = declarative_base()

# Opcional: Función para cerrar la sesión correctamente
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()