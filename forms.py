from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, IntegerField, DateTimeLocalField, DateField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange
from datetime import datetime, date

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', choices=[('donor', 'Donor'), ('ngo', 'NGO')], validators=[DataRequired()])
    submit = SubmitField('Register')

class DonationForm(FlaskForm):
    donor_name = StringField('Full Name', validators=[DataRequired(), Length(max=100)])
    pickup_location = StringField('Pickup Location', validators=[DataRequired(), Length(max=200)])
    pickup_time = DateTimeLocalField('Pickup Time', validators=[DataRequired()], format='%Y-%m-%dT%H:%M')
    meal_type = StringField('Type of Meal', validators=[DataRequired(), Length(max=100)])
    quantity = IntegerField('Quantity (in units)', validators=[DataRequired(), NumberRange(min=1)])
    best_before = DateField('Best Before Date', validators=[DataRequired()])
    notes = TextAreaField('Additional Notes')
    submit = SubmitField('Submit Donation Request')

class NGORegistrationForm(FlaskForm):
    name = StringField('NGO Name', validators=[DataRequired(), Length(max=200)])
    registration_number = StringField('Registration Number', validators=[DataRequired(), Length(max=100)])
    address = TextAreaField('Address', validators=[DataRequired()])
    phone = StringField('Phone Number', validators=[DataRequired(), Length(max=20)])
    description = TextAreaField('Description')
    submit = SubmitField('Register NGO')

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired(), Length(max=200)])
    message = TextAreaField('Message', validators=[DataRequired()])
    submit = SubmitField('Send Message')
