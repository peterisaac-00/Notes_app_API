from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User (UserMixin,db.Model):
    id = db.Column (db.Integer, primary_key=True)
    username = db.Column(db.String(20), unique=True, nullable=False)
    Password = db.Column (db.String(60))

class Note (db.Model):
    id = db.Column (db.Integer, primary_key=True)
    title = db.Column (db.String(100))
    content = db.Column (db.Text)
    user_id = db.Column (db.Integer, db.ForeignKey('user.id'))


