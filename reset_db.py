"""Reset database with new enhanced schema"""
import os
from app import create_app, db
from models import User, NGO, Donation

def reset_database():
    app = create_app()
    
    with app.app_context():
        print("Dropping all tables...")
        db.drop_all()
        
        print("Creating all tables with new schema...")
        db.create_all()
        
        print("Creating default admin user...")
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
        
        print("Database reset completed successfully!")
        print("Admin credentials: admin@hungermoksha.com / admin123")

if __name__ == '__main__':
    reset_database()