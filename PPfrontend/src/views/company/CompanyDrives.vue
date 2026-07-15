<template>
  <div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2>My Placement Drives</h2>
        <p class="text-muted">Create and manage drives.</p>
      </div>
      <RouterLink class="btn btn-outline-secondary" to="/company/dashboard">Back</RouterLink>
    </div>

    <div class="mb-4">
      <button class="btn btn-primary" @click="toggleCreate">{{ showCreate ? 'Close' : 'Create Drive' }}</button>
    </div>

    <div v-if="showCreate" class="card mb-4">
      <div class="card-body">
        <h5 class="card-title fw-bold mb-3">{{ editingDriveId ? 'Edit Drive' : 'Create New Recruitment Drive' }}</h5>
        <form @submit.prevent="submitDriveForm">
          <div class="row g-3">
            <div class="col-md-6">
              <label class="form-label fw-semibold text-secondary small mb-1">Job Title</label>
              <input v-model.trim="form.job_title" class="form-control" placeholder="e.g. Senior Developer" required />
            </div>
            <div class="col-md-6">
              <label class="form-label fw-semibold text-secondary small mb-1">Job Type</label>
              <select v-model="form.job_type" class="form-select">
                <option value="full_time">Full Time</option>
                <option value="internship">Internship</option>
              </select>
            </div>
            <div class="col-12">
              <label class="form-label fw-semibold text-secondary small mb-1">Job Description</label>
              <textarea v-model.trim="form.job_description" class="form-control" rows="3" placeholder="Job duties, requirements, etc." required></textarea>
            </div>
            <div class="col-md-4">
              <label class="form-label fw-semibold text-secondary small mb-1">CTC (LPA)</label>
              <input v-model="form.ctc_lpa" type="number" step="0.01" class="form-control" placeholder="CTC in LPA" required/>
            </div>
            <div class="col-md-4">
              <label class="form-label fw-semibold text-secondary small mb-1">Location</label>
              <input v-model="form.location" class="form-control" placeholder="e.g. Bangalore, Remote" required/>
            </div>
            <div class="col-md-4">
              <label class="form-label fw-semibold text-secondary small mb-1">Application Deadline</label>
              <input v-model="form.application_deadline" type="date" class="form-control" required/>
            </div>
            <div class="col-md-4">
              <label class="form-label fw-semibold text-secondary small mb-1">Drive Date</label>
              <input v-model="form.drive_date" type="date" class="form-control" required/>
            </div>
            <div class="col-md-4">
              <label class="form-label fw-semibold text-secondary small mb-1">Min CGPA</label>
              <input v-model="form.min_cgpa" type="number" step="0.01" class="form-control" placeholder="Minimum CGPA required" required/>
            </div>
            <div class="col-md-4">
              <label class="form-label fw-semibold text-secondary small mb-1">Eligible Year</label>
              <select v-model.number="form.eligible_year" class="form-select" required>
                <option :value="null" disabled>Select Eligible Year</option>
                <option :value="1">1st Year</option>
                <option :value="2">2nd Year</option>
                <option :value="3">3rd Year</option>
                <option :value="4">4th Year</option>
                <option :value="5">5th Year</option>
                <option :value="30">3rd Year & Above</option>
                <option :value="100">Anyone</option>
                <option :value="40">Recent Passouts</option>
              </select>
            </div>
            <div class="col-12">
              <label class="form-label fw-semibold text-secondary small mb-1">Eligible Branches</label>
              <div class="d-flex flex-wrap gap-3 p-3 border rounded bg-light">
                <div v-for="branch in availableBranches" :key="branch" class="form-check">
                  <input
                    type="checkbox"
                    :id="'branch_' + branch"
                    :value="branch"
                    v-model="form.eligible_branches"
                    class="form-check-input"
                  />
                  <label :for="'branch_' + branch" class="form-check-label">{{ branch }}</label>
                </div>
              </div>
            </div>
          </div>
          <div class="mt-3">
            <button class="btn btn-success" :disabled="creating">{{ creating ? 'Saving...' : (editingDriveId ? 'Update Drive' : 'Create') }}</button>
          </div>
        </form>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div v-if="loading" class="text-center py-5"><div class="spinner-border text-primary"></div></div>

    <div v-else>
      <div class="row g-4">
        <div v-for="drive in drives" :key="drive.id" class="col-md-6">
          <div class="card">
            <div class="card-body">
              <h5 class="card-title">{{ drive.job_title }} <small class="text-muted">({{ drive.status }})</small></h5>
              <p class="card-text">Deadline: {{ drive.deadline }} • Applicants: {{ drive.applications }}</p>
              <div>
                <button class="btn btn-sm btn-outline-warning me-1" v-if="drive.status==='draft'" @click="startEdit(drive)">Edit</button>
                <button class="btn btn-sm btn-outline-primary me-1" v-if="drive.status==='draft'" @click="publish(drive.id)">Publish</button>
                <button class="btn btn-sm btn-outline-success me-1" v-if="drive.status==='active'" @click="complete(drive.id)">Complete</button>
                <button class="btn btn-sm btn-outline-danger" @click="cancel(drive.id)">Cancel</button>
                <router-link :to="`/company/drive/${drive.id}`" class="btn btn-sm btn-outline-secondary ms-2">View</router-link>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div v-if="drives.length===0" class="text-center py-5">No drives created yet.</div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from "vue";
import { RouterLink } from "vue-router";
import { getPlacementDrives, createPlacementDrive, publishDrive, completeDrive, cancelDrive, placement_drive_details, updatePlacementDrive } from "@/api/company";

const drives = ref([]);
const loading = ref(false);
const error = ref("");
const showCreate = ref(false);
const creating = ref(false);
const editingDriveId = ref(null);

const availableBranches = ['CSE', 'Computer Science', 'Data Science', 'IT', 'ECE', 'EE', 'ME', 'Civil'];

const form = reactive({
  job_title: "",
  job_type: "full_time",
  job_description: "",
  ctc_lpa: null,
  eligible_branches: [],
  min_cgpa: null,
  eligible_year: null,
  max_backlogs: 0,
  location: "",
  application_deadline: "",
  drive_date: "",
});

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const res = await getPlacementDrives();
    drives.value = res.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load drives.";
  } finally {
    loading.value = false;
  }
}

async function submitDriveForm() {
  creating.value = true;
  try {
    if (editingDriveId.value) {
      await updatePlacementDrive(editingDriveId.value, form);
      alert("Placement drive updated successfully.");
    } else {
      await createPlacementDrive(form);
      alert("Placement drive created successfully.");
    }
    showCreate.value = false;
    resetForm();
    load();
  } catch (err) {
    alert(err.response?.data?.message || 'Submission failed.');
  } finally {
    creating.value = false;
  }
}

function resetForm() {
  editingDriveId.value = null;
  Object.assign(form, {
    job_title: "",
    job_type: "full_time",
    job_description: "",
    ctc_lpa: null,
    eligible_branches: [],
    min_cgpa: null,
    eligible_year: null,
    max_backlogs: 0,
    location: "",
    application_deadline: "",
    drive_date: "",
  });
}

function toggleCreate() {
  if (showCreate.value) {
    showCreate.value = false;
    resetForm();
  } else {
    resetForm();
    showCreate.value = true;
  }
}

async function startEdit(drive) {
  try {
    const res = await placement_drive_details(drive.id);
    const d = res.data.data;
    
    editingDriveId.value = d.id;
    form.job_title = d.job_title;
    form.job_type = d.job_type;
    form.job_description = d.job_description;
    form.ctc_lpa = d.ctc_lpa;
    form.eligible_branches = d.eligible_branches || [];
    form.min_cgpa = d.min_cgpa;
    form.eligible_year = d.eligible_year;
    form.max_backlogs = d.max_backlogs;
    form.location = d.location;
    form.application_deadline = d.application_deadline;
    form.drive_date = d.drive_date;
    
    showCreate.value = true;
    window.scrollTo({ top: 0, behavior: 'smooth' });
  } catch (err) {
    alert("Failed to load drive details for editing.");
  }
}

async function publish(id) {
  try { await publishDrive(id); load(); } catch { alert('Publish failed.'); }
}
async function complete(id) { try { await completeDrive(id); load(); } catch { alert('Complete failed.'); } }
async function cancel(id) { try { await cancelDrive(id); load(); } catch { alert('Cancel failed.'); } }

onMounted(load);
</script>
