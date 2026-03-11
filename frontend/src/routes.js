import {createWebHistory, createRouter} from 'vue-router';  
import Home from './components/Home.vue';
import Login from './components/Login.vue';
import Register from './components/Register.vue';
import Admin_dashboard from './components/Admin_dashboard.vue'; 
import Patient_dashboard from './components/Patient_dashboard.vue';
import Add_doctor from './components/Add_doctor.vue';
import Edit_view from './components/Edit_view.vue';
import Doctor_dashboard from './components/Doctor_dashboard.vue';
import Patient_history from './components/Patient_history.vue';
import Department_details from './components/Department_details.vue';
import Doctor_availability from './components/Doctor_availability.vue';
import UpdatePatient_history from './components/UpdatePatient_history.vue';
import ViwePatient_history from './components/ViwePatient_history.vue';
import Doctor_details from './components/Doctor_details.vue';
import Appointment_history from './components/Appointment_history.vue';


const routes = [
    { path: '/', component: Home,
        children: [
            { path: '/login', component: Login},
            { path: '/register', component: Register},
        ]
    },
    { path: '/admin_dashboard', component: Admin_dashboard},
    { path: '/patient_dashboard', component: Patient_dashboard},
    { path: '/add_doctor', component: Add_doctor},
    { path: '/edit/view/:id/:role', name: 'edit_view', component: Edit_view},

    {path: '/doctor_dashboard', component: Doctor_dashboard},
    {path: '/patient_history/:id/:role', name: 'patient_history', component: Patient_history},
    {path: '/department_details/:department_name', name: 'department_details', component: Department_details},
    {path: '/doctor_availability/:id', name: 'doctor_availability', component: Doctor_availability},
    {path: '/update_patient_history/:id', name: 'update_patient_history', component: UpdatePatient_history},
    {path: '/view_patient_history/:patientId/:doctorId', name: 'view_patient_history', component: ViwePatient_history},
    {path: '/doctor_details/:id', name: 'doctor_details', component: Doctor_details},
    {path: '/appointment_history/:id', name: 'appointment_history', component: Appointment_history},


];

const router = createRouter({
    history: createWebHistory(),
    routes,
});

export default router;