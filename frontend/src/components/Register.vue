<script>
import axios from 'axios';
export default {
    data() {
        return {
            formData: {
                fullname: '',
                email: '',
                password: '',
                age: '',
                gender: '',
                contact: '',
                address: ''
            },
            token: '',
            role: '',
            error: ''
        }
    },
    mounted() {
        const storedToken = localStorage.getItem('token');
        const storedRole = localStorage.getItem('role');
        if (storedToken && storedRole) {
            this.token = storedToken;
            this.$router.push(`/${storedRole}_dashboard`);
        }
    },
    methods: {
        async handleRegister() {
            try {
                const response = await axios.post("http://127.0.0.1:5000/register/patient", this.formData, {
                    headers: {
                        'Content-Type': 'application/json',
                        "Access-Control-Allow-Origin": "*"
                    }
                });
                console.log(response);
                this.$router.push({
                    path: "/login",
                    state: { message: response.data.message },
                });
            } catch (error) {
                this.error = error.response.data.message;
            }
        },

        logout() {
            localStorage.clear('token');
            this.$router.push('/');
        }
    }
};
</script>

<template>
    <div class="main-container">
        <div class="form-container">
            <p v-if="error" class="error-message">{{ error }}</p>
            <form @submit.prevent="handleRegister">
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
                <div class="form-group row-group">
                    <div class="half-width">
                      <label for="age">Age:</label>
                      <input type="number" id="age" v-model="formData.age" required />
                    </div>
                  
                    <div class="half-width">
                      <label for="gender-select">Gender:</label>
                      <select id="gender-select" v-model="formData.gender" required>
                        <option value=""> </option>
                        <option value="male">Male</option>
                        <option value="female">Female</option>
                        <option value="other">Other</option>
                      </select>
                    </div>
                </div>
                <div class="form-group">
                    <label for="contact">Contact:</label>
                    <input type="text" id="contact" v-model="formData.contact" required />
                </div>
                <div class="form-group">
                    <label for="address">Address:</label>
                    <input type="text" id="address" v-model="formData.address" required />
                </div>
                <div class="btn-group">
                    <button type="submit" class="btn primary-btn">Register</button>
                    <router-link to="/login" class="btn outline-btn">Login</router-link>
                </div>
            </form>
        </div>
    </div>
</template>

<style scoped>
.main-container {
    display: flex;
    justify-content: center;
    align-items: center;
    background-color: #f5f5f5;
    margin-top: 12px;
}
.form-container {
    background: white;
    padding: 20px 40px;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    width: 400px;
}
.form-group {
    margin-bottom: 15px;
}
label {
    display: block;
    margin-bottom: 6px;
    font-weight: 600;
}
input {
    width: 100%;
    padding: 9px;
    border: 1px solid #ccc;
    border-radius: 4px;
}
.btn-group {
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.row-group {
    display: flex;
    gap: 15px;
}
.half-width {
    flex: 1;
}
.half-width input,
.half-width select {
    width: 100%;
    padding: 10px;
    border: 1px solid #ccc;
    border-radius: 4px;
}
.btn {
    padding: 10px 20px;
    border-radius: 20px;
    cursor: pointer;
    font-weight: 600;
    border: none;
}
.outline-btn {
    background: transparent;
    border: 1px solid #0b3b57;
    color: #0b3b57;
}
.primary-btn {
    background: #1e6aa7;
    color: #fff;
    box-shadow: 0 2px 6px rgba(30,106,167,0.18);
}
.error-message {
    color: red;
    margin-bottom: 15px;
    font-weight: 600;
}
</style>