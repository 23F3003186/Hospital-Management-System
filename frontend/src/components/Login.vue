<script>
import axios from 'axios';
export default {
    data() {
        return {
            formData: {
                email: '',
                password: ''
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
        this.error = history.state?.message || '';
    },
    methods: {
        async handleLogin() {
            try {
                const response = await axios.post("http://127.0.0.1:5000/login", this.formData, {
                    headers: {
                        'Content-Type': 'application/json',
                        "Access-Control-Allow-Origin": "*"
                    }
                });
                this.token = response.data.token;
                this.role = response.data.role;
                localStorage.setItem('token', this.token);
                localStorage.setItem('role', this.role);
                this.$router.push(`/${this.role}_dashboard`);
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
            <form @submit.prevent="handleLogin">
                <div class="form-group">
                    <label for="email">Email:</label>
                    <input type="email" id="email" v-model="formData.email" required />
                </div>
                <div class="form-group">
                    <label for="password">Password:</label>
                    <input type="password" id="password" v-model="formData.password" required />
                </div>
                <div class="btn-group">
                    <button type="submit" class="btn primary-btn">Login</button>
                    <router-link to="/register" class="btn outline-btn">Register</router-link>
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
    margin-top: 20px;
}
.form-container {
    background: white;
    padding: 40px;
    border-radius: 8px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    width: 400px;
}
.form-group {
    margin-bottom: 20px;
}
label {
    display: block;
    margin-bottom: 8px;
    font-weight: 600;
}
input {
    width: 100%;
    padding: 10px;
    border: 1px solid #ccc;
    border-radius: 4px;
}
.btn-group {
    display: flex;
    justify-content: space-between;
    align-items: center;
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