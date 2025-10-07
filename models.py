from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# class Ping(db.Model):
#     id = db.Column(db.Integer, primary_key=True)
#     message = db.Column(db.String(50), nullable=False)

class USER(db.Model):
   id = db.Column(db.Integer, primary_key=True)
   first_name = db.Column(db.String(100), nullable = False)
   last_name = db.Column(db.String(100), nullable = False)
   email = db.Column(db.String(100), unique = True, nullable = False)
   password = db.Column(db.Text, nullable = False)
   status = db.Column(db.String(50), nullable = False)

class ADMIN(db.Model):
   admin_id = db.Column(db.Integer, primary_key=True)
   admin_firstname = db.Column(db.String(100), nullable = False)
   admin_lastname = db.Column(db.String(100), nullable = False)
   admin_email = db.Column(db.String(100), unique = True, nullable = False)
   admin_password = db.Column(db.Text, nullable = False)
   status = db.Column(db.String(50), nullable = False)