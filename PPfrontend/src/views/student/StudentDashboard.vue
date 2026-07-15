<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <div class="p-4 bg-white rounded shadow-sm d-flex justify-content-between align-items-center border">
          <div>
            <h2 class="fw-bold text-primary mb-1">Welcome, {{ studentName }}!</h2>
            <p class="text-muted mb-0">Browse drives, submit applications, check your interview status, and view job offers.</p>
          </div>
          <span class="badge px-3 py-2 fs-7 text-capitalize" :class="statusBadgeClass">{{ placementStatus }}</span>
        </div>
      </div>
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else class="row g-4">
      <!-- Available Drives Card -->
      <div class="col-md-6 col-lg-4">
        <div class="card h-100 shadow-sm border-0 border-top border-primary border-4">
          <div class="card-body p-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <span class="text-muted fw-semibold">Active Placement Drives</span>
              <div class="p-2 bg-primary-subtle rounded-circle text-primary">
                <i class="bi bi-briefcase-fill fs-4"></i>
              </div>
            </div>
            <h1 class="display-5 fw-bold text-dark mb-2">{{ availableDrives }}</h1>
            <router-link to="/student/drives" class="btn btn-sm btn-outline-primary mt-2">
              Browse Active Drives <i class="bi bi-arrow-right ms-1"></i>
            </router-link>
          </div>
        </div>
      </div>

      <!-- My Applications Card -->
      <div class="col-md-6 col-lg-4">
        <div class="card h-100 shadow-sm border-0 border-top border-success border-4">
          <div class="card-body p-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <span class="text-muted fw-semibold">My Applications</span>
              <div class="p-2 bg-success-subtle rounded-circle text-success">
                <i class="bi bi-file-earmark-text-fill fs-4"></i>
              </div>
            </div>
            <h1 class="display-5 fw-bold text-dark mb-2">{{ totalApplications }}</h1>
            <router-link to="/student/applications" class="btn btn-sm btn-outline-success mt-2">
              View Application History <i class="bi bi-arrow-right ms-1"></i>
            </router-link>
          </div>
        </div>
      </div>

      <!-- Quick Links Card -->
      <div class="col-md-12 col-lg-4">
        <div class="card h-100 shadow-sm border-0 border-top border-info border-4">
          <div class="card-body p-4">
            <h5 class="fw-bold mb-3 text-info">My Portal Actions</h5>
            <div class="d-grid gap-2">
              <router-link to="/student/profile" class="btn btn-light border text-start d-flex justify-content-between align-items-center py-2">
                <span><i class="bi bi-person-fill text-primary me-2"></i> Update Resume & Profile</span>
                <i class="bi bi-chevron-right text-muted"></i>
              </router-link>
              <router-link to="/student/applications" class="btn btn-light border text-start d-flex justify-content-between align-items-center py-2">
                <span><i class="bi bi-envelope-open-fill text-success me-2"></i> View Job Offers</span>
                <i class="bi bi-chevron-right text-muted"></i>
              </router-link>
            </div>
          </div>
        </div>
      </div>

      <!-- Organizations (Companies) Table -->
      <div class="col-md-6">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-bottom py-3">
            <h5 class="fw-bold mb-0 text-dark"><i class="bi bi-building text-primary me-2"></i>Organizations</h5>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive" style="max-height: 350px;">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light sticky-top">
                  <tr>
                    <th style="width: 80px;">Sr. No.</th>
                    <th>Company Name</th>
                    <th>Industry</th>
                    <th class="text-center">Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(company, index) in companies" :key="company.id">
                    <td>{{ index + 1 }}</td>
                    <td>
                      <div class="fw-semibold text-dark">{{ company.company_name }}</div>
                    </td>
                    <td>{{ company.industry }}</td>
                    <td class="text-center">
                      <router-link :to="`/student/company/${company.id}`" class="btn btn-sm btn-outline-primary py-1">
                        View Details
                      </router-link>
                    </td>
                  </tr>
                  <tr v-if="companies.length === 0">
                    <td colspan="4" class="text-center py-4 text-muted">No registered companies found.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <!-- Applied Drives Table -->
      <div class="col-md-6">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-bottom py-3 d-flex justify-content-between align-items-center">
            <h5 class="fw-bold mb-0 text-dark"><i class="bi bi-file-earmark-text text-success me-2"></i>Applied Drives</h5>
            <router-link to="/student/applications" class="btn btn-sm btn-link text-decoration-none fw-semibold">History</router-link>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive" style="max-height: 350px;">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light sticky-top">
                  <tr>
                    <th style="width: 80px;">Sr. No.</th>
                    <th>Drive Name</th>
                    <th>Company</th>
                    <th>Status</th>
                    <th class="text-center">Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(app, index) in appliedDrives" :key="app.application_id">
                    <td>{{ index + 1 }}</td>
                    <td>
                      <div class="fw-semibold text-dark">{{ app.job_title }}</div>
                    </td>
                    <td>{{ app.company }}</td>
                    <td>
                      <span class="badge text-capitalize fs-8" :class="appStatusBadgeClass(app.status)">
                        {{ app.status }}
                      </span>
                    </td>
                    <td class="text-center">
                      <router-link :to="`/student/drive/${app.drive_id}`" class="btn btn-sm btn-outline-primary py-1">
                        View Details
                      </router-link>
                    </td>
                  </tr>
                  <tr v-if="appliedDrives.length === 0">
                    <td colspan="5" class="text-center py-4 text-muted">You haven't applied to any drives yet.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <!-- Interview Status Table -->
      <div class="col-12 mt-4">
        <div class="card shadow-sm border-0">
          <div class="card-header bg-white border-bottom py-3">
            <h5 class="fw-bold mb-0 text-dark"><i class="bi bi-calendar3 text-warning me-2"></i>My Interview Rounds & Results</h5>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                  <tr>
                    <th>Company & Job Title</th>
                    <th>Round Name</th>
                    <th>Scheduled Date & Time</th>
                    <th>Mode & Location/Link</th>
                    <th class="text-center">Result</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="iv in studentInterviews" :key="iv.id">
                    <td>
                      <div class="fw-bold text-dark">{{ iv.company }}</div>
                      <span class="text-muted small">{{ iv.job_title }}</span>
                    </td>
                    <td>Round {{ iv.round_number }}: {{ iv.round_name }}</td>
                    <td>{{ formatDateTime(iv.scheduled_at) }}</td>
                    <td>
                      <span class="badge bg-secondary text-capitalize me-2">{{ iv.mode }}</span>
                      <small class="text-truncate d-inline-block text-secondary" style="max-width: 200px;" :title="iv.location_or_link">{{ iv.location_or_link }}</small>
                    </td>
                    <td class="text-center">
                      <span class="badge text-capitalize fs-8 px-2 py-1" :class="roundResultBadgeClass(iv.result)">
                        {{ iv.result }}
                      </span>
                    </td>
                  </tr>
                  <tr v-if="studentInterviews.length === 0">
                    <td colspan="5" class="text-center py-4 text-muted">No scheduled interviews or round results found.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { getStudentDashboard, getCompanies, getApplications } from "@/api/student";

const loading = ref(true);
const studentName = ref("");
const placementStatus = ref("open");
const availableDrives = ref(0);
const totalApplications = ref(0);
const companies = ref([]);
const appliedDrives = ref([]);
const studentInterviews = ref([]);

const statusBadgeClass = computed(() => {
  if (placementStatus.value === "placed") return "bg-success";
  if (placementStatus.value === "not_interested") return "bg-secondary";
  return "bg-primary";
});

function appStatusBadgeClass(status) {
  if (status === "selected") return "bg-success";
  if (status === "rejected") return "bg-danger";
  if (status === "shortlisted") return "bg-info text-dark";
  if (status === "interviewing") return "bg-warning text-dark";
  return "bg-secondary text-white";
}

function roundResultBadgeClass(res) {
  if (res === "cleared") return "bg-success";
  if (res === "failed") return "bg-danger";
  return "bg-warning text-dark";
}

function formatDateTime(val) {
  if (!val) return "-";
  return new Date(val).toLocaleString([], { dateStyle: 'short', timeStyle: 'short' });
}

async function loadStats() {
  loading.value = true;
  try {
    const res = await getStudentDashboard();
    const data = res.data.data;
    studentName.value = data.student_name;
    placementStatus.value = data.placement_status;
    availableDrives.value = data.available_drives;
    totalApplications.value = data.applications;
    studentInterviews.value = data.interviews || [];

    // Load Companies & Applied Drives
    const [compRes, appRes] = await Promise.all([
      getCompanies(),
      getApplications()
    ]);
    companies.value = compRes.data.data;
    appliedDrives.value = appRes.data.data;
  } catch (err) {
    console.error("Failed to load student dashboard:", err);
  } finally {
    loading.value = false;
  }
}

onMounted(loadStats);
</script>

<style scoped>
.fs-7 {
  font-size: 0.85rem;
}
.bg-primary-subtle {
  background-color: #e0e7ff !important;
}
.bg-success-subtle {
  background-color: #dcfce7 !important;
}
</style>