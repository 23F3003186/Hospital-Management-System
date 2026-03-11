<script>
import axios from "axios";

export default {
  data() {
    return {
      token: "",
      user_role: "",
      isLoading: true,
      edit_view: {
        id: "",
        role: "",
      },
      doctorData: {
        id: "",
        fullname: "",
        email: "",
        department: "",
        dpt_desc: "",
        specialization: "",
        phone: "",
        experience: "",
        about: "",
      },
      patientData: {
        id: "",
        fullname: "",
        email: "",
        age: "",
        gender: "",
        contact: "",
        address: "",
      },
      error: "",
      success: "",
    };
  },

  watch: {
    '$route'() {
      // Reset and reload when route changes
      this.isLoading = true;
      this.edit_view.id = this.$route.params.id;
      this.edit_view.role = this.$route.params.role;
      this.loadEdit_view();
    }
  },

  mounted() {
    this.token = localStorage.getItem("token");
    this.user_role = localStorage.getItem("role");
    if (!this.token) {
      this.$router.push("/login");
      return;
    }
    this.edit_view.id = this.$route.params.id;
    this.edit_view.role = this.$route.params.role;
    this.loadEdit_view();
  },

  methods: {

    async loadEdit_view() {
      this.isLoading = true;
      try {
        if (this.edit_view.role === "doctor"){
            const response = await axios.get("http://127.0.0.1:5000/doctor/details", {
                params: { id: this.edit_view.id },
                headers: {
                  Authorization: `Bearer ${this.token}`,
                },
            });
            
            this.doctorData.id = response.data.doctor.doc_id;
            this.doctorData.fullname = response.data.doctor.fullname;
            this.doctorData.email = response.data.doctor.email;
            this.doctorData.department = response.data.doctor.department;
            this.doctorData.dpt_desc = response.data.doctor.dpt_desc;
            this.doctorData.specialization = response.data.doctor.specialization;
            this.doctorData.phone = response.data.doctor.phone;
            this.doctorData.experience = response.data.doctor.experience;
            this.doctorData.about = response.data.doctor.about;
        }
        else if (this.edit_view.role === "patient"){
            const response = await axios.get("http://127.0.0.1:5000/register/patient", {
                params: { id: this.edit_view.id },
                headers: {
                  Authorization: `Bearer ${this.token}`,
                },
            });

            this.patientData.id = response.data.patient.patient_id;
            this.patientData.fullname = response.data.patient.fullname;
            this.patientData.email = response.data.patient.email;
            this.patientData.age = response.data.patient.age;
            this.patientData.gender = response.data.patient.gender;
            this.patientData.contact = response.data.patient.contact;
            this.patientData.address = response.data.patient.address;
        }

        this.isLoading = false;

      } catch (error) {
        this.error = error.response?.data?.message
        this.isLoading = false;
      }
    },

    async handleUpdate() {
      try {
        this.success = "";
        this.error = "";
        
        if (this.edit_view.role === "doctor"){
            const response = await axios.put("http://127.0.0.1:5000/doctor/details", this.doctorData, {
                headers: {
                  "Content-Type": "application/json",
                  Authorization: `Bearer ${this.token}`,
                },
            });
            this.success = response.data.message;
        }
        else if (this.edit_view.role === "patient"){
            const response = await axios.put("http://127.0.0.1:5000/register/patient", this.patientData, {
                headers: {
                  "Content-Type": "application/json",
                  Authorization: `Bearer ${this.token}`,
                },
            });
            this.success = response.data.message;
        }
      } catch (error) {
        this.error = error.response?.data?.message;
      }
    },

  },
};
</script>

<template>
  <div class="main-container">
    <!-- Loading State -->
    <div v-if="isLoading" class="loading-container">
      <p>Loading...</p>
    </div>

    <!-- Doctor Form -->
    <div v-else-if="edit_view.role === 'doctor'" class="form-container">

      <!-- Header -->
      <div class="header">
        <router-link :to="`/${user_role}_dashboard`" class="back-btn">← Back</router-link>
        <h2>Doctor details</h2>
      </div>

      <!-- Success Message -->
      <p v-if="success" class="success-message">{{ success }}</p>

      <!-- Error Message -->
      <p v-if="error" class="error-message">{{ error }}</p>

      <form @submit.prevent="handleUpdate">
        
        <div class="form-group">
          <label for="name">Name:</label>
          <input type="text" id="name" v-model="doctorData.fullname" required />
        </div>

        <div class="form-group">
          <label for="email">Email:</label>
          <input type="email" id="email" v-model="doctorData.email" required />
        </div>

        <div class="form-group">
          <label for="department">Department:</label>
          <input type="text" id="department" v-model="doctorData.department" required />
        </div>

        <div class="form-group">
          <label for="dpt_desc">Description:</label>
          <input type="text" id="dpt_desc" v-model="doctorData.dpt_desc" />
        </div>

        <div class="form-group">
          <label for="specialization">Specialization:</label>
          <input type="text" id="specialization" v-model="doctorData.specialization" />
        </div>
         
        <div class="form-group">
          <label for="experience">Experience (years):</label>
          <input type="number" id="experience" v-model="doctorData.experience" required/>
        </div>

        <div class="form-group">
          <label for="phone">Phone:</label>
          <input type="number" id="phone" v-model="doctorData.phone"  />
        </div>

        <div class="form-group">
          <label for="about">About:</label>
          <textarea id="about" v-model="doctorData.about"></textarea>
        </div>

        <button type="submit" class="btn primary-btn">Update Doctor</button>
      </form>
    </div>
    
    <!-- Patient Form -->
    <div v-else-if="edit_view.role === 'patient'" class="form-container">

      <!-- Header -->
      <div class="header">
        <router-link :to="`/${user_role}_dashboard`" class="back-btn">← Back</router-link>
        <h2>Patient details</h2>
      </div>

      <!-- Success Message -->
      <p v-if="success" class="success-message">{{ success }}</p>

      <!-- Error Message -->
      <p v-if="error" class="error-message">{{ error }}</p>

      <form @submit.prevent="handleUpdate">
        
        <div class="form-group">
          <label for="name">Name:</label>
          <input type="text" id="name" v-model="patientData.fullname" required />
        </div>

        <div class="form-group">
          <label for="email">Email:</label>
          <input type="email" id="email" v-model="patientData.email" required />
        </div>

        <div class="form-group">
          <label for="age">Age:</label>
          <input type="number" id="age" v-model="patientData.age" required />
        </div>

        <div class="form-group">
          <label for="gender">Gender:</label>
          <input type="text" id="gender" v-model="patientData.gender" />
        </div>

        <div class="form-group">
          <label for="contact">Contact:</label>
          <input type="number" id="contact" v-model="patientData.contact" />
        </div>
         
        <div class="form-group">
          <label for="address">Address:</label>
          <input type="text" id="address" v-model="patientData.address" />
        </div>

        <button type="submit" class="btn primary-btn">Update Patient</button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.main-container {
  display: flex;
  justify-content: center;
  padding: 20px;
  background: #f5f5f5;
  min-height: 100vh;
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 300px;
  font-size: 1.2rem;
  color: #1e6aa7;
}

.form-container {
  background: white;
  padding: 30px;
  width: 450px;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.15);
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  margin-bottom: 3px;
  border-radius: 4px;
  background-color: #c3cbd1;
}

.back-btn {
  font-size: 0.9rem;
  text-decoration: none;
  color: #1e6aa7;
  font-weight: 600;
}

.success-message {
  color: green;
  font-weight: bold;
  margin-bottom: 15px;
}

.error-message {
  color: red;
  font-weight: bold;
  margin-bottom: 15px;
}

.form-group {
  margin-bottom: 15px;
}

label {
  font-weight: 600;
  display: block;
  margin-bottom: 3px;
}

input {
  width: 100%;
  padding: 9px;
  border: 1px solid #ccc;
  border-radius: 6px;
}

textarea {
  width: 100%;
  padding: 9px;
  border: 1px solid #ccc;
  border-radius: 6px;
  min-height: 80px;
}

.primary-btn {
  width: 100%;
  padding: 10px;
  background: #1e6aa7;
  color: white;
  border-radius: 20px;
  cursor: pointer;
  font-weight: 600;
  border: none;
}

.primary-btn:hover {
  background: #15527e;
}
</style>