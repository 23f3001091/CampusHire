<template>
  <div class="container py-4">
    <!-- Header -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2 class="fw-bold text-primary mb-1">Recruitment Drive Management</h2>
        <p class="text-muted mb-0">Track student applications, schedule interview rounds, and issue offers.</p>
      </div>
      <router-link class="btn btn-outline-secondary btn-sm" to="/company/drives">
        <i class="bi bi-arrow-left"></i> Back to Drives
      </router-link>
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary" role="status"></div>
    </div>

    <div v-else-if="error" class="alert alert-danger shadow-sm">
      {{ error }}
    </div>

    <div v-else class="row g-4">
      <!-- Drive Details Summary -->
      <div class="col-lg-4">
        <div class="card shadow-sm border-0 border-top border-primary border-4 h-100">
          <div class="card-body p-4">
            <div class="d-flex justify-content-between align-items-start mb-3">
              <h4 class="fw-bold mb-0 text-dark">{{ drive.job_title }}</h4>
              <span class="badge rounded-pill text-capitalize" :class="statusBadgeClass(drive.status)">
                {{ drive.status }}
              </span>
            </div>
            <p class="text-muted small mb-3"><i class="bi bi-geo-alt-fill me-1"></i> {{ drive.location }} • {{ formatJobType(drive.job_type) }}</p>
            <hr />
            <div class="mb-3">
              <span class="text-muted fw-semibold small d-block">Compensation Package</span>
              <span class="fs-5 fw-bold text-success">{{ drive.ctc_lpa }} LPA</span>
            </div>
            <div class="mb-3">
              <span class="text-muted fw-semibold small d-block">Eligible Criteria</span>
              <span class="fw-medium text-dark">CGPA: {{ drive.min_cgpa }} • Year: {{ formatEligibleYear(drive.eligible_year) }}</span>
              <span class="text-muted small d-block mt-1">Branches: {{ formatList(drive.eligible_branches) }}</span>
            </div>
            <div class="mb-3">
              <span class="text-muted fw-semibold small d-block">Timeline Dates</span>
              <span class="text-dark d-block"><strong>Deadline:</strong> {{ formatDate(drive.application_deadline) }}</span>
              <span class="text-dark d-block"><strong>Drive Date:</strong> {{ formatDate(drive.drive_date) }}</span>
            </div>
            <hr />
            <div>
              <span class="text-muted fw-semibold small d-block mb-1">Description</span>
              <p class="text-secondary small mb-0">{{ drive.job_description }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Applicant Students list -->
      <div class="col-lg-8">
        <div class="card shadow-sm border-0 h-100">
          <div class="card-header bg-white border-bottom py-3">
            <h5 class="fw-bold mb-0 text-dark">Student Applications ({{ applicants.length }})</h5>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                  <tr>
                    <th>Student Name</th>
                    <th>Roll Number / branch</th>
                    <th>CGPA</th>
                    <th>Status</th>
                    <th class="text-center">Action</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="app in applicants" :key="app.application_id">
                    <td>
                      <div class="fw-bold text-dark">{{ app.student_name }}</div>
                      <span class="text-muted small">{{ app.applied_at ? formatDate(app.applied_at) : '-' }}</span>
                    </td>
                    <td>
                      <div>{{ app.roll_number }}</div>
                      <span class="text-muted small text-uppercase">{{ app.branch }}</span>
                    </td>
                    <td>
                      <span class="fw-semibold">{{ app.cgpa }}</span>
                    </td>
                    <td>
                      <span class="badge text-capitalize fs-8 px-2 py-1" :class="appStatusBadgeClass(app.status)">
                        {{ app.status }}
                      </span>
                    </td>
                    <td class="text-center">
                      <!-- Action buttons depending on state -->
                      <div class="btn-group btn-group-sm">
                        <button class="btn btn-outline-info" @click="openReviewModal(app)" title="Review Application">
                          <i class="bi bi-file-earmark-person"></i> Review
                        </button>
                        <!-- If Applied -->
                        <template v-if="app.status === 'applied'">
                          <button class="btn btn-outline-success" @click="updateStatus(app.application_id, 'shortlisted')" title="Shortlist Candidate">
                            <i class="bi bi-check-circle"></i> Shortlist
                          </button>
                          <button class="btn btn-outline-danger" @click="rejectCandidate(app.application_id)" title="Reject Candidate">
                            <i class="bi bi-x-circle"></i> Reject
                          </button>
                        </template>

                        <!-- If Shortlisted or Interviewing -->
                        <template v-else-if="app.status === 'shortlisted' || app.status === 'interviewing'">
                          <button class="btn btn-outline-primary" @click="openInterviewModal(app)" title="Schedule Interview">
                            <i class="bi bi-calendar-plus"></i> Interview
                          </button>
                          <button class="btn btn-outline-success" @click="updateStatus(app.application_id, 'selected')" title="Mark Selected">
                            <i class="bi bi-award"></i> Select
                          </button>
                          <button class="btn btn-outline-danger" @click="rejectCandidate(app.application_id)" title="Reject Candidate">
                            <i class="bi bi-x-circle"></i> Reject
                          </button>
                        </template>

                        <!-- If Selected -->
                        <template v-else-if="app.status === 'selected'">
                          <button class="btn btn-success text-white" @click="openOfferModal(app)" title="Issue Offer Letter">
                            <i class="bi bi-file-earmark-pdf"></i> Issue Offer
                          </button>
                        </template>

                        <button class="btn btn-light" @click="viewCandidateInterviews(app)" title="View Interviews history">
                          <i class="bi bi-eye"></i> Rounds
                        </button>
                      </div>
                    </td>
                  </tr>
                  <tr v-if="applicants.length === 0">
                    <td colspan="5" class="text-center py-5 text-muted">
                      No applications submitted for this placement drive yet.
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Interview Scheduling Modal -->
    <div class="modal fade" id="interviewModal" tabindex="-1" aria-hidden="true" ref="interviewModalRef">
      <div class="modal-dialog">
        <div class="modal-content">
          <form @submit.prevent="submitInterview">
            <div class="modal-header">
              <h5 class="modal-title fw-bold">Schedule Interview: {{ selectedApp?.student_name }}</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label">Round Number</label>
                <input v-model.number="interviewForm.round_number" type="number" min="1" class="form-control" required />
              </div>
              <div class="mb-3">
                <label class="form-label">Round Name</label>
                <input v-model.trim="interviewForm.round_name" type="text" class="form-control" placeholder="e.g. Technical Round 1, HR Interview" required />
              </div>
              <div class="row">
                <div class="col-6 mb-3">
                  <label class="form-label">Date</label>
                  <input v-model="interviewForm.date" type="date" class="form-control" required />
                </div>
                <div class="col-6 mb-3">
                  <label class="form-label">Time</label>
                  <input v-model="interviewForm.time" type="time" class="form-control" required />
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label">Mode</label>
                <select v-model="interviewForm.mode" class="form-select" required>
                  <option value="online">Online Meeting</option>
                  <option value="offline">Offline / In-person</option>
                </select>
              </div>
              <div class="mb-3">
                <label class="form-label">Location or Meeting Link</label>
                <input v-model.trim="interviewForm.location_or_link" type="text" class="form-control" placeholder="e.g. Google Meet link or Seminar Hall 1" required />
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-primary" :disabled="submitting">
                {{ submitting ? 'Scheduling...' : 'Schedule Round' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- Issue Offer Modal -->
    <div class="modal fade" id="offerModal" tabindex="-1" aria-hidden="true" ref="offerModalRef">
      <div class="modal-dialog">
        <div class="modal-content">
          <form @submit.prevent="submitOffer">
            <div class="modal-header">
              <h5 class="modal-title fw-bold">Issue Job Offer: {{ selectedApp?.student_name }}</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label class="form-label">Designation</label>
                <input v-model.trim="offerForm.designation" type="text" class="form-control" placeholder="e.g. Associate Software Engineer" required />
              </div>
              <div class="mb-3">
                <label class="form-label">CTC (LPA)</label>
                <input v-model.number="offerForm.ctc_lpa" type="number" step="0.01" min="0" class="form-control" required />
              </div>
              <div class="mb-3">
                <label class="form-label">Work Location</label>
                <input v-model.trim="offerForm.location" type="text" class="form-control" placeholder="e.g. Bangalore, Hyderabad" required />
              </div>
              <div class="mb-3">
                <label class="form-label">Tentative Joining Date</label>
                <input v-model="offerForm.joining_date" type="date" class="form-control" required />
              </div>
            </div>
            <div class="modal-footer">
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
              <button type="submit" class="btn btn-success" :disabled="submitting">
                {{ submitting ? 'Issuing...' : 'Issue Offer Letter' }}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- Review Candidate Modal -->
    <div class="modal fade" id="reviewModal" tabindex="-1" aria-hidden="true" ref="reviewModalRef">
      <div class="modal-dialog modal-lg">
        <div class="modal-content border-0 shadow">
          <div class="modal-header bg-primary text-white">
            <h5 class="modal-title fw-bold"><i class="bi bi-person-badge-fill me-2"></i>Review Candidate Profile</h5>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body p-4" v-if="loadingReview">
            <div class="text-center py-5">
              <div class="spinner-border text-primary" role="status"></div>
            </div>
          </div>
          <div class="modal-body p-4" v-else-if="reviewError">
            <div class="alert alert-danger">{{ reviewError }}</div>
          </div>
          <div class="modal-body p-4" v-else-if="reviewData">
            <!-- Student Information Cards -->
            <div class="row g-3 mb-4">
              <div class="col-md-7">
                <h4 class="fw-bold mb-1 text-dark">{{ reviewData.student.full_name }}</h4>
                <p class="text-secondary mb-3"><i class="bi bi-card-text me-1"></i> Roll Number: {{ reviewData.student.roll_number }}</p>
                
                <div class="row g-2 mb-3">
                  <div class="col-6">
                    <span class="text-muted small d-block">Department</span>
                    <strong>{{ reviewData.student.department }}</strong>
                  </div>
                  <div class="col-6">
                    <span class="text-muted small d-block">Branch</span>
                    <strong>{{ reviewData.student.branch }}</strong>
                  </div>
                </div>

                <div class="row g-2 mb-3">
                  <div class="col-6">
                    <span class="text-muted small d-block">Academic Year</span>
                    <strong>Year {{ reviewData.student.current_year }}</strong>
                  </div>
                  <div class="col-6">
                    <span class="text-muted small d-block">Cumulative CGPA</span>
                    <strong class="text-primary fs-5">{{ reviewData.student.cgpa }}</strong>
                  </div>
                </div>
              </div>
              
              <!-- Contact Details and Links -->
              <div class="col-md-5 border-start ps-md-4">
                <h5 class="fw-bold mb-3 text-secondary">Contact & Links</h5>
                <p class="mb-2"><i class="bi bi-telephone-fill text-muted me-2"></i>{{ reviewData.student.phone || 'No phone provided' }}</p>
                
                <div class="d-flex flex-column gap-2 mt-3">
                  <a v-if="reviewData.student.resume_url" :href="reviewData.student.resume_url" target="_blank" class="btn btn-sm btn-outline-primary text-start">
                    <i class="bi bi-file-earmark-pdf me-2"></i>View Student Resume
                  </a>
                  <a v-if="reviewData.student.linkedin_url" :href="reviewData.student.linkedin_url" target="_blank" class="btn btn-sm btn-outline-secondary text-start">
                    <i class="bi bi-linkedin me-2"></i>LinkedIn Profile
                  </a>
                  <a v-if="reviewData.student.github_url" :href="reviewData.student.github_url" target="_blank" class="btn btn-sm btn-outline-dark text-start">
                    <i class="bi bi-github me-2"></i>GitHub Profile
                  </a>
                </div>
              </div>
            </div>
            
            <hr />

            <!-- Skills and Certifications -->
            <div class="row g-3 mb-4">
              <div class="col-md-6">
                <h5 class="fw-bold mb-2 text-secondary">Key Skills</h5>
                <div class="d-flex flex-wrap gap-1">
                  <span v-for="skill in reviewData.student.skills" :key="skill" class="badge bg-primary bg-opacity-10 text-primary border border-primary border-opacity-25 px-2 py-1">{{ skill }}</span>
                  <span v-if="!reviewData.student.skills || reviewData.student.skills.length === 0" class="text-muted small">None listed</span>
                </div>
              </div>
              <div class="col-md-6">
                <h5 class="fw-bold mb-2 text-secondary">Certifications</h5>
                <ul class="mb-0 ps-3 text-secondary small">
                  <li v-for="cert in reviewData.student.certifications" :key="cert">{{ cert }}</li>
                  <li v-if="!reviewData.student.certifications || reviewData.student.certifications.length === 0" class="list-unstyled text-muted ps-0">None listed</li>
                </ul>
              </div>
            </div>

            <hr />

            <!-- Application Status Actions -->
            <div class="bg-light p-3 rounded">
              <h5 class="fw-bold mb-3 text-dark"><i class="bi bi-sliders me-2"></i>Shortlist / Application Action</h5>
              <div class="d-flex align-items-center gap-3">
                <label class="fw-semibold text-secondary mb-0">Update Status:</label>
                
                <div class="form-check form-check-inline">
                  <input class="form-check-input" type="radio" :id="'status_shortlist_' + reviewData.application_id" value="shortlisted" v-model="reviewStatus" :disabled="['interviewing', 'selected', 'rejected'].includes(reviewData.status)" />
                  <label class="form-check-label fw-bold text-success" :for="'status_shortlist_' + reviewData.application_id">Shortlist</label>
                </div>
                
                <div class="form-check form-check-inline">
                  <input class="form-check-input" type="radio" :id="'status_waiting_' + reviewData.application_id" value="applied" v-model="reviewStatus" :disabled="['interviewing', 'selected', 'rejected'].includes(reviewData.status)" />
                  <label class="form-check-label fw-bold text-warning" :for="'status_waiting_' + reviewData.application_id">Waiting / Applied</label>
                </div>
                
                <div class="form-check form-check-inline">
                  <input class="form-check-input" type="radio" :id="'status_reject_' + reviewData.application_id" value="rejected" v-model="reviewStatus" />
                  <label class="form-check-label fw-bold text-danger" :for="'status_reject_' + reviewData.application_id">Reject</label>
                </div>
              </div>
              <div class="mt-3">
                <label class="form-label small fw-semibold text-secondary">Company Review Remarks (Optional)</label>
                <textarea v-model="reviewRemarks" class="form-control" rows="2" placeholder="e.g. Good programming concepts, strong communication skills..."></textarea>
              </div>
            </div>
          </div>
          <div class="modal-footer" v-if="reviewData">
            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Back</button>
            <button type="button" class="btn btn-primary" :disabled="updatingReview" @click="saveReviewStatus">
              {{ updatingReview ? 'Saving...' : 'Save & Update' }}
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- View Interviews Rounds Sidebar/Modal Drawer -->
    <div class="modal fade" id="roundsModal" tabindex="-1" aria-hidden="true" ref="roundsModalRef">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title fw-bold">Interview Rounds: {{ selectedApp?.student_name }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="table-responsive">
              <table class="table align-middle">
                <thead>
                  <tr>
                    <th>Round</th>
                    <th>Scheduled At</th>
                    <th>Mode</th>
                    <th>Meeting / Location</th>
                    <th>Status</th>
                    <th class="text-center">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="round in activeInterviews" :key="round.id">
                    <td><strong>Round {{ round.round_number }}:</strong> {{ round.round_name }}</td>
                    <td>{{ formatDateTime(round.scheduled_at) }}</td>
                    <td><span class="badge bg-secondary text-capitalize">{{ round.mode }}</span></td>
                    <td class="text-truncate" style="max-width: 150px;" :title="round.location_or_link">
                      {{ round.location_or_link }}
                    </td>
                    <td>
                      <span class="badge text-capitalize" :class="roundResultBadgeClass(round.result)">
                        {{ round.result }}
                      </span>
                    </td>
                    <td class="text-center">
                      <div v-if="round.result === 'pending'" class="btn-group btn-group-sm">
                        <button class="btn btn-outline-success btn-xs" @click="updateRoundResult(round.id, 'cleared')">Pass</button>
                        <button class="btn btn-outline-danger btn-xs" @click="updateRoundResult(round.id, 'failed')">Fail</button>
                      </div>
                      <button class="btn btn-sm btn-outline-secondary ms-1" @click="removeInterviewRound(round.id)">
                        <i class="bi bi-trash"></i>
                      </button>
                    </td>
                  </tr>
                  <tr v-if="activeInterviews.length === 0">
                    <td colspan="6" class="text-center py-4 text-muted">No interview rounds scheduled yet.</td>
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
import { useRoute } from "vue-router";
import { Modal } from "bootstrap";
import {
  placement_drive_details,
  getDriveApplications,
  updateApplicationStatus,
  scheduleInterview,
  getInterviews,
  updateInterviewResult,
  deleteInterview,
  issueOffer,
  getApplicationDetails
} from "@/api/company";

// Bootstrap Modal trigger helper
let modalInstances = {};

function getModal(id) {
  if (!modalInstances[id]) {
    const el = document.getElementById(id);
    if (el) {
      modalInstances[id] = new Modal(el);
    }
  }
  return modalInstances[id];
}

const route = useRoute();
const loading = ref(true);
const error = ref("");
const drive = ref(null);
const applicants = ref([]);

const selectedApp = ref(null);
const activeInterviews = ref([]);
const submitting = ref(false);

// Review Candidate Modal states
const loadingReview = ref(false);
const reviewError = ref("");
const reviewData = ref(null);
const reviewStatus = ref(null);
const reviewRemarks = ref("");
const updatingReview = ref(false);

const interviewForm = ref({
  round_number: 1,
  round_name: "",
  date: "",
  time: "",
  mode: "online",
  location_or_link: ""
});

const offerForm = ref({
  designation: "",
  ctc_lpa: 0,
  location: "",
  joining_date: ""
});

function statusBadgeClass(status) {
  if (status === "active") return "bg-success";
  if (status === "completed") return "bg-info";
  if (status === "cancelled") return "bg-danger";
  return "bg-secondary";
}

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

function formatJobType(val) {
  if (val === "full_time") return "Full-Time";
  if (val === "internship") return "Internship";
  return val;
}

function formatDate(val) {
  if (!val) return "-";
  return new Date(val).toLocaleDateString();
}

function formatDateTime(val) {
  if (!val) return "-";
  return new Date(val).toLocaleString([], { dateStyle: 'short', timeStyle: 'short' });
}

function formatList(val) {
  if (!val) return "Any";
  if (Array.isArray(val)) return val.join(", ");
  return val;
}

async function loadData() {
  loading.value = true;
  error.value = "";
  try {
    const [driveRes, appRes] = await Promise.all([
      placement_drive_details(route.params.id),
      getDriveApplications(route.params.id)
    ]);
    drive.value = driveRes.data.data;
    applicants.value = appRes.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Failed to load drive management details.";
  } finally {
    loading.value = false;
  }
}

async function updateStatus(applicationId, newStatus) {
  try {
    await updateApplicationStatus(applicationId, newStatus);
    alert(`Application status updated to ${newStatus}.`);
    loadData();
  } catch (err) {
    alert(err.response?.data?.message || "Failed to update candidate status.");
  }
}

function rejectCandidate(applicationId) {
  const reason = prompt("Enter rejection remarks (optional):");
  if (reason === null) return;
  updateApplicationStatus(applicationId, "rejected", reason)
    .then(() => {
      alert("Application marked as rejected.");
      loadData();
    })
    .catch((err) => {
      alert(err.response?.data?.message || "Operation failed.");
    });
}

// Interview Modals
function openInterviewModal(app) {
  selectedApp.value = app;
  interviewForm.value = {
    round_number: 1,
    round_name: "",
    date: "",
    time: "",
    mode: "online",
    location_or_link: ""
  };
  getModal("interviewModal")?.show();
}

async function submitInterview() {
  submitting.value = true;
  try {
    const dt = `${interviewForm.value.date} ${interviewForm.value.time}`;
    const payload = {
      round_number: interviewForm.value.round_number,
      round_name: interviewForm.value.round_name,
      scheduled_at: dt,
      mode: interviewForm.value.mode,
      location_or_link: interviewForm.value.location_or_link
    };
    await scheduleInterview(selectedApp.value.application_id, payload);
    alert("Interview scheduled successfully.");
    getModal("interviewModal")?.hide();
    loadData();
  } catch (err) {
    alert(err.response?.data?.message || "Failed to schedule interview.");
  } finally {
    submitting.value = false;
  }
}

// Offer Modals
function openOfferModal(app) {
  selectedApp.value = app;
  offerForm.value = {
    designation: "",
    ctc_lpa: drive.value.ctc_lpa,
    location: drive.value.location,
    joining_date: ""
  };
  getModal("offerModal")?.show();
}

async function submitOffer() {
  submitting.value = true;
  try {
    await issueOffer(selectedApp.value.application_id, offerForm.value);
    alert("Job Offer issued to student successfully.");
    getModal("offerModal")?.hide();
    loadData();
  } catch (err) {
    alert(err.response?.data?.message || "Failed to issue offer.");
  } finally {
    submitting.value = false;
  }
}

// Rounds Modal History
async function viewCandidateInterviews(app) {
  selectedApp.value = app;
  activeInterviews.value = [];
  try {
    const res = await getInterviews(app.application_id);
    activeInterviews.value = res.data.data;
    getModal("roundsModal")?.show();
  } catch {
    alert("Could not load candidate interviews.");
  }
}

async function updateRoundResult(interviewId, result) {
  try {
    await updateInterviewResult(interviewId, result);
    alert(`Interview round marked as ${result}.`);
    // Reload candidate list & interviews dialog
    const res = await getInterviews(selectedApp.value.application_id);
    activeInterviews.value = res.data.data;
    loadData();
  } catch (err) {
    alert(err.response?.data?.message || "Could not update round result.");
  }
}

async function removeInterviewRound(interviewId) {
  if (!confirm("Are you sure you want to cancel and delete this interview round?")) return;
  try {
    await deleteInterview(interviewId);
    alert("Interview round deleted.");
    const res = await getInterviews(selectedApp.value.application_id);
    activeInterviews.value = res.data.data;
    loadData();
  } catch (err) {
    alert(err.response?.data?.message || "Could not delete interview.");
  }
}

async function openReviewModal(app) {
  selectedApp.value = app;
  reviewData.value = null;
  reviewError.value = "";
  loadingReview.value = true;
  reviewRemarks.value = "";
  reviewStatus.value = app.status;
  getModal("reviewModal")?.show();
  try {
    const res = await getApplicationDetails(app.application_id);
    reviewData.value = res.data.data;
    reviewRemarks.value = res.data.data.company_remarks || "";
  } catch (err) {
    reviewError.value = err.response?.data?.message || "Failed to load candidate review data.";
  } finally {
    loadingReview.value = false;
  }
}

async function saveReviewStatus() {
  updatingReview.value = true;
  try {
    await updateApplicationStatus(reviewData.value.application_id, reviewStatus.value, reviewRemarks.value);
    alert("Application reviewed and status updated successfully.");
    getModal("reviewModal")?.hide();
    loadData();
  } catch (err) {
    alert(err.response?.data?.message || "Failed to update review status.");
  } finally {
    updatingReview.value = false;
  }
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

onMounted(() => {
  loadData();
});
</script>

<style scoped>
.fs-7 {
  font-size: 0.85rem;
}
.fs-8 {
  font-size: 0.75rem;
}
.btn-xs {
  font-size: 0.7rem;
  padding: 2px 6px;
}
.bg-primary-subtle {
  background-color: #e0e7ff !important;
}
.bg-success-subtle {
  background-color: #dcfce7 !important;
}
</style>
