<template>
  <div class="container py-5">
    <div class="d-flex flex-column flex-md-row justify-content-between align-items-start align-items-md-center gap-3 mb-4">
      <div>
        <h2>Drive Details</h2>
        <p class="text-muted">Review the selected placement drive.</p>
      </div>
      <div class="d-flex gap-2">
        <RouterLink class="btn btn-secondary" to="/admin/placement-drives">Back to drives</RouterLink>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else-if="drive" class="card shadow-sm">
      <div class="card-body">
        <h4>{{ drive.job_title }}</h4>
        <p class="mb-1 text-muted">{{ drive.company_name }}</p>
        <p class="mb-3">{{ drive.job_type }} • {{ drive.location }}</p>

        <div class="row mb-4">
          <div class="col-md-4 mb-3">
            <strong>CTC</strong>
            <div>{{ drive.ctc_lpa }} LPA</div>
          </div>
          <div class="col-md-4 mb-3">
            <strong>Deadline</strong>
            <div>{{ formatDate(drive.application_deadline) }}</div>
          </div>
          <div class="col-md-4 mb-3">
            <strong>Drive Date</strong>
            <div>{{ formatDate(drive.drive_date) }}</div>
          </div>
        </div>

        <div class="row mb-4">
          <div class="col-md-4 mb-3">
            <strong>Status</strong>
            <div>{{ drive.status }}</div>
          </div>
          <div class="col-md-4 mb-3">
            <strong>Applications</strong>
            <div>{{ drive.applications }}</div>
          </div>
          <div class="col-md-4 mb-3">
            <strong>Min CGPA</strong>
            <div>{{ drive.min_cgpa }}</div>
          </div>
        </div>

        <div class="mb-4">
          <h5>Description</h5>
          <p>{{ drive.job_description || "No description provided." }}</p>
        </div>

        <div class="row g-3">
          <div class="col-sm-6">
            <div class="card p-3 h-100">
              <h6>Eligible year</h6>
              <p class="mb-0">{{ formatEligibleYear(drive.eligible_year) }}</p>
            </div>
          </div>
          <div class="col-sm-6">
            <div class="card p-3 h-100">
              <h6>Eligible branches</h6>
              <p class="mb-0">{{ formatList(drive.eligible_branches) }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-else class="alert alert-warning">Drive record not available.</div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { RouterLink, useRoute, useRouter } from "vue-router";
import { getPlacementDriveDetails } from "@/api/admin";

const route = useRoute();
const router = useRouter();
const drive = ref(null);
const loading = ref(true);
const error = ref("");

function formatDate(value) {
  if (!value) return "-";
  return new Date(value).toLocaleDateString();
}

function formatList(value) {
  if (!value) return "All";
  if (Array.isArray(value)) {
    return value.length ? value.join(", ") : "All";
  }
  return String(value);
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

async function loadDrive() {
  loading.value = true;
  error.value = "";
  try {
    const response = await getPlacementDriveDetails(route.params.id);
    drive.value = response.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load drive details.";
    if (err.response?.status === 404) {
      drive.value = null;
    }
  } finally {
    loading.value = false;
  }
}

onMounted(() => {
  if (!route.params.id) {
    router.replace("/admin/placement-drives");
    return;
  }
  loadDrive();
});
</script>
