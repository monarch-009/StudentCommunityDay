from datetime import datetime
from flask import Flask, render_template, flash, redirect, url_for, request, send_from_directory, jsonify
from Database.mongo import db
from dotenv import load_dotenv
import os

from flask_login import LoginManager, current_user, login_required

from Models.User import User

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "supersecretkey" )

from Routes.Auth import auth_bp
from Routes.Dashboard import dashboard_bp
from Routes.Admin import admin_bp
from Routes.Gallery import gallery_bp

SITE_ENV = os.getenv("SITE_ENV", "production" )

app.login_manager = LoginManager()
app.login_manager.init_app(app)
app.login_manager.login_view = 'auth.login'

@app.login_manager.user_loader
def load_user(user_id):
    user_data = db.users.find_one({"registration": user_id})
    if user_data:
        return User(
            registration=user_data['registration'],
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            email=user_data['email'],
            number=user_data['number'],
            company=user_data['company'],
            role=user_data['role'],
            access=user_data.get('access', 0),
            uid=user_data['uid']
        )
    return None

routes = [
    auth_bp,
    dashboard_bp,
    admin_bp,
    gallery_bp
]

for route in routes:
    app.register_blueprint(route)

dynamic_routes = db.config.find_one({"_id": "dynamic_routes"})
if dynamic_routes:
    try:
        dynamic_routes = eval(dynamic_routes)
        for route, target in dynamic_routes.items():
            app.add_url_rule(f'/{route}', route, lambda target=target: redirect(target))
    except Exception as e:
        print(f"Error setting up dynamic routes: {e}")

@app.before_request
def before_request():
    if current_user.is_authenticated:
        user = db.users.find_one({"email": current_user.email})
        if user:
            if user.get('blacklist', False):
                return render_template('blacklist.html'), 403
        
@app.route('/')
def index():
    stats = {
        "users": db.users.count_documents({}),
        "announcements": db.announcements.count_documents({}) if "announcements" in db.list_collection_names() else 0,
        "tickets": db.tickets.count_documents({}) if "tickets" in db.list_collection_names() else 0,
    }
    
    # Get event date from config collection
    event_config = db.config.find_one({"_id": "event"}) if "config" in db.list_collection_names() else None
    event_date = event_config.get("date") if event_config else None
    
    return render_template("index.html", stats=stats, event_date=event_date)

@app.route('/firebase-messaging-sw.js')
def sw():
    return send_from_directory('static', 'firebase-messaging-sw.js')

@app.route('/terms')
def terms():
    return render_template("public/tos.html")

@app.route('/privacy')
def privacy():
    return render_template("public/privacy_policy.html")

@app.route('/refund-cancellation')
def refund_cancellation():
    return render_template("public/refund_cancellation.html")

@app.errorhandler(404)
def error_404(error):
    return redirect('/')

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        debug=False if SITE_ENV == "production" else True,
        port=5000
    )

