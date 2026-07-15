<template>
  <div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2>Drive Details</h2>
        <p class="text-muted">Review placement drive requirements and apply.</p>
      </div>
      <button class="btn btn-outline-secondary" @click="goBack">Go Back</button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-else-if="drive" class="card shadow-sm border-0 border-top border-primary border-4">
      <div class="card-body p-4">
        <!-- Title and Status -->
        <div class="d-flex justify-content-between align-items-start mb-3">
          <div>
            <h3 class="fw-bold mb-1">{{ drive.job_title }}</h3>
            <h5 class="text-secondary mb-0">
              <router-link v-if="drive.company_id" :to="`/student/company/${drive.company_id}`" class="text-decoration-none hover-underline text-primary">
                {{ drive.company }} <i class="bi bi-arrow-up-right-circle small"></i>
              </router-link>
              <span v-else>{{ drive.company }}</span>
            </h5>
          </div>
          <span class="badge bg-success px-3 py-2 text-capitalize">Active</span>
        </div>

        <p class="text-muted small mb-4">
          <i class="bi bi-geo-alt-fill me-1"></i> {{ drive.location }} • {{ formatJobType(drive.job_type) }}
        </p>

        <hr />

        <!-- Compensation and Dates Grid -->
        <div class="row g-4 mb-4">
          <div class="col-sm-6 col-md-4">
            <span class="text-muted fw-semibold small d-block mb-1">CTC Package</span>
            <span class="fs-4 fw-bold text-success">{{ drive.ctc_lpa }} LPA</span>
          </div>
          <div class="col-sm-6 col-md-4">
            <span class="text-muted fw-semibold small d-block mb-1">Application Deadline</span>
            <span class="fs-5 fw-semibold text-dark">{{ formatDate(drive.deadline) }}</span>
          </div>
          <div class="col-sm-6 col-md-4">
            <span class="text-muted fw-semibold small d-block mb-1">Drive Date</span>
            <span class="fs-5 fw-semibold text-dark">{{ formatDate(drive.drive_date) }}</span>
          </div>
        </div>

        <hr />

        <!-- Eligibility Section -->
        <div class="mb-4">
          <h5 class="fw-bold mb-3"><i class="bi bi-clipboard-check text-primary me-2"></i>Eligibility Criteria</h5>
          <div class="row g-3">
            <div class="col-md-6">
              <div class="p-3 border rounded bg-light">
                <strong>Min CGPA Required: </strong>
                <span class="fs-5 fw-bold text-primary">{{ drive.min_cgpa }}</span>
              </div>
            </div>
            <div class="col-md-6">
              <div class="p-3 border rounded bg-light">
                <strong>Eligible Study Year: </strong>
                <span class="fs-5 fw-bold text-primary">{{ formatEligibleYear(drive.eligible_year) }}</span>
              </div>
            </div>
            <div class="col-12">
              <div class="p-3 border rounded bg-light">
                <strong>Eligible Branches: </strong>
                <div class="mt-1 d-flex flex-wrap gap-1">
                  <span v-for="branch in drive.eligible_branches" :key="branch" class="badge bg-secondary">{{ branch }}</span>
                  <span v-if="!drive.eligible_branches || drive.eligible_branches.length === 0" class="text-muted">All Branches</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <hr />

        <!-- Job Description -->
        <div class="mb-4">
          <h5 class="fw-bold mb-2">Job Description</h5>
          <p class="text-secondary" style="white-space: pre-line; line-height: 1.6;">{{ drive.job_description }}</p>
        </div>

        <!-- Action Panel -->
        <div class="d-flex gap-2">
          <button v-if="drive.has_applied" class="btn btn-secondary btn-lg px-5" disabled>
            <i class="bi bi-check2-circle me-2"></i> Applied
          </button>
          <button v-else class="btn btn-primary btn-lg px-5" @click="apply" :disabled="applying">
            <i class="bi bi-send me-2"></i> {{ applying ? 'Applying...' : 'Apply Now' }}
          </button>
          <button class="btn btn-outline-secondary btn-lg px-4" @click="goBack">Go Back</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { applyDrive } from "@/api/student";
import api from "@/api/axios"; // use standard api to request details directly if getAvailableDrives is a list

const route = useRoute();
const router = useRouter();
const drive = ref(null);
const loading = ref(true);
const error = ref("");
const applying = ref(false);

async function loadDriveDetails() {
  loading.value = true;
  error.value = "";
  try {
    const res = await api.get(`/student/placement-drive/${route.params.id}`);
    drive.value = res.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load drive details.";
  } finally {
    loading.value = false;
  }
}

async function apply() {
  applying.value = true;
  try {
    await applyDrive(drive.value.id);
    alert("Applied successfully!");
    drive.value.has_applied = true;
  } catch (err) {
    alert(err.response?.data?.message || "Apply failed.");
  } finally {
    applying.value = false;
  }
}

function goBack() {
  router.back();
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

function formatEligibleYear(year) {
  if (!year) return "";
  const mapping = {
    1: "1st Year",
    2: "2nd Year",
    3: "3rd Year",
    4: "4th Year",
    5: "5th Year",
    30: "3rd Year & Above",
    100: "Anyone",
    40: "Recent Passouts"
  };
  return mapping[year] || `${year} Year`;
}

onMounted(loadDriveDetails);
</script>

<style scoped>
.hover-underline:hover {
  text-decoration: underline !important;
}
</style>
