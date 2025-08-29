# Overview

HungerMoksha is a Flask-based food donation platform that connects food donors with verified NGOs to reduce food waste and fight hunger. The application facilitates the submission of food donation requests by donors and allows NGOs to claim and coordinate pickups. It represents an upgrade from the original "Sahyog" prototype, transitioning from a client-side localStorage system to a full-stack web application with proper authentication, database persistence, and role-based access control.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Template Engine**: Jinja2 templates with Bootstrap 5 for responsive design
- **UI Framework**: Bootstrap 5 with custom CSS implementing a purple-themed design system
- **JavaScript**: Vanilla JavaScript with Bootstrap components for interactivity
- **Responsive Design**: Mobile-first approach with grid-based layouts

## Backend Architecture
- **Framework**: Flask with modular structure separating routes, models, and forms
- **Authentication**: Flask-Login for session management with role-based access (donor, ngo, admin)
- **Form Handling**: Flask-WTF with WTForms for secure form processing and validation
- **Security**: Werkzeug password hashing, CSRF protection, and proxy-aware configuration

## Database Design
- **ORM**: SQLAlchemy with declarative base model
- **Migration System**: Flask-Migrate for schema version control
- **Core Models**:
  - Users table with role-based authentication (donor/ngo/admin)
  - NGO profiles table with verification status tracking
  - Donations table linking donors to NGOs with status management
- **Database Support**: Configurable between SQLite (development) and PostgreSQL/MySQL (production)

## Application Structure
- **Factory Pattern**: Application factory for flexible configuration
- **Blueprint Architecture**: Modular route organization (though not yet implemented in current codebase)
- **Role-Based Dashboards**: Separate interfaces for donors, NGOs, and administrators
- **Status Management**: Donation workflow with states (requested, claimed, completed)

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web framework and core application structure
- **Flask-SQLAlchemy**: Database ORM and model management
- **Flask-Login**: User authentication and session management
- **Flask-Migrate**: Database migration management
- **Flask-WTF**: Form handling and CSRF protection
- **WTForms**: Form validation and rendering
- **Werkzeug**: WSGI utilities and security functions

## Frontend Dependencies
- **Bootstrap 5**: CSS framework for responsive design
- **Font Awesome**: Icon library for UI elements
- **jQuery**: JavaScript library for enhanced interactivity

## Database Options
- **SQLite**: Default development database
- **PostgreSQL**: Recommended production database
- **MySQL**: Alternative production database option

## Deployment Dependencies
- **ProxyFix**: WSGI middleware for reverse proxy deployment
- **Environment Variables**: Configuration management for secrets and database URLs

## Development Tools
- **Python Logging**: Application logging and debugging
- **Werkzeug Development Server**: Local development server