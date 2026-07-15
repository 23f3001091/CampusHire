<template>
  <div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2>Pending Companies</h2>
        <p class="text-muted">Review company registrations before approval.</p>
      </div>
      <RouterLink class="btn btn-outline-secondary" to="/admin/dashboard">
        Back
      </RouterLink>
    </div>

    <div v-if="error" class="alert alert-danger">
      {{ error }}
    </div>

    <div v-if="loading" class="text-center py-5">
      <div class="spinner-border text-primary"></div>
    </div>

    <div v-else class="card">
      <div class="table-responsive">
        <table class="table table-hover mb-0 align-middle">
          <thead class="table-light">
            <tr>
              <th>Company</th>
              <th>Industry</th>
              <th>HR Name</th>
              <th>Email</th>
              <th class="text-center">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="company in companies" :key="company.id">
              <td>{{ company.company_name }}</td>
              <td>{{ company.industry }}</td>
              <td>{{ company.hr_name }}</td>
              <td>{{ company.hr_email }}</td>
              <td class="text-center">
                <div class="btn-group btn-group-sm">
                  <button
                    class="btn btn-outline-primary"
                    @click="viewProfile(company.id)"
                  >
                    View Profile
                  </button>
                  <button
                    class="btn btn-success"
                    @click="approve(company.id)"
                  >
                    Approve
                  </button>
                  <button
                    class="btn btn-danger"
                    @click="reject(company.id)"
                  >
                    Reject
                  </button>
                </div>
              </td>
            </tr>
            <tr v-if="companies.length === 0">
              <td colspan="5" class="text-center py-4">
                No pending companies.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Company Profile Details Modal -->
    <div class="modal fade" id="companyProfileModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content" v-if="selectedCompany">
          <div class="modal-header">
            <h5 class="modal-title fw-bold">Company Profile: {{ selectedCompany.company_name }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body text-start">
            <div class="mb-3">
              <strong>Industry / Domain</strong>
              <div>{{ selectedCompany.industry }}</div>
            </div>
            <div class="mb-3">
              <strong>Website</strong>
              <div>
                <a v-if="selectedCompany.website" :href="selectedCompany.website" target="_blank" class="text-primary text-decoration-none">
                  <i class="bi bi-link-45deg"></i> {{ selectedCompany.website }}
                </a>
                <span v-else>-</span>
              </div>
            </div>
            <div class="mb-3">
              <strong>Description</strong>
              <div class="text-secondary small">{{ selectedCompany.description || 'No description provided.' }}</div>
            </div>
            <hr />
            <h6 class="fw-bold mb-3">HR Representative Details</h6>
            <div class="mb-2">
              <strong>Name:</strong> {{ selectedCompany.hr_name }}
            </div>
            <div class="mb-2">
              <strong>Email:</strong> <a :href="`mailto:${selectedCompany.hr_email}`">{{ selectedCompany.hr_email }}</a>
            </div>
            <div class="mb-2">
              <strong>Phone:</strong> {{ selectedCompany.hr_phone }}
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
  getPendingCompanies,
  approveCompany,
  rejectCompany,
  getCompanyDetails
} from "@/api/admin";

const companies = ref([]);
const loading = ref(true);
const error = ref("");

const selectedCompany = ref(null);
let modalInstance = null;

function getModal() {
  if (!modalInstance) {
    const el = document.getElementById("companyProfileModal");
    if (el) {
      modalInstance = new Modal(el);
    }
  }
  return modalInstance;
}

async function viewProfile(id) {
  try {
    const res = await getCompanyDetails(id);
    selectedCompany.value = res.data.data;
    getModal()?.show();
  } catch {
    alert("Could not retrieve company profile.");
  }
}

async function loadCompanies() {
  loading.value = true;
  try {
    companies.value = (await getPendingCompanies()).data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load companies.";
  } finally {
    loading.value = false;
  }
}

async function approve(id) {
  try {
    await approveCompany(id);
    loadCompanies();
  } catch {
    alert("Approval failed.");
  }
}

async function reject(id) {
  const reason = prompt("Enter rejection reason:");
  if (reason === null) return;
  try {
    await rejectCompany(id, reason);
    loadCompanies();
  } catch {
    alert("Rejection failed.");
  }
}

onMounted(loadCompanies);
</script>