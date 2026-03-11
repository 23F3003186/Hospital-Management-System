from .database import db
from datetime import datetime


# user model
class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    fullname = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="patient")

    doctor = db.relationship("Doctor", backref="user", uselist=False, )
    patient = db.relationship("Patient", backref="user", uselist=False)


# department model
class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(80), nullable=False, unique=True)
    description = db.Column(db.String(200))

    doctors = db.relationship("Doctor", backref="department", lazy=True)


# doctor model
class Doctor(db.Model):
    __tablename__ = "doctors"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("departments.id"), nullable=False)
    specialization = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    experience = db.Column(db.Integer)
    blacklisted = db.Column(db.Boolean, default=False)
    about = db.Column(db.String(400))

    appointments = db.relationship("Appointment", backref="doctor", lazy=True)
    availability = db.relationship("Availability", backref="doctor", lazy=True)


# patient model
class Patient(db.Model):
    __tablename__ = "patients" 

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    contact = db.Column(db.String(20))
    address = db.Column(db.String(200))
    blacklisted = db.Column(db.Boolean, default=False)

    appointments = db.relationship("Appointment", backref="patient", lazy=True)


# appointment model
class Appointment(db.Model):
    __tablename__ = "appointments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    doctor_id  = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    time = db.Column(db.String(20), nullable=False)
    status = db.Column(db.Boolean, default=False)
    mark_completed = db.Column(db.Boolean, default=False)

    treatment = db.relationship("Treatment", backref="appointment", uselist=False)


# treatment model
class Treatment(db.Model):
    __tablename__ = "treatments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"), unique=True)
    visit_type = db.Column(db.String(20))
    test_done = db.Column(db.String(20))
    diagnosis = db.Column(db.Text)
    prescription = db.Column(db.Text)
    medicines = db.Column(db.Text)


class Availability(db.Model):
    __tablename__ = "availabilities"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctors.id"), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    time = db.Column(db.String(20), nullable=False)