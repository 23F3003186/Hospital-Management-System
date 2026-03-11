<script>
import axios from "axios";
export default {
  data() {
    return {
      token: '',
      role: '',
      doctor_UserId: '',
      patient_UserId: '',   

      weekDates: [],

      morningSlot: "08:00 - 12:00 AM",
      eveningSlot: "04:00 - 09:00 PM",

      availability: [],
      selectedSlot: {
        date: null,
        time: null
      },

    };
  },

  created() {
    this.token = localStorage.getItem("token");
    this.role = localStorage.getItem("role");
    this.doctor_UserId = Number(this.$route.params.id);
    this.generateNext7Days();
    this.fetchAvailability();
  },

  methods: {
    generateNext7Days() {
      const today = new Date();

      for (let i = 0; i < 7; i++) {
        const d = new Date(today);
        d.setDate(today.getDate() + i);

        this.weekDates.push({
          value: d.toISOString().split("T")[0],        // yyyy-mm-dd
          display: d.toLocaleDateString("en-GB")      // dd/mm/yyyy
        });
      }
    },

    async fetchAvailability() {
      try {
        const response = await axios.get("http://127.0.0.1:5000/doctor/availability",{ 
          params: { doctor_UserId: this.doctor_UserId },
          headers: { 'Authorization': `Bearer ${this.token}` } 
        });
        
        this.availability = response.data.availability;

        if (this.role === "patient") {
          this.patient_UserId = response.data.user_id;
          
          const appointment_response = await axios.get("http://127.0.0.1:5000/appointment/details", {
              headers: {
                  'Content-Type': 'application/json',
                  "Authorization": `Bearer ${this.token}`
              }
          });
          
          const appointments = appointment_response.data.appointments;
          console.log(appointments);
          const booked_slots = appointments.filter(a => a.doctor_UserId === this.doctor_UserId && a.status === true);
          console.log(booked_slots);
          for (const slot of booked_slots) {
            const [day, month, year] = slot.date.split("-");
            const formattedDate = `${year}-${month}-${day}`;
          
            this.selectedSlot = {
              date: formattedDate,
              time: slot.time
            };
          }
          console.log(this.selectedSlot);
        }

      } catch (error) {
          alert(error.response.data.message);
      }
    },

    isAvailable(date, time) {
      return this.availability.some(
        slot => slot.date === date && slot.time === time
      );
    },

    toggleSlot(date, time) {
      const currently = this.isAvailable(date, time);
    
      // mark this day-slot as updated
      let slot = this.availability.find(s => s.date === date && s.time === time);
    
      if (!currently) {
        // slot added
        this.availability.push({ date, time, updated: true, hasRemove: false });
      } else {
        // slot removed
        slot.updated = true;
        slot.hasRemove = true;
      }
    },

    handleClick(date, time) {
      if (this.role === "doctor") {
        this.toggleSlot(date, time); // doctor uses existing logic
        return;
      }
    
      // patient uses new logic
      if (!this.isAvailable(date, time)) {
        return;
      }
    
      // Allow only ONE selection
      this.selectedSlot = { date, time };
    },


    async saveChanges() {
      const updatedSlots = this.availability.filter(s => s.updated);
    
      if (updatedSlots.length === 0) {
        alert("No changes to save!");
        return;
      }

    
      try {
        await axios.post("http://127.0.0.1:5000/doctor/availability", updatedSlots, {
            params: { doctor_UserId: this.doctor_UserId },
            headers: {
              "Content-Type": "application/json",
              "Authorization": `Bearer ${this.token}`
            }
          }
        );
    
        alert("Availability updated successfully!");
    
        // clear update flags
        updatedSlots.forEach(s => (s.updated = false));
    
      } catch (error) {
        alert(error.response.data.message);
      }
    },

    slotClass(date, time) {
      if (!this.isAvailable(date, time)) {
        return "red"; // not available
      }
    
      if (this.role === "patient" 
          && this.selectedSlot.date === date 
          && this.selectedSlot.time === time) {
        return "blue"; // selected by patient
      }
    
      return "green"; // available
    },


    async bookAppointment() {
      if (!this.selectedSlot.date) {
        alert("Please select a slot first.");
        return;
      }
    
      const payload = {
        patient_UserId: this.patient_UserId,
        doctor_UserId: this.doctor_UserId,
        date: this.selectedSlot.date,
        time: this.selectedSlot.time,
        status: true
      };
    
      try {
        await axios.post("http://127.0.0.1:5000/appointment/details", payload, {
          headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${this.token}`
          }
        });
    
        alert("Appointment booked successfully!");
        
        this.selectedSlot = { date: null, time: null };

        this.fetchAvailability();
    
      } catch (error) {
        console.log(error);
        alert(error.response.data.message);
      }
    },


  }
};
</script>

<template>
  <div class="availability-wrapper">
    <div class="main-container">
      <div class="header">
          <router-link :to="`/${role}_dashboard`" class="back-btn">← Back</router-link>
          <h2>Doctor's Availability</h2>
      </div>
  
      <div class="row" v-for="day in weekDates" :key="day.value">
  
        <!-- DATE BOX -->
        <div class="date-box">{{ day.display }}</div>
  
        <!-- MORNING SLOT -->
        <div
          class="slot-btn"
          :class="slotClass(day.value, morningSlot)"
          @click="handleClick(day.value, morningSlot)"
        >
          {{ morningSlot }}
        </div>
  
        <!-- EVENING SLOT -->
        <div
          class="slot-btn"
          :class="slotClass(day.value, eveningSlot)"
          @click="handleClick(day.value, eveningSlot)"
        >
          {{ eveningSlot }}
        </div>
  
      </div>
      <div class="btn-row">
        <button v-if="role === 'doctor'" class="save-btn" @click="saveChanges">Save Availability</button>
        <button v-if="role === 'patient'" class="save-btn" @click="bookAppointment" :disabled="!selectedSlot.date">Book Appointment</button>
      </div>

    </div>
  </div>
</template>

<style scoped>
.availability-wrapper {
  width: 650px;
  margin: auto;
  font-family: Arial;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.main-container {
  background: white;
  padding: 30px;
  border-radius: 10px;
  margin-top: 60px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.15);
}
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px;
  margin-bottom: 20px;
  border-radius: 4px;
  background-color: #c3cbd1;
}
.back-btn {
  font-size: 0.9rem;
  text-decoration: none;
  color: #1e6aa7;
  font-weight: 600;
}
.row {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
}

.date-box {
  width: 130px;
  padding: 10px;
  background: #e0e6ed;
  border-radius: 6px;
  text-align: center;
  font-weight: bold;
}

.slot-btn {
  width: 180px;
  margin-left: 20px;
  padding: 10px;
  border-radius: 6px;
  text-align: center;
  cursor: pointer;
  color: white;
  font-weight: bold;
}

.red {
  background: #e53935;
}

.green {
  background: #43a047;
}

.blue {
  background: #1565c0;
}

.btn-row {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}

.save-btn {
  padding: 10px 20px;
  background: #1976d2;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: bold;
}
</style>