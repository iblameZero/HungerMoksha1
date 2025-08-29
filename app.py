import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from flask_login import LoginManager
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

# Initialize extensions
db = SQLAlchemy(model_class=Base)
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.secret_key = os.environ.get("SESSION_SECRET", "dev-secret-key-change-in-production")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///hungermoksha.db")
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_recycle": 300,
        "pool_pre_ping": True,
    }
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    
    # For deployment behind proxy
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Login manager configuration
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    with app.app_context():
        # Import models to ensure they're registered
        from models import User, Donation, NGO
        
        # Create tables
        db.create_all()
        logging.info("Database tables created")
        
        # Create default admin user if it doesn't exist
        try:
            admin = User.query.filter_by(email='admin@hungermoksha.com').first()
            if not admin:
                from werkzeug.security import generate_password_hash
                admin = User()
                admin.username = 'admin'
                admin.full_name = 'System Administrator'
                admin.email = 'admin@hungermoksha.com'
                admin.phone = '+91-9999999999'
                admin.password_hash = generate_password_hash('admin123')
                admin.role = 'admin'
                admin.verified = True
                db.session.add(admin)
                db.session.commit()
                logging.info("Default admin user created")
        except Exception as e:
            logging.info(f"Error creating admin user (this is normal on first run): {e}")
            # Continue without admin user for now
    
    return app

# Create app instance
app = create_app()

@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))