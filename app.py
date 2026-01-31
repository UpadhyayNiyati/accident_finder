# from flask import Flask
# from flask_cors import CORS
# from flask_sqlalchemy import SQLAlchemy
# from flask_migrate import Migrate
# from flask_jwt_extended import JWTManager
# import os
# from dotenv import load_dotenv

# load_dotenv()

# app = Flask(__name__)
# CORS(app)

# database_uri = os.getenv("DATABASE_URI")
# if not database_uri:
#     raise RuntimeError("DATABASE_URI not found. Check your .env file!")

# print("👉 Connected DB:", database_uri)

# app.config["SQLALCHEMY_DATABASE_URI"] = database_uri
# app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
# app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_recycle": 280}

# # ✅ Create db WITHOUT app
# db = SQLAlchemy()
# migrate = Migrate()
# jwt = JWTManager()

# # ✅ Bind extensions
# db.init_app(app)
# migrate.init_app(app, db)
# jwt.init_app(app)

# # ✅ Import models AFTER db is ready
# import models

# with app.app_context():
#     print("👉 Loaded tables:", db.metadata.tables.keys())
#     db.create_all()
#     print("✅ Tables created successfully!")

# if __name__ == "__main__":
#     app.run(debug=True)

from flask import Flask , jsonify , request
#from architect_mngmnt_app.models import db
from models import db , User
from dotenv import load_dotenv
from flask_jwt_extended import jwt_required , create_access_token , get_jwt_identity , JWTManager
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

# from flask_bcrypt import Bcrypt 
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
# app.config['ALLOWED_EXTENSIONS'] = ALLOWED_EXTENSIONS


SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT"))
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")


#configure the app
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URI')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_recycle':280
}

#Add JWT Configuration
app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY')
jwt = JWTManager(app)

db.init_app(app)

# Initialize Flask-Migrate after initializing the app and db
migrate = Migrate(app, db)
# bcrypt = Bcrypt(app)


from auth.auth import auth_bp
app.register_blueprint(auth_bp)

# app.register_blueprint(auth_bp, url_prefix='/auth')

#create tables
with app.app_context():
    db.create_all()
    print("✅ Tables created successfully!")


if __name__ == "__main__":
    app.run(debug = True)