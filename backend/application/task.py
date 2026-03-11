from celery import shared_task
from .models import User, Doctor, Patient, Appointment, Department, Treatment, Availability
from .utils import format_report
from .mail import send_email
import datetime
import csv
import requests #plural
import json


# task 1 - Download CSV report for user.
# User(client) triggered async job

@shared_task(ignore_results = False, name = "download_csv_report")
def csv_report(patient_id, doctor_id):
    doctor = Doctor.query.get(doctor_id)
    patient = Patient.query.get(patient_id)

    doctor_name = doctor.user.fullname
    patient_name = patient.user.fullname
    department = doctor.department.name

    appointments =(
        Appointment.query.filter(
            Appointment.patient_id == patient_id,
            Appointment.doctor_id == doctor_id
        ).all()
    ) 

    treatment_list = []

    for a in appointments:
        treatment = a.treatment
        if treatment:
            treatment_list.append({
                "visit_type": treatment.visit_type,
                "test_done": treatment.test_done,
                "diagnosis": treatment.diagnosis,
                "prescription": treatment.prescription,
                "medicines": treatment.medicines
            })
    csv_file_name = f"teatment_{datetime.datetime.now().strftime("%f")}.csv" #transaction_123456.csv
    with open(f'static/{csv_file_name}', 'w', newline = "") as csvfile:
    # csvfile = open(f'static/{csv_file_name}', 'w', newline = "")
        sr_no = 1
        treatment_csv = csv.writer(csvfile, delimiter = ',')
        treatment_csv.writerow(['Patient Name', patient_name])
        treatment_csv.writerow(['Doctor Name', doctor_name])
        treatment_csv.writerow(['Department', department])
        treatment_csv.writerow(['Sr No.', 'Visit Type', 'Test Done', 'Diagnosis', 'Prescription', 'Medicines'])
        for t in treatment_list:
            this_treatment = [
                sr_no,
                t["visit_type"],
                t["test_done"],
                t["diagnosis"],
                t["prescription"],
                t["medicines"]
            ]
            treatment_csv.writerow(this_treatment)
            sr_no += 1

    return csv_file_name


# task 2 - Monthly report sent via mail for doctor.
# Sheduled job via crontab

@shared_task(ignore_results = False, name = "monthly_report")
def monthly_report():
    users = User.query.filter(User.role == "doctor").all()
    for user in users:
        user_data = {}

        doctor_id = Doctor.query.filter_by(user_id = user.id).first().id
        # today = datetime.date.today()
        # start_date = today - datetime.timedelta(days=30)

        today = datetime.datetime.now()
        start_date = today - datetime.timedelta(days=30)
        appointments =(
            Appointment.query.filter(
                Appointment.doctor_id == doctor_id,
                Appointment.mark_completed == True,
                Appointment.date >= start_date,
                Appointment.date <= today
            ).all()
        )

        total_appointment = len(appointments)

        treatment_list = []

        for a in appointments:
            treatment = a.treatment
            if treatment:
                treatment_list.append({
                    "test_done": treatment.test_done,
                    "diagnosis": treatment.diagnosis,
                    "prescription": treatment.prescription,
                    "medicines": treatment.medicines
                })
        
        user_data['username'] = user.fullname
        user_data['email'] = user.email
        user_data['total_appointment'] = total_appointment
        user_data['treatments'] = treatment_list
        print(user_data)
        print(appointments)
        message = format_report('templates/mail_details.html', user_data)
        send_email(user.email, subject = "Monthly Patient Report - Health Care", message = message)
    return "Monthly reports sent"


# task 3 - Appointment reminder to patient via G-chat webhook.
# Sheduled job via crontab

@shared_task(ignore_results = False, name = "appointment_reminder")
def appointment_reminder():
    today_appointments = Appointment.query.filter(Appointment.date == datetime.date.today()).all()
    
    for appointment in today_appointments:
        patient_id = appointment.patient_id
        patient = Patient.query.get(patient_id)
        patient_name = patient.user.fullname
        doctor_id = appointment.doctor_id
        doctor = Doctor.query.get(doctor_id)
        doctor_name = doctor.user.fullname
        time = appointment.time

        text = f"Hi {patient_name}, Today is your appointment with {doctor_name} at {time}. Please check the app at http://127.0.0.1:5173"
        response = requests.post("https://chat.googleapis.com/v1/spaces/AAQAz7rAlHM/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=3keev9vih06VDfgshjC7SorHSKQVnMuWyDTq7lro_L8", json = {"text": text})
        print(response.status_code)
    return "Message is sent to user"