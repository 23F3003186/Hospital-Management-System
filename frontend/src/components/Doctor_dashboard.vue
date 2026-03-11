<script>
import axios from 'axios';
export default {
  data() {
    return {
      token: "",
      role: "",
      user: {
        fullname: "",
        user_id: "",
      },
      appointments: [],
      todayAppointments: [],
    };
  },
  mounted() {
    this.loadToken();
    this.loadDashboard_data();
  },
  methods: {
    loadToken() {
      const token = localStorage.getItem("token");
      const role = localStorage.getItem("role");
      if (token && role === "doctor") {
        this.token = token;
        this.role = role;
      } else {
        this.$router.push({
          path: "/login",
          state: { message: "Please login..." },
        });
      }
    },
    async loadDashboard_data() {
      try {
        const response = await axios.get("http://127.0.0.1:5000/appointment/details", {
            headers: {
                'Content-Type': 'application/json',
                "Access-Control-Allow-Origin": "*",
                "Authorization": `Bearer ${this.token}`
            }
        });
        console.log(response.data);
        this.user.user_id = response.data.user_id;
        this.user.fullname = response.data.fullname;
        this.appointments = response.data.appointments;
        
        const today = new Date().toLocaleDateString("en-GB").replace(/\//g, "-");
        this.todayAppointments = this.appointments.filter(a => a.date === today);
               
        } catch (error) {
            alert(error.message);
        }
    },

    async cancleAppointment(role, appointment_id) {
      try {
        const response = await axios.put("http://127.0.0.1:5000/appointment/details", {status: false},{
          params: { role, appointment_id },
          headers: { Authorization: `Bearer ${this.token}` }
        });
    
        alert(response.data.message);
    
        // Refresh data
        this.loadDashboard_data();
    
      } catch (error) {
        alert(error.response.data.message);
      }
    },
    
    async markCompleted(role, appointment_id) {
      try {
        const response = await axios.put("http://127.0.0.1:5000/appointment/details", {marked: true}, {
          params: { role, appointment_id },
          headers: { Authorization: `Bearer ${this.token}` }
        });
    
        alert(response.data.message);
    
        this.loadDashboard_data();
    
      } catch (error) {
        alert(error.response.data.message);
      }
    },


    logout() {
      localStorage.clear();
      this.$router.push('/login');
    },

  },
};
</script>

<template>
  <div class="container">
    <div class="dashboard">
      <header class="dashboard-header">
        <h1 class="dashboard-owner-name">Welcome, {{ user.fullname }}</h1>
        <nav class="dashboard-nav">
          <ul>
            <li>
              <button class="btn danger-btn" @click="logout">Logout</button>
            </li>
          </ul>
        </nav>
      </header>

      <main>
        <section class="section-box">
          <header class="section-header">
            <h2>Upcomming Appointments</h2>
          </header>
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Patient Name</th>
                  <th>Age</th>
                  <th>Gender</th>
                  <th>Patient History</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="a in appointments" :key="a.id">
                  <td>{{ a.patient_name }}</td>
                  <td>{{ a.patient_age }}</td>
                  <td>{{ a.patient_gender }}</td>
                  <td><router-link :to="!a.mark_completed ? { name: 'update_patient_history', params: { id: a.id } } : null" class="action-btn outline-btn">Update history</router-link></td>
                  <td>
                    <button @click="markCompleted( 'doctor', a.id)" class="action-btn black-btn">{{ a.mark_completed ? 'Completed' : 'Not Completed' }}</button>
                    <button @click="cancleAppointment( 'doctor', a.id)" class="action-btn danger-btn">{{ a.status ? "Booked" : "Cancled" }}</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="section-box">
          <header class="section-header">
            <h2>Assigned Patients</h2>
          </header>
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Patient Name</th>
                  <th>Age</th>
                  <th>Gender</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="p in todayAppointments" :key="p.id">
                  <td>{{ p.patient_name }}</td>
                  <td>{{ p.patient_age }}</td>
                  <td>{{ p.patient_gender }}</td>
                  <td>
                    <router-link :to="{ name: 'view_patient_history', params: { patientId: p.patient_id, doctorId: p.doctor_id } }" class="action-btn outline-btn">View</router-link>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section v-if="user.user_id" class="availability-btn-box">
          <router-link :to="{name: 'doctor_availability', params: {id: user.user_id}}" class="btn primary-btn">Provide Availability</router-link>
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
