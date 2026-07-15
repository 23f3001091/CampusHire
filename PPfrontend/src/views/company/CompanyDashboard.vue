<template>
  <div class="container py-4">
    <div class="row mb-4">
      <div class="col-12">
        <div class="p-4 bg-white rounded shadow-sm d-flex justify-content-between align-items-center border">
          <div>
            <h2 class="fw-bold text-primary mb-1">Welcome, {{ companyName }}!</h2>
            <p class="text-muted mb-0">Manage your campus placement drives, candidate selection process, and job offers.</p>
          </div>
          <span class="badge px-3 py-2 fs-7 text-capitalize" :class="statusBadgeClass">{{ approvalStatus }}</span>
        </div>
      </div>
    </div>

    <!-- Alert for unapproved companies -->
    <div v-if="approvalStatus !== 'approved'" class="alert alert-warning mb-4 shadow-sm" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>
      <strong>Awaiting Approval:</strong> Your company profile is currently pending administrator verification. You will be able to create placement drives once approved.
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else class="row g-4">
      <!-- Total Drives Card -->
      <div class="col-md-6 col-lg-4">
        <div class="card h-100 shadow-sm border-0 border-top border-primary border-4">
          <div class="card-body p-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <span class="text-muted fw-semibold">Placement Drives</span>
              <div class="p-2 bg-primary-subtle rounded-circle text-primary">
                <i class="bi bi-briefcase-fill fs-4"></i>
              </div>
            </div>
            <h1 class="display-5 fw-bold text-dark mb-2">{{ totalDrives }}</h1>
            <router-link to="/company/drives" class="btn btn-sm btn-outline-primary mt-2">
              View & Create Drives <i class="bi bi-arrow-right ms-1"></i>
            </router-link>
          </div>
        </div>
      </div>

      <!-- Total Applications Card -->
      <div class="col-md-6 col-lg-4">
        <div class="card h-100 shadow-sm border-0 border-top border-success border-4">
          <div class="card-body p-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <span class="text-muted fw-semibold">Total Applicants</span>
              <div class="p-2 bg-success-subtle rounded-circle text-success">
                <i class="bi bi-people-fill fs-4"></i>
              </div>
            </div>
            <h1 class="display-5 fw-bold text-dark mb-2">{{ totalApplications }}</h1>
            <p class="text-muted small mt-2">Student applications across all recruitment campaigns.</p>
          </div>
        </div>
      </div>

      <!-- Quick Actions Card -->
      <div class="col-md-12 col-lg-4">
        <div class="card h-100 shadow-sm border-0 border-top border-info border-4">
          <div class="card-body p-4">
            <h5 class="fw-bold mb-3 text-info">Quick Actions</h5>
            <div class="d-grid gap-2">
              <router-link to="/company/drives" class="btn btn-light border text-start d-flex justify-content-between align-items-center py-2">
                <span><i class="bi bi-plus-circle-fill text-primary me-2"></i> Manage/Create Drives</span>
                <i class="bi bi-chevron-right text-muted"></i>
              </router-link>
              <router-link to="/company/profile" class="btn btn-light border text-start d-flex justify-content-between align-items-center py-2">
                <span><i class="bi bi-person-fill text-success me-2"></i> View Profile Details</span>
                <i class="bi bi-chevron-right text-muted"></i>
              </router-link>
            </div>
          </div>
        </div>
      </div>

      <!-- Reports & Exports Card -->
      <div class="col-md-12 mt-4" v-if="approvalStatus === 'approved'">
        <div class="card shadow-sm border-0 border-top border-warning border-4">
          <div class="card-body p-4">
            <h5 class="fw-bold mb-3 text-warning">Reports & Exports</h5>
            <p class="text-muted">Export placement drive history to CSV format, or trigger/generate your monthly placement report containing analytics and statistical summaries.</p>
            <div class="d-flex gap-3">
              <button class="btn btn-outline-warning" @click="exportCSV" :disabled="exporting">
                <i class="bi bi-file-earmark-spreadsheet-fill me-1"></i>
                {{ exporting ? 'Exporting...' : 'Export Placements (CSV)' }}
              </button>
              <button class="btn btn-outline-primary" @click="generateReport" :disabled="generating">
                <i class="bi bi-file-earmark-pdf-fill me-1"></i>
                {{ generating ? 'Generating...' : 'Generate Monthly Report (PDF/HTML)' }}
              </button>
            </div>
            <div v-if="reportStatus" class="mt-3 alert alert-info py-2 px-3 small mb-0">
              {{ reportStatus }}
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { getCompanyDashboard, triggerPlacementsExport, triggerPlacementReport } from "@/api/company";

const loading = ref(true);
const companyName = ref("");
const approvalStatus = ref("");
const totalDrives = ref(0);
const totalApplications = ref(0);
const exporting = ref(false);
const generating = ref(false);
const reportStatus = ref("");

async function exportCSV() {
  exporting.value = true;
  reportStatus.value = "";
  try {
    const res = await triggerPlacementsExport();
    reportStatus.value = res.data.message || "CSV Export triggered successfully!";
    alert(res.data.message || "CSV Export started. Check notifications shortly!");
  } catch (err) {
    alert(err.response?.data?.message || "Failed to trigger export.");
  } finally {
    exporting.value = false;
  }
}

async function generateReport() {
  generating.value = true;
  reportStatus.value = "";
  try {
    const res = await triggerPlacementReport();
    reportStatus.value = res.data.message || "Monthly report generation triggered successfully!";
    alert(res.data.message || "Report generation started. Check notifications shortly!");
  } catch (err) {
    alert(err.response?.data?.message || "Failed to generate report.");
  } finally {
    generating.value = false;
  }
}

const statusBadgeClass = computed(() => {
  if (approvalStatus.value === "approved") return "bg-success";
  if (approvalStatus.value === "rejected") return "bg-danger";
  return "bg-warning text-dark";
});

async function loadStats() {
  loading.value = true;
  try {
    const res = await getCompanyDashboard();
    const data = res.data.data;
    companyName.value = data.company_name;
    approvalStatus.value = data.approval_status;
    totalDrives.value = data.placement_drives;
    totalApplications.value = data.applications;
  } catch (err) {
    console.error("Failed to load dashboard:", err);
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