from flask import request
from flask_restful import Resource, reqparse
from .database import db
from .models import User, Doctor, Patient, Appointment, Department, Treatment, Availability
from flask_jwt_extended import create_access_token, jwt_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, timedelta
from .cache import cache



def role_required(required_role):
    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            if current_user.role != required_role:
                return {"message": "You are not authorized to access this resource."}, 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator



class Login(Resource):

    parser = reqparse.RequestParser()
    parser.add_argument("email", type=str, required=True)
    parser.add_argument("password", type=str, required=True)

    def post(self):
        data = Login.parser.parse_args()

        user = User.query.filter_by(email=data["email"]).first()

        if not user:
            return {"message": "Invalid email"}, 400

        if not check_password_hash(user.password, data["password"]):
            return {"message": "Invalid password"}, 400
        
        # check blacklist depending on role
        if user.role == "doctor":
            doctor = Doctor.query.filter_by(user_id=user.id).first()
            if doctor and doctor.blacklisted:
                return {"message": "You are blacklisted"}, 400
        
        elif user.role == "patient":
            patient = Patient.query.filter_by(user_id=user.id).first()
            if patient and patient.blacklisted:
                return {"message": "You are blacklisted"}, 400

        access_token = create_access_token(identity=user)

        return {
            "message": "Login successful",
            "token": access_token,
            "role": user.role
        }, 200


class PatientRegister(Resource):

    post_parser = reqparse.RequestParser()
    post_parser.add_argument("fullname", type=str, required=True)
    post_parser.add_argument("email", type=str, required=True)
    post_parser.add_argument("password", type=str, required=True)
    post_parser.add_argument("age", type=int)
    post_parser.add_argument("gender", type=str)
    post_parser.add_argument("contact", type=str)
    post_parser.add_argument("address", type=str)

    put_parser = reqparse.RequestParser()
    put_parser.add_argument("id", type=int, required=True)
    put_parser.add_argument("fullname", type=str)
    put_parser.add_argument("email", type=str)
    put_parser.add_argument("age", type=int)
    put_parser.add_argument("gender", type=str)
    put_parser.add_argument("contact", type=str)
    put_parser.add_argument("address", type=str)

    def post(self):
        data = PatientRegister.post_parser.parse_args()

        if User.query.filter_by(email=data["email"]).first():
            return {"message": "User with this email already exists"}, 400

        hashed = generate_password_hash(data["password"])

        user = User(
            fullname=data["fullname"],
            email=data["email"],
            password=hashed,
        )

        db.session.add(user)
        db.session.commit()

        patient = Patient(
            user_id=user.id,
            age=data.get("age"),
            gender=data.get("gender"),
            contact=data.get("contact"),
            address=data.get("address")
        )

        db.session.add(patient)
        db.session.commit()

        return {"message": "Patient registered successfully!"}, 201
    
    @jwt_required()
    def get(self):
        patient_id = request.args.get("id")

        if not patient_id:
            return {"message": "Patient ID is required"}, 400

        patient = Patient.query.get(patient_id)
        if not patient:
            return {"message": "User not found"}, 404

        user = patient.user

        return {
            "patient": {
                "user_id": user.id,
                "patient_id": patient.id,
                "fullname": user.fullname,
                "email": user.email,
                "age": patient.age,
                "gender": patient.gender,
                "contact": patient.contact,
                "address": patient.address
            }
        }, 200

    @jwt_required()
    def put(self):
        data = PatientRegister.put_parser.parse_args()
        
        patient_id = data["id"]   
        patient = Patient.query.get(patient_id)
        if not patient:
            return {"message": "User not found"}, 404

        if data["fullname"]:
            patient.user.fullname = data["fullname"]
        if data["email"]:
            patient.user.email = data["email"]
        if data["age"]:
            patient.age = data["age"]
        if data["gender"]:
            patient.gender = data["gender"]
        if data["contact"]:
            patient.contact = data["contact"]
        if data["address"]:
            patient.address = data["address"]

        db.session.commit()

        return {"message": "Patient details updated successfully!"}, 200
    
    @role_required("admin")
    def delete(self):
    
        user_id = request.args.get("id")
    
        patient = Patient.query.filter_by(user_id=user_id).first()
    
        if not patient:
            return {"message": "Doctor not found"}, 404
    
        patient.blacklisted = True
    
        db.session.commit()
    
        return {"message": "Doctor deactivated successfully"}, 200


class AdminDashboardResource(Resource):
    @role_required("admin")
    @cache.cached(timeout=60)
    def get(self):
        # total counts
        doctor_count = Doctor.query.count()
        patient_count = Patient.query.count()
        appointment_count = Appointment.query.count()

        # doctor list
        doctors = Doctor.query.all()
        doctor_list = []
        for d in doctors:
            doctor_list.append({
                "doc_id": d.id,
                "user_id": d.user_id,
                "name": d.user.fullname if d.user else None,
                "email": d.user.email if d.user else None,
                "department": d.department.name if d.department else None,
                "experience": d.experience,
                "blacklisted": d.blacklisted,
                "role": d.user.role
            })

        # patient list
        patients = Patient.query.all()
        patient_list = []
        for p in patients:
            patient_list.append({
                "patient_id": p.id,
                "user_id": p.user_id,
                "name": p.user.fullname if p.user else None,
                "email": p.user.email if p.user else None,
                "address": p.address,
                "blacklisted": p.blacklisted,
                "role": p.user.role
            })

        # appointments list
        appointments = Appointment.query.filter(
            Appointment.status == True
        ).order_by(
            Appointment.date.desc()
        ).all()

        appointment_list = []
        for a in appointments:
            appointment_list.append({
                "id": a.id,
                "patient_id": a.patient_id,
                "doctor_id": a.doctor_id,
                "patient": a.patient.user.fullname if a.patient and a.patient.user else None,
                "doctor": a.doctor.user.fullname if a.doctor and a.doctor.user else None,
                "department": a.doctor.department.name if a.doctor and a.doctor.department else None,
                "date": a.date.strftime("%d-%m-%Y") if a.date else None
            })

        # final response
        return {
            "fullname": current_user.fullname,
            "doctor_count": doctor_count,
            "patient_count": patient_count,
            "appointment_count": appointment_count,
            "doctors": doctor_list,
            "patients": patient_list,
            "appointments": appointment_list
        }, 200
    

class SearchResource(Resource):
    @role_required("admin")
    @cache.cached(timeout=60)
    def get(self):
        query = request.args.get("name", "").strip().lower()

        if not query:
            return {"message": "Query cannot be empty"}, 400
        
        doctors = Doctor.query.join(User).filter(
            User.fullname.ilike(f"%{query}%")
        ).all()

        doctor_results = []
        for d in doctors:
            doctor_results.append({
                "doc_id": d.id,
                "user_id": d.user_id,
                "name": d.user.fullname,
                "email": d.user.email,
                "department": d.department.name if d.department else None,
                "experience": d.experience,
                "blacklisted": d.blacklisted,
                "role": d.user.role
            })

        patients = Patient.query.join(User).filter(
            User.fullname.ilike(f"%{query}%")
        ).all()

        patient_results = []
        for p in patients:
            patient_results.append({
                "patient_id": p.id,
                "user_id": p.user_id,
                "name": p.user.fullname,
                "email": p.user.email,
                "address": p.address,
                "blacklisted": p.blacklisted,
                "role": p.user.role
            })

        return {
            "doctors": doctor_results,
            "patients": patient_results
        }, 200


class DoctorResource(Resource):

    post_parser = reqparse.RequestParser()
    post_parser.add_argument("fullname", type=str, required=True)
    post_parser.add_argument("email", type=str, required=True)
    post_parser.add_argument("password", type=str, required=True)
    post_parser.add_argument("department", type=str, required=True)
    post_parser.add_argument("dpt_desc", type=str)
    post_parser.add_argument("specialization", type=str)
    post_parser.add_argument("phone", type=str)
    post_parser.add_argument("experience", type=int)
    post_parser.add_argument("about", type=str)  

    put_parser = reqparse.RequestParser()
    put_parser.add_argument("id", type=int, required=True)
    put_parser.add_argument("fullname", type=str)
    put_parser.add_argument("email", type=str)
    put_parser.add_argument("department", type=str)
    put_parser.add_argument("dpt_desc", type=str)
    put_parser.add_argument("specialization", type=str)
    put_parser.add_argument("phone", type=str)
    put_parser.add_argument("experience", type=int)
    put_parser.add_argument("about", type=str)

    @role_required("admin")
    def post(self):
        data = DoctorResource.post_parser.parse_args()

        if User.query.filter_by(email=data["email"]).first():
            return {"message": "Doctor with this email already exists"}, 400

        hashed = generate_password_hash(data["password"])

        user = User(
            fullname=data["fullname"],
            email=data["email"],
            password=hashed,
            role="doctor"
        )
        db.session.add(user)
        db.session.commit()

        dept = Department.query.filter_by(name = data["department"]).first()
        
        if not dept:
            dept = Department(
                name=data["department"],
                description=data["dpt_desc"]
            )
            db.session.add(dept)
            db.session.commit()


        doctor = Doctor(
            user_id=user.id,
            department_id=dept.id,
            specialization=data.get("specialization"),
            phone=data.get("phone"),
            experience=data.get("experience"),
            about=data.get("about")
        )

        db.session.add(doctor)
        db.session.commit()

        return {"message": "Doctor created successfully!"}, 201
    
    @jwt_required()
    @cache.cached(timeout=60)
    def get(self):
        id = request.args.get("id")
        if not id:
            return {"message": "User ID is required"}, 400

        doctor = Doctor.query.get(id)
        if not doctor:
            return {"message": "User not found"}, 404

        return {
            "doctor": {
                "doc_id": doctor.id,
                "user_id": doctor.user_id,
                "fullname": doctor.user.fullname,
                "email": doctor.user.email,
                "department": doctor.department.name,
                "dpt_desc": doctor.department.description,
                "specialization": doctor.specialization,
                "phone": doctor.phone,
                "experience": doctor.experience,
                "about": doctor.about
            }
        }, 200

    @role_required("admin")
    def put(self):
        data = DoctorResource.put_parser.parse_args()

        doc_id = data["id"]
        doctor = Doctor.query.get(doc_id)
        if not doctor:
            return {"message": "User not found"}, 404

        if data["fullname"]:
            doctor.user.fullname = data["fullname"]
        if data["email"]:
            existing = User.query.filter_by(email=data["email"]).first()
        
            if existing and existing.id != doctor.user_id:
                return {"message": "Email already in use"}, 400
        
            doctor.user.email = data["email"]
        if data["department"]:
            dept = Department.query.filter_by(name=data["department"]).first()
    
            if not dept:
                dept = Department(
                    name=data["department"],
                    description=data["dpt_desc"]
                )
                db.session.add(dept)
                db.session.commit()
    
            doctor.department_id = dept.id
        if data["specialization"]:
            doctor.specialization = data["specialization"]
        if data["phone"]:
            doctor.phone = data["phone"]
        if data["experience"]:
            doctor.experience = data["experience"]
        if data["about"]:
            doctor.about = data["about"]

        db.session.commit()

        return {"message": "Doctor updated successfully!"}, 200

    
    @role_required("admin")
    def delete(self):
    
        user_id = request.args.get("id")
    
        doctor = Doctor.query.filter_by(user_id=user_id).first()
    
        if not doctor:
            return {"message": "Doctor not found"}, 404
    
        doctor.blacklisted = True
    
        db.session.commit()
    
        return {"message": "Doctor deactivated successfully"}, 200
    

class BlacklistUserResource(Resource):
    @role_required("admin")
    def put(self):
        user_id = request.args.get("id")
        role = request.args.get("role")

        if not user_id or not role:
            return {"message": "ID and role required"}, 400

        if role == "doctor":
            doctor = Doctor.query.filter_by(user_id=user_id).first()
            if not doctor:
                return {"message": "Doctor not found"}, 404
            doctor.blacklisted = not doctor.blacklisted
            db.session.commit()
            return {"message": "Doctor blacklist status updated"}, 200

        elif role == "patient":
            patient = Patient.query.filter_by(user_id=user_id).first()
            if not patient:
                return {"message": "Patient not found"}, 404
            patient.blacklisted = not patient.blacklisted
            db.session.commit()
            return {"message": "Patient blacklist status updated"}, 200

        return {"message": "Invalid role"}, 400



class DoctorAvailabilityResource(Resource):

    @jwt_required()
    @cache.cached(timeout=60)
    def get(self):
        doctor_UserId = request.args.get("doctor_UserId")
        if not doctor_UserId:
            return {"message": "Doctor ID is required"}, 400
        
        doctor = Doctor.query.filter_by(user_id=doctor_UserId).first()
        if not doctor:
            return {"message": "Doctor not found"}, 404

        doctor_id = doctor.id

        avail = Availability.query.filter_by(doctor_id=doctor_id).all()

        availability = []
        for a in avail:
            availability.append({
                "date": a.date.strftime("%Y-%m-%d"),
                "time": a.time
            })

        return {
            "user_id": current_user.id,
            "availability": availability
            }, 200

    @role_required("doctor")
    def post(self):
        doctor_UserId = request.args.get("doctor_UserId")

        doctor = Doctor.query.filter_by(user_id=doctor_UserId).first()
        doctor_id = doctor.id

        if not doctor_id:
            return {"message": "Doctor ID is required"}, 400
    
        slots = request.get_json()
    
        if not isinstance(slots, list):
            return {"message": "Invalid format"}, 400
    
        # PROCESS EACH UPDATED SLOT
        for item in slots:
            date_str = item.get("date")
            time_str = item.get("time")
            hasRemove = item.get("hasRemove", False)
    
            # convert date string to datetime object
            try:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            except:
                return {"message": "Invalid date format"}, 400
    
            # Check if slot already exists
            existing = Availability.query.filter_by(
                doctor_id=doctor_id,
                date=date_obj,
                time=time_str
            ).first()
    
            # If exists → DELETE (toggle OFF)
            if existing and hasRemove:
                db.session.delete(existing)
    
            # If not exists → ADD (toggle ON)
            else:
                if existing:
                    continue

                if hasRemove:
                    continue
                
                new_slot = Availability(
                    doctor_id=doctor_id,
                    date=date_obj,
                    time=time_str
                )
                db.session.add(new_slot)
    
        db.session.commit()
        return {"message": "Availability updated"}, 200


class AppointmentResource(Resource):

    parser = reqparse.RequestParser()
    parser.add_argument("patient_UserId", type=int, required=True)
    parser.add_argument("doctor_UserId", type=int, required=True)
    parser.add_argument("date", type=str, required=True)
    parser.add_argument("time", type=str, required=True)
    parser.add_argument("status", type=bool, required=True)

    put_parser = reqparse.RequestParser()
    put_parser.add_argument("status", type=bool)
    put_parser.add_argument("marked", type=bool)

    @role_required("patient")
    def post(self):
        data = AppointmentResource.parser.parse_args()


        # Convert date string to datetime object
        try:
            date_obj = datetime.strptime(data["date"], "%Y-%m-%d")
        except ValueError:
            return {"message": "Invalid date format. Use YYYY-MM-DD"}, 400
        
        patient = Patient.query.filter_by(user_id=data["patient_UserId"]).first()
        doctor = Doctor.query.filter_by(user_id=data["doctor_UserId"]).first()

        # checking is there alredy booked appointment in this week or not, if booked then update with new one 
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        next_7_days = today + timedelta(days=7)

        appointments = (
            Appointment.query
            .join(Patient)
            .filter(
                Appointment.patient_id == patient.id,
                Appointment.doctor_id == doctor.id,
                Appointment.date >= today,
                Appointment.date <= next_7_days,
                Appointment.status == True,
                Patient.blacklisted == False
            )
            .all()
        )

        for a in appointments:
            if a.date == date_obj and a.time == data["time"]:
                return {"message": "Appointment already booked"}, 400
            
            db.session.delete(a)

        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor.id,
            date=date_obj,
            time=data["time"],
            status=data["status"]
        )

        db.session.add(appointment)
        db.session.commit()

        return {"message": "Appointment created successfully!"}, 201

    @jwt_required()
    @cache.cached(timeout=60)
    def get(self):
        id = current_user.id
        role = current_user.role


        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        next_7_days = today + timedelta(days=7)

        appointments = []
        user_role_id = None
    
        if role == "doctor": 
            # FIXED: Get the doctor record first, use doctor.id instead of user_id
            doctor_obj = Doctor.query.filter_by(user_id=id).first()
            user_role_id = doctor_obj.id
            if doctor_obj:
                appointments = (
                    Appointment.query
                    .join(Patient)
                    .filter(
                        Appointment.doctor_id == doctor_obj.id,
                        Appointment.date >= today,
                        Appointment.date <= next_7_days,
                        Appointment.status == True,
                        Patient.blacklisted == False
                    )
                    .all()
                )
        
        elif role == "patient":
            # FIXED: Get the patient record first, use patient.id instead of user_id
            patient_obj = Patient.query.filter_by(user_id=id).first()
            user_role_id = patient_obj.id
            if patient_obj:
                appointments = (
                    Appointment.query
                    .join(Doctor)
                    .filter(
                        Appointment.patient_id == patient_obj.id,
                        Appointment.date >= today,
                        Appointment.date <= next_7_days,
                        Appointment.status == True,
                        Doctor.blacklisted == False
                    )
                    .all()
                )
        
        elif role == "admin":
            appointments = (
                Appointment.query
                .join(Doctor)
                .join(Patient)
                .filter(
                    Appointment.status == True,
                    Doctor.blacklisted == False,
                    Patient.blacklisted == False
                )
                .all()
            )

        appointment_list = []
        for a in appointments:
            appointment_list.append({
                "id": a.id,
                "patient_id": a.patient_id,
                "patient_UserId": a.patient.user_id,
                "patient_name": a.patient.user.fullname,
                "patient_age": a.patient.age,
                "patient_gender": a.patient.gender,
                "doctor_name": a.doctor.user.fullname,
                "doctor_id": a.doctor_id,
                "doctor_UserId": a.doctor.user_id,
                "department": a.doctor.department.name,
                "date": a.date.strftime("%d-%m-%Y"),
                "time": a.time,
                "status": a.status,
                "mark_completed": a.mark_completed,
        })
        return {
            "user_id": id,
            "user_role_id": user_role_id,
            "fullname": current_user.fullname,
            "appointments": appointment_list
        }, 200
    
    
    @jwt_required()
    def put(self):
        role = request.args.get("role")
        appointment_id = request.args.get("appointment_id")

        data = AppointmentResource.put_parser.parse_args()

        status = data["status"]
        marked = data["marked"]
        
        appointment = Appointment.query.filter_by(id=appointment_id).first()

        if (appointment.mark_completed == True):
            return {"message": "Appointment already completed"}, 400
        
        if role == "doctor":
            if status is not None:
                appointment.status = status
            if marked is not None:
                appointment.mark_completed = marked
            db.session.commit()
            return {"message": "Appointment updated"}, 200

        elif role == "patient":
            if status is not None:
                appointment.status = status
            db.session.commit()
            return {"message": "Appointment updated"}, 200

        return {"message": "Invalid role"}, 400
    

class PatientAppointmentResource(Resource):

    @jwt_required()
    @cache.cached(timeout=60)
    def get(self):
        appointment_id = request.args.get("id")

        if not appointment_id:
            return {"message": "Appointment ID is required"}, 400

        appointments = Appointment.query.get(int(appointment_id))

        if not appointments:
            return {"message": "Appointment not found"}, 404


        appointment_detail = {
            "id": appointments.id,
            "patient_id": appointments.patient_id,
            "patient_name": appointments.patient.user.fullname,
            "doctor_id": appointments.doctor_id,
            "doctor_name": appointments.doctor.user.fullname,
            "department": appointments.doctor.department.name,
            "date": appointments.date.strftime("%d-%m-%Y"),
            "time": appointments.time
        }
        return {"appointment": appointment_detail}, 200

    


class DepartmentResource(Resource):

    parser = reqparse.RequestParser()
    parser.add_argument("name", type=str, required=True, help="Name is required")
    parser.add_argument("description", type=str, required=True, help="Description is required")

    @role_required("admin")
    def post(self):
        data = DepartmentResource.parser.parse_args()

        department = Department(name=data["name"], description=data["description"])

        db.session.add(department)
        db.session.commit()

        return department, 201
    
    @jwt_required()
    @cache.cached(timeout=60)
    def get(self):
        department_name = request.args.get("department_name")

        if department_name:
            department = Department.query.filter_by(name=department_name).first()

            if not department:
                return {"message": "Department not found"}, 404
            
            dpt_name = department.name
            dpt_desc = department.description
            doctors = []
            for d in department.doctors:
                doctors.append({
                    "id": d.user.id,
                    "doc_id": d.id,
                    "name": d.user.fullname,
                    "email": d.user.email,
                    "experience": d.experience,
                    "blacklisted": d.blacklisted,
                    "role": d.user.role
                })

            return {
                "name": dpt_name,
                "description": dpt_desc,
                "doctors": doctors
            }, 200
        
        departments = Department.query.all()

        department_list = []
        for d in departments:
                department_list.append({
                    "id": d.id,
                    "name": d.name,
                    "description": d.description,
                })
        return {
            "departments": department_list
        }, 200


class TreatmentResource(Resource):

    post_parser = reqparse.RequestParser()
    post_parser.add_argument("visit_type", type=str, required=True)
    post_parser.add_argument("test_done", type=str)
    post_parser.add_argument("diagnosis", type=str)
    post_parser.add_argument("prescription", type=str)
    post_parser.add_argument("medicines", type=str, required=True)

    put_parser = reqparse.RequestParser()
    put_parser.add_argument("visit_type", type=str)
    put_parser.add_argument("test_done", type=str)
    put_parser.add_argument("diagnosis", type=str)
    put_parser.add_argument("prescription", type=str)
    put_parser.add_argument("medicines", type=str)

    @role_required("doctor")
    @cache.cached(timeout=60)
    def get(self):
        appointment_id = request.args.get("appointment_id")

        if not appointment_id:
            return {"message": "Appointment ID is required"}, 400
        
        appointment_id = int(appointment_id)

        treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()

        if not treatment:
            return { "treatment": None }, 200

        return {
            "treatment": {
                "visit_type": treatment.visit_type,
                "test_done": treatment.test_done,
                "diagnosis": treatment.diagnosis,
                "prescription": treatment.prescription,
                "medicines": treatment.medicines  
            }
        }, 200


    @role_required("doctor")
    def post(self):
        appointment_id = request.args.get("appointment_id")

        if not appointment_id:
            return { "message": "Appointment ID is required" }, 400
        
        data = TreatmentResource.post_parser.parse_args()

        treatment = Treatment(
            appointment_id=appointment_id,
            visit_type=data["visit_type"],
            test_done=data["test_done"],
            diagnosis=data["diagnosis"],
            prescription=data["prescription"],
            medicines=data["medicines"]
        )

        db.session.add(treatment)
        db.session.commit()

        return { "message": "Treatment created successfully!" }, 201
    
    @role_required("doctor")
    def put(self):
        appointment_id = request.args.get("appointment_id")

        if not appointment_id:
            return { "message": "Appointment ID is required" }, 400

        treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()

        if not treatment:
            return { "message": "No treatment found. Create with POST first." }, 400

        data = TreatmentResource.put_parser.parse_args()

        if data["visit_type"] is not None:
            treatment.visit_type = data["visit_type"]
    
        if data["test_done"] is not None:
            treatment.test_done = data["test_done"]
    
        if data["diagnosis"] is not None:
            treatment.diagnosis = data["diagnosis"]
    
        if data["prescription"] is not None:
            treatment.prescription = data["prescription"]
    
        if data["medicines"] is not None:
            treatment.medicines = data["medicines"]


        db.session.commit()

        return { "message": "Treatment updated successfully!" }, 200
    

class TreatmentListResource(Resource):
    @jwt_required()
    @cache.cached(timeout=60)
    def get(self):
        patient_id = request.args.get("patientId")
        doctor_id = request.args.get("doctorId")
        if not patient_id and not doctor_id:
            return { "message": "Patient ID or Doctor ID is required" }, 400
        
        patient = Patient.query.get(patient_id)
        doctor = Doctor.query.get(doctor_id)

        if not patient and not doctor:
            return { "message": "Patient or Doctor not found" }, 404

        appointments =(
            Appointment.query.filter(
                Appointment.patient_id == patient_id,
                Appointment.doctor_id == doctor_id
            )
        )  

        if not appointments:
            return { "message": "No appointments found for this patient and doctor" }, 404

        treatment_list = []

        for a in appointments:
            treatment = a.treatment
            if treatment:
                treatment_list.append({
                    "id": a.id,
                    "visit_type": treatment.visit_type,
                    "test_done": treatment.test_done,
                    "diagnosis": treatment.diagnosis,
                    "prescription": treatment.prescription,
                    "medicines": treatment.medicines
                })


        return { 
            "patient_name": patient.user.fullname,
            "doctor_name": doctor.user.fullname,
            "department": doctor.department.name,
            "treatments": treatment_list 
            }, 200
    

class AppointmentHistoryResource(Resource):
    @jwt_required()
    @cache.cached(timeout=60)
    def get(self):
        patient_UserId = request.args.get("id")

        if not patient_UserId:
            return { "message": "Patient ID is required" }, 400
        
        patient = Patient.query.filter_by(user_id=patient_UserId).first()

        if not patient:
            return { "message": "Patient not found" }, 404

        appointments = Appointment.query.filter(
            Appointment.patient_id == patient.id,
            Appointment.status == True
        )

        if not appointments:
            return { "message": "No appointments found for this patient" }, 404
        
        appointment_list = []

        for a in appointments:
            appointment_list.append({
                "id": a.id,
                "patient_id": a.patient_id,
                "doctor_id": a.doctor_id,
                "doctor_name": a.doctor.user.fullname,
                "department": a.doctor.department.name,
                "date": a.date.strftime("%d-%m-%Y")
            })

        return {
            "patient_name": patient.user.fullname,
            "appointments": appointment_list
          }, 200
    