<template>
  <div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2>Students</h2>
        <p class="text-muted">Manage student accounts and placement status.</p>
      </div>
      <div>
        <RouterLink class="btn btn-secondary me-2" to="/admin/dashboard">Back</RouterLink>
        <button class="btn btn-primary" @click="loadStudents">Reload</button>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-md-6">
        <input
          v-model.trim="searchQuery"
          @keyup.enter="searchStudents"
          class="form-control"
          placeholder="Search students by name, roll number or branch"
        />
      </div>
      <div class="col-md-2">
        <button class="btn btn-outline-primary w-100" @click="searchStudents">Search</button>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div class="table-responsive">
      <table class="table table-hover align-middle">
        <thead class="table-light">
          <tr>
            <th>Name</th>
            <th>Roll</th>
            <th>Branch</th>
            <th>Status</th>
            <th class="text-center">Active</th>
            <th class="text-center">Blacklisted</th>
            <th class="text-center">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="student in students" :key="student.id">
            <td>{{ student.full_name }}</td>
            <td>{{ student.roll_number }}</td>
            <td>{{ student.branch }}</td>
            <td>{{ student.placement_status || "open" }}</td>
            <td class="text-center">{{ student.is_active ? "Yes" : "No" }}</td>
            <td class="text-center">{{ student.is_blacklisted ? "Yes" : "No" }}</td>
            <td class="text-center">
              <div class="btn-group btn-group-sm">
                <button
                  class="btn btn-outline-primary"
                  @click="viewProfile(student.id)"
                >View Profile</button>
                <button
                  class="btn btn-outline-success"
                  v-if="!student.is_active"
                  @click="activate(student.id)"
                >Activate</button>
                <button
                  class="btn btn-outline-warning"
                  v-if="student.is_active"
                  @click="deactivate(student.id)"
                >Deactivate</button>
                <button
                  class="btn btn-outline-danger"
                  :disabled="student.is_blacklisted"
                  @click="blacklist(student.id)"
                >Blacklist</button>
              </div>
            </td>
          </tr>
          <tr v-if="students.length === 0">
            <td colspan="7" class="text-center py-4">No students found.</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Student Profile Details Modal -->
    <div class="modal fade" id="studentProfileModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog modal-lg">
        <div class="modal-content" v-if="selectedStudent">
          <div class="modal-header">
            <h5 class="modal-title fw-bold">Student Profile: {{ selectedStudent.full_name }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
            <div class="row mb-3">
              <div class="col-md-6 mb-2">
                <strong>Roll Number:</strong> {{ selectedStudent.roll_number }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Department:</strong> {{ selectedStudent.department }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Branch:</strong> {{ selectedStudent.branch }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Year of Study:</strong> Year {{ selectedStudent.current_year }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>CGPA:</strong> <span class="fw-bold">{{ selectedStudent.cgpa }}</span>
              </div>
              <div class="col-md-6 mb-2">
                <strong>Placement Status:</strong> <span class="badge text-capitalize" :class="placementStatusBadgeClass(selectedStudent.placement_status)">{{ selectedStudent.placement_status }}</span>
              </div>
            </div>
            <hr />
            <h6 class="fw-bold mb-3">Contact & Professional Links</h6>
            <div class="row mb-3">
              <div class="col-md-6 mb-2">
                <strong>Email:</strong> <a :href="`mailto:${selectedStudent.email}`">{{ selectedStudent.email }}</a>
              </div>
              <div class="col-md-6 mb-2">
                <strong>Phone:</strong> {{ selectedStudent.phone || '-' }}
              </div>
              <div class="col-md-6 mb-2">
                <strong>Resume Link:</strong>
                <span v-if="selectedStudent.resume_url">
                  <a :href="selectedStudent.resume_url" target="_blank" class="text-primary text-decoration-none"><i class="bi bi-file-earmark-text-fill"></i> View Resume</a>
                </span>
                <span v-else>-</span>
              </div>
              <div class="col-md-6 mb-2">
                <strong>LinkedIn:</strong>
                <span v-if="selectedStudent.linkedin_url">
                  <a :href="selectedStudent.linkedin_url" target="_blank" class="text-primary text-decoration-none"><i class="bi bi-linkedin"></i> LinkedIn</a>
                </span>
                <span v-else>-</span>
              </div>
              <div class="col-md-6 mb-2">
                <strong>GitHub:</strong>
                <span v-if="selectedStudent.github_url">
                  <a :href="selectedStudent.github_url" target="_blank" class="text-primary text-decoration-none"><i class="bi bi-github"></i> GitHub</a>
                </span>
                <span v-else>-</span>
              </div>
            </div>
            <hr />
            <div class="mb-3">
              <strong>Skills:</strong>
              <div class="mt-1 d-flex flex-wrap gap-1">
                <span v-for="skill in selectedStudent.skills" :key="skill" class="badge bg-secondary">{{ skill }}</span>
                <span v-if="!selectedStudent.skills || selectedStudent.skills.length === 0" class="text-muted small">None listed</span>
              </div>
            </div>
            <div class="mb-3">
              <strong>Certifications:</strong>
              <div class="mt-1 d-flex flex-wrap gap-1">
                <span v-for="cert in selectedStudent.certifications" :key="cert" class="badge bg-dark">{{ cert }}</span>
                <span v-if="!selectedStudent.certifications || selectedStudent.certifications.length === 0" class="text-muted small">None listed</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { RouterLink } from "vue-router";
import { Modal } from "bootstrap";
import {
  getAllStudents,
  searchStudents as searchStudentsApi,
  activateStudent,
  deactivateStudent,
  blacklistStudent,
  getStudentDetails
} from "@/api/admin";

const students = ref([]);
const searchQuery = ref("");
const error = ref("");

const selectedStudent = ref(null);
let modalInstance = null;

function getModal() {
  if (!modalInstance) {
    const el = document.getElementById("studentProfileModal");
    if (el) {
      modalInstance = new Modal(el);
    }
  }
  return modalInstance;
}

async function viewProfile(id) {
  try {
    const res = await getStudentDetails(id);
    selectedStudent.value = res.data.data;
    getModal()?.show();
  } catch {
    alert("Could not retrieve student profile.");
  }
}

function placementStatusBadgeClass(status) {
  if (status === "placed") return "bg-success";
  if (status === "not_interested") return "bg-secondary";
  return "bg-primary";
}

async function loadStudents() {
  error.value = "";
  try {
    const response = await getAllStudents();
    students.value = response.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load students.";
  }
}

async function searchStudents() {
  if (!searchQuery.value) {
    loadStudents();
    return;
  }

  error.value = "";
  try {
    const response = await searchStudentsApi(searchQuery.value);
    students.value = response.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Search failed.";
  }
}

async function activate(id) {
  try {
    await activateStudent(id);
    loadStudents();
  } catch {
    alert("Cannot activate student.");
  }
}

async function deactivate(id) {
  try {
    await deactivateStudent(id);
    loadStudents();
  } catch {
    alert("Cannot deactivate student.");
  }
}

async function blacklist(id) {
  const reason = prompt("Enter blacklist reason:");
  if (reason === null) return;
  try {
    await blacklistStudent(id, reason);
    loadStudents();
  } catch {
    alert("Cannot blacklist student.");
  }
}

onMounted(loadStudents);
</script>
