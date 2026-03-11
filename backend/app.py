from flask import Flask 
from application.config import LocalDevelopmentConfig
from application.database import db 
from application.models import User 
from application.security import jwt
from werkzeug.security import generate_password_hash 
from flask_cors import CORS
from application.celery_init import celery_init_app
from celery.schedules import crontab
from application.cache import cache

app = None 

def create_app():
    app = Flask(__name__)
    app.config.from_object(LocalDevelopmentConfig)
    db.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)
    CORS(app)
    app.app_context().push() 
    return app 

app = create_app()

celery = celery_init_app(app)
celery.autodiscover_tasks()

# for monthly report
@celery.on_after_finalize.connect 
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        30.0,
        monthly_report.s(),
        name="monthly report every 30 seconds"
    )
    
    sender.add_periodic_task(
        15.0,
        appointment_reminder.s(),
        name="appointment reminder every 15 seconds"
    )

# for daily reminder
# @celery.on_after_finalize.connect 
# def setup_periodic_tasks(sender, **kwargs):
#     sender.add_periodic_task(
#         crontab(minute = '*/5'),
#         appointment_reminder.s(),
#     )

from application.routes import * 

if __name__ == "__main__":
    db.create_all()
    # Adding  admin manually
    admin_exist = User.query.filter_by(role="admin").first()
    if not admin_exist:
        admin = User(fullname="Navanit", email="navanit@gmail.com", password=generate_password_hash("navanit8"), role="admin")
        db.session.add(admin)
        db.session.commit()
    app.run()

