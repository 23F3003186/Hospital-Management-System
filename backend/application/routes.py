from flask_restful import Api
from flask import request, send_from_directory
from flask import current_app as app
from .resources import (
    PatientRegister,
    Login,
    AdminDashboardResource,
    SearchResource,
    DoctorResource,
    BlacklistUserResource,
    AppointmentResource,
    DepartmentResource,
    DoctorAvailabilityResource,
    PatientAppointmentResource,
    TreatmentResource,
    TreatmentListResource,
    AppointmentHistoryResource
)
from celery.result import AsyncResult
from .task import csv_report

api = Api(app)

api.add_resource(PatientRegister, "/register/patient")
api.add_resource(Login, "/login")

api.add_resource(AdminDashboardResource, "/admin_dashboard")

api.add_resource(SearchResource, "/search")

api.add_resource(DoctorResource, "/doctor/details")

api.add_resource(BlacklistUserResource, "/blacklist_user")

api.add_resource(AppointmentResource, "/appointment/details")

api.add_resource(DepartmentResource, "/department/details")

api.add_resource(DoctorAvailabilityResource, "/doctor/availability")

api.add_resource(PatientAppointmentResource, "/patient/appointment")

api.add_resource(TreatmentResource, "/treatment")

api.add_resource(TreatmentListResource, "/treatment/history")

api.add_resource(AppointmentHistoryResource, "/appointment/history")



@app.route("/export_csv", methods=["GET"])
def export_csv():
    patient_id = request.args.get("patientId")
    doctor_id = request.args.get("doctorId")

    result = csv_report.delay(patient_id, doctor_id)

    return {
        "task_id": result.id,
        "result": result.result
    }

# @app.route('/csv_result')
# def csv_result():
#     result_id = request.args.get("id")

#     res = AsyncResult(result_id)

#     # return {
#     #     "filename": res.result
#     # }

#     return send_from_directory('static', res.result)

@app.route('/csv_result')
def csv_result():
    result_id = request.args.get("id")
    res = AsyncResult(result_id)

    if res.state != "SUCCESS":
        return {"state": res.state}

    return {
        "state": "SUCCESS",
        "filename": res.result
    }

@app.route("/download_csv")
def download_csv():
    filename = request.args.get("filename")
    return send_from_directory("static", filename, as_attachment=True)