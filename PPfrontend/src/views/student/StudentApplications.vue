<template>
  <div class="container py-4">
    <!-- Header -->
    <div class="d-flex justify-content-between align-items-center mb-5">
      <div>
        <h2 class="fw-bold text-primary mb-1">Applications & Offers</h2>
        <p class="text-muted mb-0">Monitor your recruitment progress, view upcoming interviews, and manage job offers.</p>
      </div>
      <div class="d-flex gap-2">
        <button class="btn btn-primary btn-sm" @click="handleExport" :disabled="exporting">
          <i class="bi bi-file-earmark-spreadsheet me-1"></i>
          {{ exporting ? 'Exporting...' : 'Export Applications (CSV)' }}
        </button>
        <router-link class="btn btn-outline-secondary btn-sm" to="/student/dashboard">
          <i class="bi bi-arrow-left"></i> Back to Dashboard
        </router-link>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger shadow-sm mb-4">{{ error }}</div>

    <div class="row g-4">
      <!-- Applications List -->
      <div class="col-lg-8">
        <div class="card shadow-sm border-0 mb-4">
          <div class="card-header bg-white border-bottom py-3">
            <h5 class="fw-bold mb-0 text-dark">My Job Applications</h5>
          </div>
          <div class="card-body p-0">
            <div v-if="loadingApps" class="text-center py-5">
              <div class="spinner-border text-primary" role="status"></div>
            </div>
            <div v-else class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                  <tr>
                    <th>Company & Role</th>
                    <th>Applied Date</th>
                    <th>Status</th>
                    <th class="text-center">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="app in applications" :key="app.application_id">
                    <td>
                      <div class="fw-bold text-dark">{{ app.company }}</div>
                      <span class="text-secondary small">{{ app.job_title }}</span>
                    </td>
                    <td>{{ formatDate(app.applied_at) }}</td>
                    <td>
                      <span class="badge px-2 py-1 text-capitalize fs-8" :class="statusBadgeClass(app.status)">
                        {{ app.status }}
                      </span>
                    </td>
                    <td class="text-center">
                      <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-primary" @click="viewAppDetails(app)">
                          <i class="bi bi-info-circle"></i> Details
                        </button>
                        <button v-if="app.status === 'applied'" class="btn btn-outline-danger" @click="withdraw(app.application_id)">
                          <i class="bi bi-trash"></i> Withdraw
                        </button>
                      </div>
                    </td>
                  </tr>
                  <tr v-if="applications.length === 0">
                    <td colspan="4" class="text-center py-5 text-muted">
                      You have not applied to any drives yet.
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <!-- Offers Section -->
      <div class="col-lg-4">
        <div class="card shadow-sm border-0 border-top border-success border-4 mb-4">
          <div class="card-header bg-white border-bottom py-3">
            <h5 class="fw-bold mb-0 text-success">Job Offers Received</h5>
          </div>
          <div class="card-body p-3">
            <div v-if="loadingOffers" class="text-center py-4">
              <div class="spinner-border text-success" role="status"></div>
            </div>
            <div v-else>
              <div v-for="offer in offers" :key="offer.offer_id" class="card border mb-3 p-3 bg-light">
                <div class="d-flex justify-content-between align-items-start mb-2">
                  <h6 class="fw-bold text-dark mb-0">{{ offer.company }}</h6>
                  <span class="badge text-capitalize fs-8" :class="offerBadgeClass(offer.status)">{{ offer.status }}</span>
                </div>
                <div class="text-secondary small mb-1"><strong>Role:</strong> {{ offer.designation }}</div>
                <div class="text-secondary small mb-1"><strong>CTC:</strong> {{ offer.ctc_lpa }} LPA</div>
                <div class="text-secondary small mb-1"><strong>Location:</strong> {{ offer.location }}</div>
                <div v-if="offer.joining_date" class="text-secondary small mb-3"><strong>Joining:</strong> {{ formatDate(offer.joining_date) }}</div>
                
                <!-- Accept/Decline action buttons -->
                <div v-if="offer.status === 'issued'" class="d-flex gap-2 mt-2">
                  <button class="btn btn-sm btn-success w-50" @click="handleOffer(offer.offer_id, 'accepted')">
                    <i class="bi bi-check-lg"></i> Accept
                  </button>
                  <button class="btn btn-sm btn-outline-danger w-50" @click="handleOffer(offer.offer_id, 'declined')">
                    <i class="bi bi-x-lg"></i> Decline
                  </button>
                </div>
              </div>
              <div v-if="offers.length === 0" class="text-center py-4 text-muted small">
                No active job offers issued to you yet.
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Application Details & Interviews Dialog -->
    <div class="modal fade" id="appDetailsModal" tabindex="-1" aria-hidden="true" ref="appDetailsModalRef">
      <div class="modal-dialog modal-lg">
        <div class="modal-content" v-if="selectedAppDetails">
          <div class="modal-header">
            <h5 class="modal-title fw-bold">Application Details: {{ selectedAppDetails.company }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="row mb-4">
              <div class="col-md-6 mb-3">
                <strong>Position / Role</strong>
                <div class="text-dark fs-5 fw-semibold">{{ selectedAppDetails.job_title }}</div>
              </div>
              <div class="col-md-6 mb-3">
                <strong>Status</strong>
                <div>
                  <span class="badge text-capitalize fs-7" :class="statusBadgeClass(selectedAppDetails.status)">
                    {{ selectedAppDetails.status }}
                  </span>
                </div>
              </div>
            </div>

            <!-- Remarks/Rejection Remarks -->
            <div v-if="selectedAppDetails.company_remarks" class="alert alert-info mb-4">
              <strong>Recruiter Feedback:</strong> {{ selectedAppDetails.company_remarks }}
            </div>
            <div v-if="selectedAppDetails.rejection_reason" class="alert alert-danger mb-4">
              <strong>Rejection Reason:</strong> {{ selectedAppDetails.rejection_reason }}
            </div>

            <!-- Scheduled Interview Rounds -->
            <h6 class="fw-bold text-dark border-bottom pb-2 mb-3">Scheduled Interview Rounds</h6>
            <div class="table-responsive">
              <table class="table align-middle">
                <thead>
                  <tr>
                    <th>Round</th>
                    <th>Scheduled Time</th>
                    <th>Mode</th>
                    <th>Location or Meeting Link</th>
                    <th>Result</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="round in selectedAppDetails.interviews" :key="round.id">
                    <td>Round {{ round.round_number }}: {{ round.round_name }}</td>
                    <td>{{ formatDateTime(round.scheduled_at) }}</td>
                    <td><span class="badge bg-secondary text-capitalize">{{ round.mode }}</span></td>
                    <td class="text-wrap" style="max-width: 250px;">
                      <a v-if="round.mode === 'online'" :href="round.location_or_link" target="_blank" class="text-primary text-decoration-none">
                        <i class="bi bi-link-45deg"></i> Join Meeting
                      </a>
                      <span v-else>{{ round.location_or_link }}</span>
                    </td>
                    <td>
                      <span class="badge text-capitalize" :class="roundResultBadgeClass(round.result)">
                        {{ round.result }}
                      </span>
                    </td>
                  </tr>
                  <tr v-if="!selectedAppDetails.interviews || selectedAppDetails.interviews.length === 0">
                    <td colspan="5" class="text-center py-3 text-muted small">No interviews scheduled yet.</td>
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
import { ref, onMounted } from "vue";
import { Modal } from "bootstrap";
import { getApplications, getPlacementHistory, withdrawApplication, respondToOffer, getApplicationDetails, triggerCSVExport } from "@/api/student";

let modalInstance = null;

function getModal() {
  if (!modalInstance) {
    const el = document.getElementById("appDetailsModal");
    if (el) {
      modalInstance = new Modal(el);
    }
  }
  return modalInstance;
}

const loadingApps = ref(true);
const loadingOffers = ref(true);
const error = ref("");
const applications = ref([]);
const offers = ref([]);
const selectedAppDetails = ref(null);
const exporting = ref(false);

async function handleExport() {
  exporting.value = true;
  try {
    const res = await triggerCSVExport();
    alert(res.data.message || "CSV export started. Check notifications shortly!");
  } catch (err) {
    alert(err.response?.data?.message || "Failed to start export.");
  } finally {
    exporting.value = false;
  }
}

function statusBadgeClass(status) {
  if (status === "selected") return "bg-success";
  if (status === "rejected") return "bg-danger";
  if (status === "shortlisted") return "bg-info text-dark";
  if (status === "interviewing") return "bg-warning text-dark";
  return "bg-secondary text-white";
}

function offerBadgeClass(status) {
  if (status === "accepted") return "bg-success";
  if (status === "declined") return "bg-danger";
  if (status === "revoked") return "bg-secondary";
  return "bg-primary";
}

function roundResultBadgeClass(res) {
  if (res === "cleared") return "bg-success";
  if (res === "failed") return "bg-danger";
  return "bg-warning text-dark";
}

function formatDate(val) {
  if (!val) return "-";
  return new Date(val).toLocaleDateString();
}

function formatDateTime(val) {
  if (!val) return "-";
  return new Date(val).toLocaleString([], { dateStyle: 'short', timeStyle: 'short' });
}

async function loadApplications() {
  loadingApps.value = true;
  try {
    const res = await getApplications();
    applications.value = res.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Failed to load application history.";
  } finally {
    loadingApps.value = false;
  }
}

async function loadOffers() {
  loadingOffers.value = true;
  try {
    const res = await getPlacementHistory();
    offers.value = res.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Failed to load job offers.";
  } finally {
    loadingOffers.value = false;
  }
}

async function withdraw(appId) {
  if (!confirm("Are you sure you want to withdraw this application? This action is irreversible.")) return;
  try {
    await withdrawApplication(appId);
    alert("Application withdrawn successfully.");
    loadApplications();
  } catch (err) {
    alert(err.response?.data?.message || "Could not withdraw application.");
  }
}

async function viewAppDetails(app) {
  try {
    const res = await getApplicationDetails(app.application_id);
    selectedAppDetails.value = res.data.data;
    getModal()?.show();
  } catch {
    alert("Could not load application details.");
  }
}

async function handleOffer(offerId, responseStatus) {
  if (!confirm(`Are you sure you want to ${responseStatus === 'accepted' ? 'ACCEPT' : 'DECLINE'} this job offer?`)) return;
  try {
    await respondToOffer(offerId, responseStatus);
    alert(`You have successfully ${responseStatus} the job offer.`);
    loadOffers();
    loadApplications();
  } catch (err) {
    alert(err.response?.data?.message || "Failed to submit response.");
  }
}

onMounted(() => {
  loadApplications();
  loadOffers();
});
</script>

<style scoped>
.fs-7 {
  font-size: 0.85rem;
}
.fs-8 {
  font-size: 0.75rem;
}
.bg-unread {
  background-color: #f0fdf4;
}
</style>
