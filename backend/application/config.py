class Config:
    DEBUG = False
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class LocalDevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///hospital_db.sqlite3'
    JWT_SECRET_KEY = 'Navmad2_project'


SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
EMAIL_USER = 'navneetrai456@gmail.com'
EMAIL_PASSWORD = 'mdyresgfmhqwqnay'