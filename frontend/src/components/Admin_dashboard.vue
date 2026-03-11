<script>
import axios from 'axios';
export default {
  data() {
    return {
      token: "",
      role: "",
      error: "",
      user: {
        fullname: ""
      },
      patients: [],
      doctors: [],
      appointments: [],
      doctorCount: 0,
      patientCount: 0,
      appointmentCount: 0,
      searchQuery: "",
      patientFound: false,
      doctorFound: false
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
      if (token && role === "admin") {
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
        const response = await axios.get("http://127.0.0.1:5000/admin_dashboard", {
            headers: {
                'Content-Type': 'application/json',
                "Access-Control-Allow-Origin": "*",
                "Authorization": `Bearer ${this.token}`
            }
        });
        console.log(response.data);
        this.user.fullname = response.data.fullname;
        this.doctors = response.data.doctors;
        this.patients = response.data.patients;
        this.appointments = response.data.appointments;
        this.doctorCount = response.data.doctor_count;
        this.patientCount = response.data.patient_count;
        this.appointmentCount = response.data.appointment_count;
        this.doctorFound = true;
        this.patientFound = true;
        } catch (error) {
            alert(error.message);
        }
    },
    async handleSearch() {
      if (!this.searchQuery.trim()) return;
    
      try {
        const response = await axios.get("http://127.0.0.1:5000/search", {
            params: { name: this.searchQuery },
            headers: {
              "Authorization": `Bearer ${this.token}`
            }
        });
    
        console.log(response.data);
    
        this.doctors = response.data.doctors;
        this.patients = response.data.patients;
        if (this.doctors.length > 0) {this.doctorFound = true} else this.doctorFound = false;
        if (this.patients.length > 0) {this.patientFound = true} else this.patientFound = false;
    
      } catch (error) {
          alerta(error.message);
      }
    },

    async deleteUser(id, role) {
      if (!confirm("Are you sure you want to delete this user?")) return;
    
      try {
        let response

        if (role === "doctor"){
          response = await axios.delete("http://127.0.0.1:5000//doctor/details", {
            params: { id },
            headers: { Authorization: `Bearer ${this.token}` }
          });
        }
        else if (role === "patient"){
          response = await axios.delete("http://127.0.0.1:5000/register/patient", {
            params: { id },
            headers: { Authorization: `Bearer ${this.token}` }
          });
        }
    
        alert(response.data.message);
    
        // Refresh data
        this.loadDashboard_data();
    
      } catch (error) {
        alert(error.response.data.message);
      }
    },
    
    async blacklistUser(id, role) {
      try {
        const response = await axios.put("http://127.0.0.1:5000/blacklist_user", null, {
          params: { id, role },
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
              <div class="search-container">
                <input type="text" placeholder="Search doctor, patient..." v-model="searchQuery" />
                <button @click="handleSearch" class="btn primary-btn">Search</button>
              </div>
            </li>
            <li>
              <router-link to="/add_doctor" class="btn outline-btn">Add Doctor</router-link>
            </li>
            <li>
              <button class="btn danger-btn" @click="logout">Logout</button>
            </li>
          </ul>
        </nav>
      </header>

      <main>
        <section class="section-box">
          <header class="section-header">
            <h2>Registered Doctors</h2>
            <span class="count">Total: {{ doctorCount }}</span>
          </header>
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Department</th>
                  <th>Experience</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody v-if="doctorFound">
                <tr v-for="doc in doctors" :key="doc.id">
                  <td>{{ doc.name }}</td>
                  <td>{{ doc.email }}</td>
                  <td>{{ doc.department }}</td>
                  <td>{{ doc.experience }} yrs</td>
                  <td>
                    <router-link :to="{ name: 'edit_view', params: { id: doc.doc_id, role: doc.role } }" class="action-btn outline-btn">Edit</router-link>
                    <button @click="deleteUser(doc.user_id, doc.role)" class="action-btn danger-btn">Delete</button>
                    <button @click="blacklistUser(doc.user_id, doc.role)" class="action-btn black-btn">{{ doc.blacklisted ? 'Unblacklist' : 'Blacklist' }}</button>
                  </td>
                </tr>
              </tbody>
              <tbody v-else>
                <tr>
                  <td colspan="5">No doctors with this name found</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="section-box">
          <header class="section-header">
            <h2>Registered Patients</h2>
            <span class="count">Total: {{ patientCount }}</span>
          </header>
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Address</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody v-if="patientFound">
                <tr v-for="p in patients" :key="p.id">
                  <td>{{ p.name }}</td>
                  <td>{{ p.email }}</td>
                  <td>{{ p.address }}</td>
                  <td>
                    <router-link :to="{ name: 'edit_view', params: { id: p.patient_id, role: p.role } }" class="action-btn outline-btn">Edit</router-link>
                    <button @click="deleteUser(p.user_id, p.role)" class="action-btn danger-btn">Delete</button>
                    <button @click="blacklistUser(p.user_id, p.role)" class="action-btn black-btn">{{ p.blacklisted ? 'Unblacklist' : 'Blacklist' }}</button>
                  </td>
                </tr>
              </tbody>
              <tbody v-else>
                <tr>
                  <td colspan="5">No patients with this name found</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="section-box">
          <header class="section-header">
            <h2>Upcoming Appointments</h2>
            <span class="count">Total: {{ appointmentCount }}</span>
          </header>
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Patient</th>
                  <th>Doctor</th>
                  <th>Department</th>
                  <th>Date</th>
                  <th>Patient History</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="a in appointments" :key="a.id">
                  <td>{{ a.patient }}</td>
                  <td>{{ a.doctor }}</td>
                  <td>{{ a.department }}</td>
                  <td>{{ a.date }}</td>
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

</style>
