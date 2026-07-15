<template>
  <div class="container py-4">
    <div class="mb-4">
      <h2 class="fw-bold text-primary mb-1">Admin Dashboard</h2>
      <p class="text-muted">Monitor platform activity, review pending approvals, and manage placement drives.</p>
    </div>

    <div v-if="error" class="alert alert-danger shadow-sm mb-4">{{ error }}</div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else>
      <!-- Summary Cards Grid -->
      <div class="row g-4 mb-4">
        <div class="col-sm-6 col-xl-3" v-for="card in summaryCards" :key="card.title">
          <div class="card h-100 shadow-sm border-0">
            <div class="card-body text-center p-4">
              <div class="mb-2 display-6">{{ card.icon }}</div>
              <h6 class="card-title text-muted fw-semibold mb-2">{{ card.title }}</h6>
              <h3 class="fw-bold mb-1 text-dark">{{ card.value }}</h3>
              <span class="text-secondary small">{{ card.subtitle }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Quick Actions Grid -->
      <div class="row g-4">
        <div class="col-12">
          <div class="card shadow-sm border-0">
            <div class="card-body p-4">
              <h5 class="fw-bold mb-3 text-dark"><i class="bi bi-gear-fill text-primary me-2"></i>Quick Administrative Actions</h5>
              <div class="row g-3">
                <div class="col-md-6 col-lg-3">
                  <RouterLink to="/admin/pending-companies" class="btn btn-light border text-start w-100 py-3 d-flex justify-content-between align-items-center">
                    <span><i class="bi bi-hourglass-split text-warning me-2 fs-5"></i> Review Pending Companies</span>
                    <i class="bi bi-chevron-right text-muted"></i>
                  </RouterLink>
                </div>
                <div class="col-md-6 col-lg-3">
                  <RouterLink to="/admin/companies" class="btn btn-light border text-start w-100 py-3 d-flex justify-content-between align-items-center">
                    <span><i class="bi bi-building text-success me-2 fs-5"></i> Manage Companies</span>
                    <i class="bi bi-chevron-right text-muted"></i>
                  </RouterLink>
                </div>
                <div class="col-md-6 col-lg-3">
                  <RouterLink to="/admin/students" class="btn btn-light border text-start w-100 py-3 d-flex justify-content-between align-items-center">
                    <span><i class="bi bi-people text-info me-2 fs-5"></i> Manage Students</span>
                    <i class="bi bi-chevron-right text-muted"></i>
                  </RouterLink>
                </div>
                <div class="col-md-6 col-lg-3">
                  <RouterLink to="/admin/placement-drives" class="btn btn-light border text-start w-100 py-3 d-flex justify-content-between align-items-center">
                    <span><i class="bi bi-briefcase text-primary me-2 fs-5"></i> Manage Drives</span>
                    <i class="bi bi-chevron-right text-muted"></i>
                  </RouterLink>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Student Applications Table -->
      <div class="row g-4 mt-2">
        <div class="col-12">
          <div class="card shadow-sm border-0">
            <div class="card-header bg-white border-bottom py-3">
              <h5 class="fw-bold mb-0 text-dark"><i class="bi bi-file-earmark-text-fill text-primary me-2"></i>Student Applications</h5>
            </div>
            <div class="card-body p-0">
              <div class="table-responsive" style="max-height: 400px;">
                <table class="table table-hover align-middle mb-0">
                  <thead class="table-light sticky-top">
                    <tr>
                      <th style="width: 80px;">Sr. No.</th>
                      <th>Candidate Name</th>
                      <th>Placement Drive</th>
                      <th>Company</th>
                      <th>Applied Date</th>
                      <th>Status</th>
                      <th class="text-center">Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr v-for="(app, index) in applications" :key="app.id">
                      <td>{{ index + 1 }}</td>
                      <td>
                        <div class="fw-bold text-dark">{{ app.student_name }}</div>
                      </td>
                      <td>{{ app.drive_title }}</td>
                      <td>{{ app.company_name }}</td>
                      <td>{{ formatDate(app.applied_at) }}</td>
                      <td>
                        <span class="badge text-capitalize fs-8" :class="appStatusBadgeClass(app.status)">
                          {{ app.status }}
                        </span>
                      </td>
                      <td class="text-center">
                        <button class="btn btn-sm btn-primary py-1 px-3" @click="viewApplication(app.id)">
                          View
                        </button>
                      </td>
                    </tr>
                    <tr v-if="applications.length === 0">
                      <td colspan="7" class="text-center py-4 text-muted">No student applications submitted yet.</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Student Application Details Modal -->
    <div class="modal fade" id="adminAppDetailsModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content" v-if="selectedApplication">
          <div class="modal-header">
            <h5 class="modal-title fw-bold">Student Application Details</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="row mb-3">
              <div class="col-md-6 mb-2">
                <strong>Student Name:</strong> {{ selectedApplication.student_name }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Department:</strong> {{ selectedApplication.department }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Drive:</strong> {{ selectedApplication.drive_title }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Company:</strong> {{ selectedApplication.company_name }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Applied Date:</strong> {{ formatDate(selectedApplication.applied_at) }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Status:</strong> <span class="badge text-capitalize fs-8" :class="appStatusBadgeClass(selectedApplication.status)">{{ selectedApplication.status }}</span>
              </div>
            </div>
            
            <hr />

            <div class="mb-3" v-if="selectedApplication.student_remarks">
              <strong>Student Remarks:</strong>
              <p class="text-secondary small mt-1">{{ selectedApplication.student_remarks }}</p>
            </div>

            <div class="mb-3" v-if="selectedApplication.company_remarks">
              <strong>Company Remarks:</strong>
              <p class="text-secondary small mt-1">{{ selectedApplication.company_remarks }}</p>
            </div>

            <div class="row">
              <div class="col-12">
                <strong>Resume Link:</strong>
                <div class="mt-1" v-if="selectedApplication.resume_url">
                  <a :href="selectedApplication.resume_url" target="_blank" class="btn btn-outline-primary btn-sm">
                    <i class="bi bi-file-earmark-text-fill"></i> View Resume
                  </a>
                </div>
                <div class="mt-1 text-muted small" v-else>No resume uploaded.</div>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { RouterLink, useRouter } from "vue-router";
import { Modal } from "bootstrap";
import { getAdminDashboard, getAllApplications, getApplicationDetails } from "@/api/admin";

const router = useRouter();
const loading = ref(true);
const error = ref("");
const stats = ref({ students: 0, companies: 0, placement_drives: 0, applications: 0 });
const applications = ref([]);
const selectedApplication = ref(null);
let modalInstance = null;

const summaryCards = computed(() => [
  { title: "Students", value: stats.value.students, subtitle: "Student profiles", icon: "👩‍🎓" },
  { title: "Companies", value: stats.value.companies, subtitle: "Company accounts", icon: "🏢" },
  { title: "Drives", value: stats.value.placement_drives, subtitle: "Placement drives", icon: "📌" },
  { title: "Applications", value: stats.value.applications, subtitle: "Submitted applications", icon: "📝" },
]);

function getModal() {
  if (!modalInstance) {
    const el = document.getElementById("adminAppDetailsModal");
    if (el) {
      modalInstance = new Modal(el);
    }
  }
  return modalInstance;
}

async function viewApplication(id) {
  try {
    const res = await getApplicationDetails(id);
    selectedApplication.value = res.data.data;
    getModal()?.show();
  } catch {
    alert("Could not retrieve application details.");
  }
}

async function loadDashboard() {
  loading.value = true;
  error.value = "";

  try {
    const [statsRes, appsRes] = await Promise.all([
      getAdminDashboard(),
      getAllApplications()
    ]);
    stats.value = statsRes.data.data;
    applications.value = appsRes.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load dashboard metrics.";
  } finally {
    loading.value = false;
  }
}

function formatDate(val) {
  if (!val) return "-";
  return new Date(val).toLocaleDateString();
}

function appStatusBadgeClass(status) {
  if (status === "selected") return "bg-success";
  if (status === "rejected") return "bg-danger";
  if (status === "shortlisted") return "bg-info text-dark";
  if (status === "interviewing") return "bg-warning text-dark";
  return "bg-secondary text-white";
}



onMounted(loadDashboard);
</script>