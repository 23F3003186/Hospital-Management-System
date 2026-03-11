<script>
import axios from "axios";

export default {
  data() {
    return {
      token: "",
      formData: {
        fullname: "",
        email: "",
        password: "",
        department: "",
        dpt_desc: "",
        specialization: "",
        phone: "",
        experience: "",
        about: "",
      },
      error: "",
      success: "",
    };
  },

  mounted() {
    this.token = localStorage.getItem("token");
    if (!this.token) this.$router.push("/login");
  },

  methods: {
    async handleAddDoctor() {
      try {
        const response = await axios.post("http://127.0.0.1:5000/doctor/details", this.formData, {
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${this.token}`,
            },
        });

        this.success = response.data.message;

        // Clear form after success
        this.formData = {
          fullname: "",
          email: "",
          password: "",
          department: "",
          dpt_desc: "",
          specialization: "",
          phone: "",
          experience: "",
        };

      } catch (error) {
        this.error = error.response.data.message;
      }
    
    },
  },
};
</script>

<template>
  <div class="main-container">
    <div class="form-container">

      <!-- Header -->
      <div class="header">
        <router-link to="/admin_dashboard" class="back-btn">← Back</router-link>
        <h2>Add Doctor</h2>
      </div>

      <!-- Success Message -->
      <p v-if="success" class="success-message">{{ success }}</p>

      <!-- Error Message -->
      <p v-if="error" class="error-message">{{ error }}</p>

      <form @submit.prevent="handleAddDoctor">
        
        <div class="form-group">
          <label for="name">Name:</label>
          <input type="text" id="name" v-model="formData.fullname" required />
        </div>

        <div class="form-group">
          <label for="email">Email:</label>
          <input type="email" id="email" v-model="formData.email" required />
        </div>

        <div class="form-group">
          <label for="password">Password:</label>
          <input type="password" id="password" v-model="formData.password" required />
        </div>

        <div class="form-group">
          <label for="department">Department:</label>
          <input type="text" id="department" v-model="formData.department" required />
        </div>

        <div class="form-group">
          <label for="dpt_desc">Description:</label>
          <input type="text" id="dpt_desc" v-model="formData.dpt_desc"  />
        </div>

        <div class="form-group">
          <label for="specialization">Specialization:</label>
          <input type="text" id="specialization" v-model="formData.specialization" />
        </div>
         
        <div class="form-group">
          <label for="experience">Experience (years):</label>
          <input type="number" id="experience" v-model="formData.experience" required />
        </div>

        <div class="form-group">
          <label for="phone">Phone:</label>
          <input type="number" id="phone" v-model="formData.phone" />
        </div>

        <div class="form-group">
          <label for="about">About:</label>
          <textarea id="about" v-model="formData.about"></textarea>
        </div>

        <button type="submit" class="btn primary-btn">Create Doctor</button>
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

.primary-btn {
  width: 100%;
  padding: 10px;
  background: #1e6aa7;
  color: white;
  border-radius: 20px;
  cursor: pointer;
  font-weight: 600;
}
</style>