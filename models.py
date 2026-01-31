# from flask_sqlalchemy import SQLAlchemy
# from datetime import datetime
# from flask_bcrypt import Bcrypt
# from app import db

# db = SQLAlchemy()
# bcrypt = Bcrypt()


# class User(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     username = db.Column(db.String(80), unique=True, nullable=False)
#     email = db.Column(db.String(120), unique=True, nullable=True)
#     password_hash = db.Column(db.String(128), nullable=False)
#     phone_number = db.Column(db.String(20), unique=True, nullable=True)

#from sqlalchemy import SQLAlchemy
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

db = SQLAlchemy()

def generate_uuid():
    return str(uuid.uuid4())

class User(db.Model):
    __tablename__  = 'user'
    user_id = db.Column(db.String(50) , primary_key = True , default = generate_uuid)
    user_name = db.Column(db.String(255) , nullable = False)
    user_email = db.Column(db.String(255) , unique = True , nullable =True)
    user_phone = db.Column(db.String(255) , nullable = False , unique = True)
    user_password = db.Column(db.String(255) , nullable = False)
    created_at = db.Column(db.DateTime , default = datetime.utcnow , nullable = True)


