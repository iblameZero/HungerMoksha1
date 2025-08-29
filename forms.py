from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, FloatField, DateField, TextAreaField, SubmitField, IntegerField, HiddenField
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange, Optional
from datetime import datetime, date, timedelta

# Food type choices
FOOD_TYPES = [
    ('cooked_meals', 'Cooked Meals'),
    ('packaged_food', 'Packaged Food Items'),
    ('fresh_groceries', 'Fresh Groceries'),
    ('fruits_vegetables', 'Fruits & Vegetables'),
    ('dairy_products', 'Dairy Products'),
    ('bakery_items', 'Bakery Items'),
    ('beverages', 'Beverages'),
    ('dry_goods', 'Dry Goods (Rice, Pulses, etc.)'),
    ('frozen_items', 'Frozen Items'),
    ('other', 'Other')
]

# Quantity unit choices
QUANTITY_UNITS = [
    ('kg', 'Kilograms (kg)'),
    ('grams', 'Grams (g)'),
    ('liters', 'Liters (L)'),
    ('ml', 'Milliliters (ml)'),
    ('packets', 'Packets'),
    ('boxes', 'Boxes'),
    ('plates', 'Plates/Servings'),
    ('pieces', 'Pieces'),
    ('bags', 'Bags'),
    ('bottles', 'Bottles')
]

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    full_name = StringField('Full Name', validators=[DataRequired(), Length(max=200)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(max=20)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', choices=[('donor', 'Donor'), ('ngo', 'NGO')], validators=[DataRequired()])
    submit = SubmitField('Register')

class DonationForm(FlaskForm):
    donor_name = StringField('Full Name', validators=[DataRequired(), Length(max=100)])
    donor_phone = StringField('Phone Number', validators=[DataRequired(), Length(max=20)])
    
    # Location fields
    pickup_address = TextAreaField('Pickup Address', validators=[DataRequired()], 
                                  render_kw={"rows": 3, "placeholder": "Enter full address or use location detection"})
    latitude = HiddenField('Latitude')
    longitude = HiddenField('Longitude')
    
    # Food details with enhanced options
    food_type = SelectField('Food Type', choices=FOOD_TYPES, validators=[DataRequired()])
    food_description = TextAreaField('Food Description', 
                                   render_kw={"rows": 3, "placeholder": "Describe the food items in detail"})
    quantity = FloatField('Quantity', validators=[DataRequired(), NumberRange(min=0.1)])
    quantity_unit = SelectField('Unit', choices=QUANTITY_UNITS, validators=[DataRequired()])
    
    # Date fields with auto-generation
    best_before_date = DateField('Best Before Date', validators=[DataRequired()], 
                                default=lambda: date.today() + timedelta(days=1))
    
    notes = TextAreaField('Additional Notes', 
                         render_kw={"rows": 3, "placeholder": "Any special instructions or notes"})
    submit = SubmitField('Submit Donation Request')

class NGORegistrationForm(FlaskForm):
    name = StringField('NGO Name', validators=[DataRequired(), Length(max=200)])
    registration_number = StringField('Registration Number', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(max=20)])
    address = TextAreaField('Address', validators=[DataRequired()], render_kw={"rows": 3})
    latitude = HiddenField('Latitude')
    longitude = HiddenField('Longitude')
    description = TextAreaField('Description', render_kw={"rows": 4})
    food_types_accepted = TextAreaField('Types of Food You Accept', 
                                      render_kw={"rows": 3, "placeholder": "e.g., Cooked meals, packaged food, fresh groceries"})
    submit = SubmitField('Register NGO')

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired(), Length(max=200)])
    message = TextAreaField('Message', validators=[DataRequired()], render_kw={"rows": 5})
    submit = SubmitField('Send Message')