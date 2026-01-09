import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-secret-12345'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///personnel.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'static/uploads'
