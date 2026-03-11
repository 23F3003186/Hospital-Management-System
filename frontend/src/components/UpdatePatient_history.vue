<script>
import axios from "axios";
export default {
  data() {
    return {
      token: "",
      appointment_id: null,

      patientName: "",
      doctorName: "",
      department: "",

      hasExistingTreatment: false,

      form: {
        visit_type: "",
        test_done: "",
        diagnosis: "",
        prescription: "",
        medicines: [
          { name: "", dose: "" }
        ]
      }
    };
  },

  created() {
    this.token = localStorage.getItem("token");
    this.appointment_id = this.$route.params.id;

    this.loadAppointmentDetails();
    this.loadExistingTreatment();
  },

  methods: {
    async loadAppointmentDetails() {
      try {
        const response = await axios.get("http://127.0.0.1:5000/patient/appointment", {
          params: { id: this.appointment_id },
          headers: { Authorization: `Bearer ${this.token}` }
        });
        
        const appointment = response.data.appointment;

        this.patientName = appointment.patient_name;
        this.doctorName = appointment.doctor_name;
        this.department = appointment.department;

      } catch (error) {
        console.log(error);
      }
    },

    async loadExistingTreatment() {
      try {
        const response = await axios.get("http://127.0.0.1:5000/treatment", { 
            params: { appointment_id: this.appointment_id },
            headers: { Authorization: `Bearer ${this.token}`} 
        });

        if (response.data.treatment) {
          this.hasExistingTreatment = true;

          const treatment = response.data.treatment;

          this.form.visit_type = treatment.visit_type || "";
          this.form.test_done = treatment.test_done || "";
          this.form.diagnosis = treatment.diagnosis || "";
          this.form.prescription = treatment.prescription || "";

          // Parse medicines JSON string
          try {
            this.form.medicines = JSON.parse(treatment.medicines);
          } catch (e) {
            this.form.medicines = [];
          }
        }

      } catch (error) {
        console.log(error);
      }
    },

    addMedicine() {
      this.form.medicines.push({ name: "", dose: "" });
    },

    removeMedicine(index) {
      this.form.medicines.splice(index, 1);
    },

    async saveHistory() {
      const payload = {
        visit_type: this.form.visit_type,
        test_done: this.form.test_done,
        diagnosis: this.form.diagnosis,
        prescription: this.form.prescription,
        medicines: JSON.stringify(this.form.medicines)
      };

      try {
        // If treatment exists → PUT
        if (this.hasExistingTreatment) {
          await axios.put("http://127.0.0.1:5000/treatment", payload, {
            params: { appointment_id: this.appointment_id },  
            headers: {
                "Content-Type": "application/json",
                Authorization: `Bearer ${this.token}`
              }
            }
          );

          alert("History updated successfully!");

        } else {
          // No treatment → POST
          const response = await axios.post("http://127.0.0.1:5000/treatment", payload, {
                params: { appointment_id: this.appointment_id }, 
                headers: {
                    "Content-Type": "application/json",
                    Authorization: `Bearer ${this.token}`
                  }
                }
            );
            alert(response.data.message);
        }

        this.$router.push("/doctor_dashboard");

      } catch (err) {
        console.log(err);
        alert("Something went wrong!");
      }
    },

  }
};
</script>


<template>
  <div class="wrapper">
    <div class="box">

      <h2>Update Patient History</h2>

      <p><strong>Patient Name:</strong> {{ patientName }}</p>
      <p><strong>Doctor:</strong> {{ doctorName }}</p>
      <p><strong>Department:</strong> {{ department }}</p>

      <div class="form-box">

        <!-- Row 1 -->
        <div class="row">
          <div class="field">
            <label>Visit Type</label>
            <input v-model="form.visit_type" />
          </div>

          <div class="field">
            <label>Test Done</label>
            <input v-model="form.test_done" />
          </div>
        </div>

        <!-- Diagnosis -->
        <div class="field">
          <label>Diagnosis</label>
          <input v-model="form.diagnosis" />
        </div>

        <!-- Prescription -->
        <div class="field">
          <label>Prescription</label>
          <input v-model="form.prescription" />
        </div>

        <!-- Medicines -->
        <div class="field medicines-box">
          <label>Medicines</label>

          <div class="med-row" v-for="(m, index) in form.medicines" :key="index">
            <input class="med-name" v-model="m.name" placeholder="Medicine Name"/>

            <input class="med-dose" v-model="m.dose" placeholder="1-0-1"/>

            <button class="remove-btn" @click="removeMedicine(index)" v-if="form.medicines.length > 1">X</button>
          </div>

          <button class="add-btn" @click="addMedicine">
            + Add Medicine
          </button>
        </div>

      </div>

      <button class="save-btn" @click="saveHistory">Save</button>

    </div>
  </div>
</template>


<style scoped>
.wrapper {
  display: flex;
  justify-content: center;
}

.box {
  width: 650px;
  background: white;
  padding: 25px;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.15);
}

.form-box {
  border: 1px solid #ccc;
  padding: 15px;
  border-radius: 10px;
  margin-top: 15px;
}

.row {
  display: flex;
  justify-content: space-between;
  gap: 15px;
}

.field {
  width: 100%;
  margin-bottom: 15px;
}

.field label {
  display: block;
  margin-bottom: 5px;
  font-weight: bold;
}

.field input {
  width: 95%;
  padding: 8px;
  border-radius: 6px;
  border: 1px solid #aaa;
}

/* Medicines section */

.medicines-box .med-row {
  display: flex;
  gap: 10px;
  margin-bottom: 8px;
}

.med-name,
.med-dose {
  flex: 1;
}

.remove-btn {
  background: red;
  color: white;
  border: none;
  padding: 6px 10px;
  border-radius: 6px;
  cursor: pointer;
}

.add-btn {
  background: #43a047;
  color: white;
  border: none;
  padding: 8px 12px;
  border-radius: 6px;
  cursor: pointer;
  margin-top: 10px;
}

.save-btn {
  width: 120px;
  padding: 10px 15px;
  background: #1e88e5;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: bold;
  cursor: pointer;
  margin-top: 20px;
}
</style>
