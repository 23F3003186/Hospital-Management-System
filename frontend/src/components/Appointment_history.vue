<script>
import axios from 'axios';
export default {
  data() {
    return {
      token: "",
      role: "",
      
      patient_UserId: "",
      

      patient_name: "",
      appointments: [],
    };
  },

  mounted() {
    this.token = localStorage.getItem("token");
    this.role = localStorage.getItem("role");
    this.patient_UserId = this.$route.params.id;
    this.loadPatient_history();

  },
  methods: {
    async loadPatient_history() {
      try {
        const response = await axios.get("http://127.0.0.1:5000/appointment/history", {
            params: { id: this.patient_UserId },
            headers: {
                "Access-Control-Allow-Origin": "*",
                "Authorization": `Bearer ${this.token}`
            }
        });
        
        console.log(response.data);
        
        this.patient_name = response.data.patient_name;
        this.appointments = response.data.appointments;
               
        } catch (error) {
            alert(error.message);
        }
    },



  },
};
</script>

<template>
  <div class="container">
    <div class="dashboard">
      <header class="dashboard-header">
        <h1 class="dashboard-owner-name">Patient Appointment History</h1>
        <nav class="dashboard-nav">
          <ul>
            <li v-if="role">
              <router-link :to="`/${role}_dashboard`" class="action-btn primary-btn">Back</router-link>
            </li>
          </ul>
        </nav>
      </header>

      <main>
        <section class="section-box">
          <div class="patient-details">
            <h3>Patient Name: {{ patient_name }}</h3>
          </div>
        </section>

        <section class="section-box">
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>S No.</th>
                  <th>Doctor</th>
                  <th>Date</th>
                  <th>Department</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(a,index) in appointments" :key="a.id">
                  <td>{{ index + 1 }}</td>
                  <td>{{ a.doctor_name }}</td>
                  <td>{{ a.date }}</td>
                  <td>{{ a.department }}</td>
                  <td>
                    <router-link :to="{ name: 'view_patient_history', params: { patientId: a.patient_id, doctorId: a.doctor_id } }" class="action-btn outline-btn">View</router-link>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  </div>
</template>

<style scoped>
.container {
  width: 100%;
  padding: 20px;
  background: #f5f5f5;
  min-height: 100vh;
  display: flex;
  justify-content: center;
}

.dashboard {
  width: 95%;
  max-width: 1400px;
  background: #ffffff;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.08);
}

/* HEADER */
.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 20px;
  border-bottom: 2px solid #ebebeb;
}

.dashboard-owner-name {
  font-size: 1.8rem;
  font-weight: 800;
  color: #0b3b57;
}

.dashboard-nav ul {
  list-style: none;
  display: flex;
  align-items: center;
  gap: 20px;
}

/* SEARCH BAR */
.search-container {
  display: flex;
  align-items: center;
  gap: 10px;
}

.search-container input {
  padding: 8px 14px;
  border: 1px solid #ccc;
  border-radius: 20px;
  font-size: 0.9rem;
}

.btn {
  padding: 8px 16px;
  border-radius: 20px;
  cursor: pointer;
  font-weight: 600;
  border: none;
}

.primary-btn {
  background: #1e6aa7;
  color: #fff;
  box-shadow: 0 2px 6px rgba(30,106,167,0.18);
  padding: 10px;
}

.outline-btn {
  background: transparent;
  border: 1px solid #0b3b57;
  color: #0b3b57;
}

.danger-btn {
  background: #d9534f;
  color: white;
}

.black-btn {
  background: #333;
  color: white;
}

/* MAIN SECTIONS */
.section-box {
  background: white;
  margin-top: 30px;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}

.section-header h2 {
  margin: 0;
  font-size: 1.3rem;
  font-weight: 700;
  color: #0b3b57;
}

.count {
  font-weight: 700;
  color: #1e6aa7;
  font-size: 0.95rem;
}

/* TABLE */
.table-wrapper {
  max-height: 220px;   
  overflow-y: auto;      
  border: 1px solid #ddd;
  border-radius: 6px;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th {
  position: sticky;
  top: 0;
  background: #eaf1f7;
  color: #0b3b57;
  padding: 12px;
  text-align: left;
  font-size: 0.95rem;
  font-weight: 700;
  z-index: 10;
}

.data-table td {
  padding: 12px;
  border-top: 1px solid #e5e5e5;
  font-size: 0.9rem;
}

.data-table tr:hover {
  background: #f9fafc;
}

/* ACTION BUTTONS */
.action-btn {
  padding: 6px 12px;
  border-radius: 20px;
  margin-right: 6px;
  font-size: 0.8rem;
  cursor: pointer;
}

.action-btn:last-child {
  margin-right: 0;
}

.availability-btn-box{
  margin-top: 30px;
  padding: 20px;
  border-radius: 12px;
}

</style>
