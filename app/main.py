from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db
from app.models import User # ¡Importante! esto registra los modelos (tablas) con la base

# --- seguridad y esquemas ---
from pydantic import BaseModel
import os
import hashlib 

SALT_SIZE = 16 
ITERATIONS = 100000

# 1. inicializar la aplicacion con FastAPI
app = FastAPI(title="CRUD sencillo de usuarios")

# Configuracion del algoritmo de hashing 
def get_password_hash(password: str) -> str:
    # 1. Generar un salt aleatorio
    salt = os.urandom(SALT_SIZE)
    
    # 2. Generar el hash PBKDF2
    hashed = hashlib.pbkdf2_hmac(
        'sha256', 
        password.encode('utf-8'), 
        salt, 
        ITERATIONS
    )
    # 3. Devolver la cadena en formato: ITERACIONES:salt_hex:hash_hex
    # La columna VARCHAR(1024) que creaste es suficiente para este formato.
    return f"{ITERATIONS}:{salt.hex()}:{hashed.hex()}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # 1. Separar los componentes del hash almacenado
    try:
        iterations, salt_hex, hashed_hex = hashed_password.split(':')
        iterations = int(iterations)
    except ValueError:
        # El hash no está en el formato esperado (ej. si era un hash antiguo de bcrypt)
        return False
        
    # 2. Reconvertir el salt y el hash a bytes
    salt = bytes.fromhex(salt_hex)
    stored_hashed_bytes = bytes.fromhex(hashed_hex)
    
    # 3. Recalcular el hash de la contraseña plana con el salt guardado
    recalculated_hash = hashlib.pbkdf2_hmac(
        'sha256', 
        plain_password.encode('utf-8'),
        salt, 
        iterations
    )
    
    # 4. Comparar el hash recién calculado con el hash almacenado de manera segura (tiempo constante)
    # Esto previene ataques de tiempo.
    return recalculated_hash == stored_hashed_bytes


class UserCreate(BaseModel):
    nombre: str
    correo: str
    password: str # aqui viene en texto plano pero sera hasheado
class UserResponse(BaseModel):
    id: int
    nombre: str
    correo: str
    
    # Esta configuración permite que Pydantic tome los datos
    # de un objeto ORM de SQLAlchemy (como el que devuelve db.query().first())
    class Config:
        from_attributes = True
class UserUpdate(BaseModel):
    # Un campo opcional: el cliente puede enviarlo o no.
    nombre: str | None = None
    correo: str | None = None
    password: str | None = None
# 2. función para crear todas las tablas
def create_tables():
    # Base.metadata.create_all le dice a sqlalchemy que
    # cree todas las tablas que ha registrado (como "User" en models.py)
    # en la base de datos conectada a nuestro 'engine'
    # Nota: Esto solo crea la tabla si NO existe. No la sobreescribe.
    Base.metadata.create_all(bind=engine)

# 3. Ejecutar la creación de tablas al inicio
create_tables()

# 4. primera ruta (Endpoint) de prueba
@app.get("/")
def read_root():
    """ Endpoint básico para verificar que el servidor está corriendo """
    return { "message": "Backend de usuarios corriendo con FastAPI y MySQL"}

@app.post("/users/")
def create_user(
    user_data: UserCreate, #1. recibe los datos del usuario (validado por pydantic)
    db: Session = Depends(get_db) #2. Abre una sesión de BD
):
    print(user_data.password)
    # verifica si el correo ya existe
    db_user_exists = db.query(User).filter(User.correo == user_data.correo).first()
    if db_user_exists:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El correo ya existe"
            )

    # Hashear la contraseña
    hashed = get_password_hash(user_data.password)

    # crear la instancia del modelo de SQLAlchemy
    new_user = User(
        nombre=user_data.nombre,
        correo=user_data.correo,
        password_hashed=hashed
    )

    # persister en la base de datos
    db.add(new_user)
    db.commit() # guarda el usuario en mysql
    db.refresh(new_user) # Carga el ID generado por Mysql de vuelta al objeto Python

    # devolver una respuesta (excluyendo el hash de la contraseña)
    return {
        "id": new_user.id,
        "nombre": new_user.nombre,
        "correo": new_user.correo,
        "message": "Usuario creado exitosamente"
    }

@app.get("/users/", response_model=list[UserResponse]) # Utilizamos list[UserResponse] para que devuelva una lista
def read_users(db: Session = Depends(get_db),
    user_id: int | None = None,
    nombre: str | None = None,
    correo: str | None = None,
):
    # Consulta: db.query(User).all() trae todos los registros de la tabla User.
    query = db.query(User)

    if user_id:
        query = query.filter(User.id == user_id)
    if nombre:
        query = query.filter(User.nombre == nombre)
    if correo:
        query = query.filter(User.correo == correo)

    users = query.all()
    # FastAPI usará UserResponse para formatear cada elemento de la lista.
    return users



@app.patch("/users/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int, 
    user_data: UserUpdate, 
    db: Session = Depends(get_db)
):
    # 8.1. Buscar el usuario existente
    user = db.query(User).filter(User.id == user_id).first()
    
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {user_id} no encontrado."
        )

    # 8.2. Aplicar los cambios solo a los campos proporcionados (que no sean None)
    if user_data.nombre is not None:
        user.nombre = user_data.nombre
        
    if user_data.correo is not None:
        # Nota: En una aplicación real, agregarías una verificación para asegurar 
        # que el nuevo correo no exista ya en la base de datos.
        user.correo = user_data.correo
        
    if user_data.password is not None:
        # Si se proporciona un nuevo password, lo hasheamos con nuestra función get_password_hash()
        user.password_hashed = get_password_hash(user_data.password)

    # 8.3. Guardar y actualizar
    db.commit()
    db.refresh(user)
    
    return user

#  **NUEVO ENDPOINT: Eliminar Usuario (DELETE)**
# Usamos el código de estado 204 NO CONTENT para indicar una eliminación exitosa sin devolver un cuerpo.
@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
    user_id: int, 
    db: Session = Depends(get_db)
):
    # 9.1. Buscar el usuario existente
    user = db.query(User).filter(User.id == user_id) # Usamos filter sin .first()
    
    # 9.2. Verificar si el usuario existe
    if not user.first():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {user_id} no encontrado."
        )

    # 9.3. Eliminar el usuario
    user.delete(synchronize_session=False) # Eliminamos la fila encontrada
    
    # 9.4. Guardar cambios en la base de datos
    db.commit()
    
    # FastAPI devuelve 204 NO CONTENT automáticamente al salir de la función
    return