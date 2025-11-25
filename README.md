for this exercise I created a separated enviroment to install the packages and run the application with uvicorn with the next commands:

1. in the root folder of the project run:

   - python -m venv venv
   - venv/Scripts/activate
     this creates a separated enviroment and activates it, to be sure that you are in the separated enviroment at the start of the command line appears "(venv)"

2. after installing the packages, and configuring the basic server, run:

   - uvicorn app.main:app --reload
     this runs the server and the --reload flag allows the server to reload automatically when you make changes to the code

3. remenber this is usin dotenv so you need to create a .env file in the root folder of the project with the next variables:
   - USUARIO
   - PASSWORD
   - HOST
   - PORT
   - DATABASE_NAME

installed packages:

- fastapi
- python-dotenv
- sqlalchemy
- pymysql
- cryptography
- uvicorn
- pydantic

NOTE: a little reminder for future python projects use the command ->"pip install -r requirements.txt" to list the packages and manage the versions or look for Poetry in python that is like npm in js
