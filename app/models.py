from sqlalchemy import Column, Integer, String
from app.database import Base

# clase que representa la tabla "users"

class User(Base):
    __tablename__ = "users" #define el nombre de la tabla en mysql

    # --- definición de columnas ---

    # id: Entero, clave primaria, indexado. sqlalquemy lo autoincrementa
    id = Column(Integer, primary_key=True, index=True)

    # nombre= cadena de texto, indexada para busquedas
    nombre = Column(String(50), index=True)

    # correo = cadena de texto, indexada y debe ser Única
    correo = Column(String(100), unique=True, index=True)

    # password_hashed = usamos este nombre para recordar que aquí se debe guardar el hash del pssword
    # usamos un string largo para guardar hashes seguros
    password_hashed = Column(String(1024))