<template>
  <div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2>Placement Drives</h2>
        <p class="text-muted">Browse active drives, filter by eligibility, and apply.</p>
      </div>
      <RouterLink class="btn btn-outline-secondary" to="/student/dashboard">Back</RouterLink>
    </div>

    <!-- Search & Filter Controls -->
    <div class="row g-3 mb-4">
      <div class="col-md-8">
        <div class="input-group shadow-sm">
          <span class="input-group-text bg-white border-end-0"><i class="bi bi-search text-secondary"></i></span>
          <input v-model="searchQuery" type="text" class="form-control border-start-0" placeholder="Search by company name, job title or location..." />
        </div>
      </div>
      <div class="col-md-4">
        <select v-model="eligibilityFilter" class="form-select shadow-sm">
          <option value="all">All Drives</option>
          <option value="eligible">Eligible Drives Only</option>
          <option value="ineligible">Ineligible Drives Only</option>
        </select>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-else>
      <div class="row g-4">
        <div v-for="drive in filteredDrives" :key="drive.id" class="col-md-6">
          <div class="card shadow-sm border-0 border-top border-primary border-3 h-100">
            <div class="card-body d-flex flex-column">
              <div class="d-flex justify-content-between align-items-start mb-2">
                <h5 class="card-title fw-bold text-dark mb-0 me-2">{{ drive.company }} — {{ drive.job_title }}</h5>
                <div class="flex-shrink-0">
                  <span v-if="drive.is_eligible" class="badge bg-success bg-opacity-10 text-success border border-success border-opacity-25 px-2 py-1">Eligible</span>
                  <span v-else class="badge bg-danger bg-opacity-10 text-danger border border-danger border-opacity-25 px-2 py-1">Not Eligible</span>
                </div>
              </div>
              <p class="card-text text-muted mb-2">{{ drive.location }} • {{ formatJobType(drive.job_type) }} • CTC: {{ drive.ctc_lpa }} LPA</p>
              <p class="mb-3"><strong>Deadline:</strong> {{ formatDate(drive.deadline) }}</p>
              <div class="d-flex gap-2 mt-auto">
                <button v-if="drive.has_applied" class="btn btn-secondary" disabled>
                  Applied
                </button>
                <button v-else-if="!drive.is_eligible" class="btn btn-outline-danger" disabled>
                  Not Eligible
                </button>
                <button v-else class="btn btn-primary" @click="apply(drive)" :disabled="applying[drive.id]">
                  {{ applying[drive.id] ? 'Applying...' : 'Apply' }}
                </button>
                <router-link :to="`/student/drive/${drive.id}`" class="btn btn-outline-primary">
                  View Details
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-if="filteredDrives.length===0" class="text-center py-5 text-muted">No placement drives match your search and filter criteria.</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, computed } from "vue";
import { RouterLink } from "vue-router";
import { getAvailableDrives, applyDrive } from "@/api/student";

const drives = ref([]);
const loading = ref(false);
const error = ref("");
const applying = reactive({});

const searchQuery = ref("");
const eligibilityFilter = ref("all");

const filteredDrives = computed(() => {
  return drives.value.filter(drive => {
    // 1. Search Query
    const query = searchQuery.value.toLowerCase();
    const matchesSearch = 
      drive.company.toLowerCase().includes(query) ||
      drive.job_title.toLowerCase().includes(query) ||
      drive.location.toLowerCase().includes(query);
      
    // 2. Eligibility filter
    let matchesEligibility = true;
    if (eligibilityFilter.value === "eligible") {
      matchesEligibility = drive.is_eligible;
    } else if (eligibilityFilter.value === "ineligible") {
      matchesEligibility = !drive.is_eligible;
    }
    
    return matchesSearch && matchesEligibility;
  });
});

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const res = await getAvailableDrives();
    drives.value = res.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load drives.";
  } finally {
    loading.value = false;
  }
}

async function apply(drive) {
  applying[drive.id] = true;
  try {
    await applyDrive(drive.id);
    alert("Applied successfully.");
    drive.has_applied = true;
  } catch (err) {
    alert(err.response?.data?.message || "Apply failed.");
  } finally {
    applying[drive.id] = false;
  }
}

function formatDate(val) {
  if (!val) return "-";
  return new Date(val).toLocaleDateString();
}

function formatJobType(val) {
  if (val === "full_time") return "Full-Time";
  if (val === "internship") return "Internship";
  return val;
}

onMounted(load);
</script>
