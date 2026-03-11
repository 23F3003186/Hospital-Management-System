<script>
import axios from 'axios';
export default {
  data() {
    return {
      token: "",
      role: "",
      doc_id: "",
      doctor: {},
    };
  },
  mounted() {
    this.loadToken();
    this.doc_id = this.$route.params.id;
    this.loadDoctor();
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

    async loadDoctor() {
      try {
        const response = await axios.get("http://127.0.0.1:5000/doctor/details", {
            params: { id: this.doc_id },
            headers: {
                "Authorization": `Bearer ${this.token}`
            }
        });
        console.log(response.data);
        this.doctor = response.data.doctor;
        } catch (error) {
            alert(error.message);
      }
    },

  },
};
</script>

<template>
  <div class="container">
    <div class="sub-container">
        <h2>{{ doctor.name }}</h2>
        <p>{{ doctor.specialization }}</p>
        <h3>{{ doctor.department }}</h3>
        <h4>{{ doctor.experience }}</h4>
        <p>{{ doctor.description }}</p>
        <div class="btn-box">
            <router-link :to="{name: 'doctor_availability', params: {id: doctor.user_id}}" class="btn primary-btn">Provide Availability</router-link>
            <button @click="$router.go(-1)" class="btn outline-btn">← Back</button>
        </div>
    </div>
  </div>
</template>

<style scoped>
.container {
  width: 600px;
  padding: 20px;
  background: #f5f5f5;
  min-height: 100vh;
  display: flex;
  justify-content: center;
}

.sub-container {
  background: #ffffff;
  margin-top: 30px;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.08);
}
.btn-box {
  display: flex;
  justify-content: space-between;
  margin-top: 20px;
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
