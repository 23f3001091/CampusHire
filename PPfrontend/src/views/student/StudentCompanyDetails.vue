<template>
  <div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2>Company Details</h2>
        <p class="text-muted">Overview of the organization and recruitment drives.</p>
      </div>
      <button class="btn btn-outline-secondary" @click="goBack">Go Back</button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-else-if="company">
      <!-- Company Info Section -->
      <div class="card mb-4 shadow-sm">
        <div class="card-body p-4">
          <h3 class="fw-bold mb-2">{{ company.company_name }}</h3>
          <span class="badge bg-secondary mb-3">{{ company.industry }}</span>
          
          <div class="mb-3" v-if="company.website">
            <strong>Website: </strong>
            <a :href="company.website" target="_blank" class="text-primary text-decoration-none">
              <i class="bi bi-link-45deg"></i> {{ company.website }}
            </a>
          </div>

          <div class="mb-3" v-if="company.hr_email">
            <strong>HR Contact: </strong>
            <a :href="`mailto:${company.hr_email}`" class="text-decoration-none">
              {{ company.hr_name }} ({{ company.hr_email }})
            </a>
          </div>

          <hr />
          
          <h5 class="fw-semibold mb-2">About the Company</h5>
          <p class="text-secondary mb-0" style="white-space: pre-line;">{{ company.description || 'No description provided.' }}</p>
        </div>
      </div>

      <!-- Current Drives Section -->
      <div class="card shadow-sm">
        <div class="card-header bg-white py-3">
          <h5 class="fw-bold mb-0">Recruitment Drives ({{ company.drives.length }})</h5>
        </div>
        <div class="card-body p-0">
          <div class="table-responsive">
            <table class="table table-hover align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th>Job Title</th>
                  <th>Job Type</th>
                  <th>CTC</th>
                  <th>Location</th>
                  <th>Deadline</th>
                  <th class="text-center">Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="drive in company.drives" :key="drive.id">
                  <td>
                    <div class="fw-semibold text-dark">{{ drive.job_title }}</div>
                  </td>
                  <td>
                    <span class="badge bg-light text-dark text-capitalize">{{ formatJobType(drive.job_type) }}</span>
                  </td>
                  <td>
                    <span class="fw-semibold text-success">{{ drive.ctc_lpa }} LPA</span>
                  </td>
                  <td>{{ drive.location }}</td>
                  <td>{{ formatDate(drive.deadline) }}</td>
                  <td class="text-center">
                    <router-link :to="`/student/drive/${drive.id}`" class="btn btn-sm btn-primary">
                      View Details
                    </router-link>
                  </td>
                </tr>
                <tr v-if="company.drives.length === 0">
                  <td colspan="6" class="text-center py-4 text-muted">
                    No active drives currently scheduled for this company.
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getStudentCompanyDetails } from "@/api/student";

const route = useRoute();
const router = useRouter();
const company = ref(null);
const loading = ref(true);
const error = ref("");

async function loadCompanyDetails() {
  loading.value = true;
  error.value = "";
  try {
    const res = await getStudentCompanyDetails(route.params.id);
    company.value = res.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load company details.";
  } finally {
    loading.value = false;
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

onMounted(loadCompanyDetails);
</script>

<style scoped>
</style>
