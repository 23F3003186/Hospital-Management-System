<script>
import axios from 'axios';
export default {
  data() {
    return {
      token: "",
      role: "",
      department_name: "",
      dpt_dsc: "",
      doctors: [],
    };
  },
  mounted() {
    this.loadToken();
    this.department_name = this.$route.params.department_name;
    this.loadDepartment();
  },
  methods: {
    loadToken() {
      const token = localStorage.getItem("token");
      const role = localStorage.getItem("role");
      if (token && role === "patient") {
        this.token = token;
        this.role = role;
      } else {
        this.$router.push({
          path: "/login",
          state: { message: "Please login..." },
        });
      }
    },

    async loadDepartment() {
      try {
        const response = await axios.get("http://127.0.0.1:5000/department/details", {
            params: { department_name: this.department_name },
            headers: {
                "Authorization": `Bearer ${this.token}`
            }
        });
        console.log(response.data);
        this.dpt_dsc = response.data.description;
        this.doctors = response.data.doctors;
        console.log(this.department_name)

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
        <h1 class="dashboard-owner-name">{{ department_name }}</h1>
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
            <h2>Overview</h2>
          </header>
          <div class="table-wrapper">
            <table class="data-table">
              <tbody>
                <tr>
                  <td>{{ dpt_dsc }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="section-box">
          <header class="section-header">
            <h2>Doctor's List</h2>
          </header>
          <div class="table-wrapper">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Doctor Name</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="d in doctors" :key="d.id">
                  <td>{{ d.name }}</td>
                  <td>
                    <router-link :to="{name: 'doctor_availability', params: {id: d.id}}" class="btn primary-btn">Provide Availability</router-link>
                  </td>
                  <td>
                    <router-link :to="{name: 'doctor_details', params: {id: d.doc_id}}" class="btn primary-btn">View Details</router-link>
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
