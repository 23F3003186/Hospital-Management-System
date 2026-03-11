<script setup>
import heroImage from '../assets/home_background.png' 
</script>

<template>
  <div class="root">
    <header class="navbar">
      <h1 class="app-name">Health Care</h1>

      <div class="auth">
        <router-link to="/register" class="btn outline-btn">Register</router-link>
        <router-link to="/login" class="btn primary-btn">Login</router-link>
      </div>
    </header>

    <main class="hero">
      <img :src="heroImage" alt="hero" class="hero-img" />
      <div class="hero-content">
        <h2 class="hero-title">Your Health, Our Concern !</h2>
        <p class="hero-sub">Ensuring every step of your healthcare journey is smooth, efficient, and centered around your well-being.</p>
        <router-view></router-view>
      </div>
    </main>
  </div>
</template>

<style scoped>
.root {
  min-height: 100vh;
}

.navbar {
  display: flex;
  justify-content: space-evenly;
  align-items: center;
  padding: 20px 0;
  background: #adaaaae6;
}

.app-name {
  font-size: 1.35rem;
  font-weight: 750;
  color: #0b3b57;
}

.auth {
  display: flex;
  justify-content: space-evenly;
  align-items: center;
  gap: 12px;
}

.btn {
  padding: 8px 16px;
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

.hero {
  display: flex;
  width: 100%;
}

.hero-img {
  width: 50%;
  display: block;
  object-fit: cover;
  height: 100%;
  max-height: 100vh;
}

.hero-content {
  width: 50%;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  padding: 35px;
  background: white;
  color: #111;
}

.hero-title {
  font-size: 2rem;
  font-weight: 800;
  margin-bottom: 8px;
  text-align: center;
}

.hero-sub {
  color: rgba(0,0,0,0.6);
  font-size: 0.95rem;
  text-align: center;
  line-height: 1.6;
}
</style>