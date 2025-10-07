from flask import Flask, render_template, request, session, redirect, url_for, flash
#import requests
from functools import wraps
from datetime import timedelta
from models import db, USER, ADMIN
from cryptoUtils import encrypt_aes_gcm, decrypt_aes_gcm
from id_generator import generate_code
from config import Config



# Create a flask apps
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mydatabase.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
app.permanent_session_lifetime = timedelta(minutes=5)
app.config.from_object(Config)
app.secret_key = app.config['SECRET_KEY']
admin_key = "access"

# Routing

# @app.route('/test-db')
# def test_db():
#     # Insert a test record
#     test_ping = Ping(message='SQLite is working!')
#     db.session.add(test_ping)
#     db.session.commit()

#     # Retrieve it
#     result = Ping.query.first()
#     return f'Database says: {result.message}'

# @app.route("/", methods = ["GET"])
# def index():
#     if request.method == "POST":
#         session.permanent = True
#         email = request.form.get("email")
#         session["email"] = email
#         flash("Login Successful!")
#         # Validate credentials here
#         return redirect(url_for("dashboard"))
#     else:
#         if "email" in session:
#             flash("Already Logged In!")
#             return redirect(url_for("dashboard"))
        
#         return render_template("sign_in.html")

from flask import Flask, render_template, request, session, redirect, url_for, flash
from functools import wraps
from datetime import timedelta
from models import db, USER
from cryptoUtils import encrypt_aes_gcm, decrypt_aes_gcm
from id_generator import generate_code
from config import Config

# Create a flask app
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mydatabase.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)
app.permanent_session_lifetime = timedelta(minutes=5)
app.config.from_object(Config)
app.secret_key = app.config['SECRET_KEY']
admin_key = "access"

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response

# Decorator to check if user is logged in AND has the required role
def role_required(role, radio_value=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'email' not in session:  # Changed from 'user_id' to 'email'
                flash('Login required', 'error')
                return redirect(url_for('index'))  # Redirect to sign_in

            user_email = session['email']
            user = USER.query.filter_by(email=user_email).first()

            if not user or user.status != role:
                flash('Unauthorized access', 'error')
                return render_template('unauthorized.html', role=role)

            # Check radio button value if provided
            if radio_value is not None and session.get('chosen_radio') != radio_value:
                flash('Unauthorized access based on radio selection', 'error')
                return render_template('unauthorized.html', role=role)

            return f(*args, **kwargs)
        return decorated_function
    return decorator

#------------GET ROUTES-----------------------

@app.route("/sign_up", methods=["GET"])
def sign_up():
    return render_template("sign_up.html")

@app.route("/", methods = ["GET", "POST"])
def index():
    return render_template("sign_in.html")

@app.route("/user_dashboard", methods=["GET"])
@role_required('user', radio_value='user')
def user_dashboard():
    return render_template("user_dashboard.html")

@app.route("/admin_dashboard", methods=["GET"])
@role_required('admin', radio_value='admin')
def admin_dashboard():
    users = USER.query.all()
    return render_template("admin_dashboard.html", users = users)

#------------POST ROUTES-----------------------
@app.route('/decrypt_password/<int:user_id>')
def decrypt_password(user_id):
    
    user = USER.query.get(user_id)

    if user:
        
        decrypted_password = decrypt_aes_gcm(user.password, admin_key) 

        return decrypted_password
    else:
        return 'User not found', 404
    
@app.route('/encrypt_password/<int:user_id>')
def encrypt_password(user_id):

    user = USER.query.get(user_id)

    if user:
        return user.password
    else:
        return 'User not found', 404

@app.route("/sign_in", methods=["POST"])
def sign_in():
    message = None

    email = request.form.get("email")
    password_input = request.form.get("password")
    user_type = request.form.get("user_type")

    user = USER.query.filter_by(email=email).first()


    if user:
        
        decrypted = decrypt_aes_gcm(user.password, admin_key)
        
        if decrypted == password_input:
            session.permanent = True
            session["email"] = email
            session["chosen_radio"] = user_type
            if user_type == 'admin' and user.email == "admin@management.com":
                return redirect(url_for("admin_dashboard"))
            else:
                return redirect(url_for("user_dashboard"))
        else:
            message = "Incorrect password."
    else:
        message = "User not found."


    return render_template("sign_in.html", message=message)


@app.route("/register", methods=["POST"])
def register():

    message = None
    user_status = "user"

    first_name = request.form.get("user_fname", "").strip()
    last_name = request.form.get("user_lname", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "").strip()
    confirm_password = request.form.get("confirm_password", "").strip()

    if email == "admin@management.com":
        user_status = "admin"

    
    if not first_name or not last_name or not password or not email or not confirm_password:
        message = "All fields are required."
        return render_template("sign_up.html", message=message)
    elif confirm_password != password:
        message = "Invalid Password."
        return render_template("sign_up.html", message=message)

    
    existing_user = USER.query.filter_by(email=email).first()

    if existing_user:
        message = "Email is already registered."
        return render_template("sign_up.html", message=message)
    


    mix_code = generate_code()
    blob_mix_code = str(mix_code).encode("utf=8")
    encrypt_password = encrypt_aes_gcm(password.encode("utf=8"), admin_key, blob_mix_code)

    try:
        new_user = USER(
            id = mix_code,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=encrypt_password,
            status=user_status
        )
        db.session.add(new_user)
        db.session.commit()

        
        inserted = USER.query.filter_by(email=email).first()
        if inserted:
            message = "Successfully registered!"
            return redirect(url_for("index", message=message))
        else:
            message = "Registration failed. Please try again."
            
    except Exception as e:
        db.session.rollback()
        message = "Error Please Try Again!"

    return render_template("sign_up.html")
    



@app.route("/logout")
def logout():
    flash("You have been logged out!", "info")
    session.pop("email", None)

    return redirect(url_for("index"))

# @app.route("/users", methods=["GET"])
# def show_users():
#     users = USER.query.all()
#     return render_template("dashboard.html", users=users)
    
    

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # ✅ Now inside the app context
    app.run(debug=True)