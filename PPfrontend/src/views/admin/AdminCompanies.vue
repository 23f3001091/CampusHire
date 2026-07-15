<template>
  <div class="container py-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h2>Companies</h2>
        <p class="text-muted">Manage registered companies and account state.</p>
      </div>
      <div>
        <RouterLink class="btn btn-secondary me-2" to="/admin/dashboard">Back</RouterLink>
        <button class="btn btn-primary" @click="loadCompanies">Reload</button>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-md-6">
        <input
          v-model.trim="searchQuery"
          @keyup.enter="searchCompanies"
          class="form-control"
          placeholder="Search companies by name or industry"
        />
      </div>
      <div class="col-md-2">
        <button class="btn btn-outline-primary w-100" @click="searchCompanies">Search</button>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div class="table-responsive">
      <table class="table table-hover align-middle">
        <thead class="table-light">
          <tr>
            <th>Company</th>
            <th>Industry</th>
            <th>Status</th>
            <th class="text-center">Active</th>
            <th class="text-center">Blacklisted</th>
            <th class="text-center">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="company in companies" :key="company.id">
            <td>{{ company.company_name }}</td>
            <td>{{ company.industry }}</td>
            <td>{{ company.approval_status }}</td>
            <td class="text-center">{{ company.is_active ? "Yes" : "No" }}</td>
            <td class="text-center">{{ company.is_blacklisted ? "Yes" : "No" }}</td>
            <td class="text-center">
              <div class="btn-group btn-group-sm">
                <button
                  class="btn btn-outline-primary"
                  @click="viewProfile(company.id)"
                >View Profile</button>
                <button
                  class="btn btn-outline-success"
                  v-if="!company.is_active"
                  @click="activate(company.id)"
                >Activate</button>
                <button
                  class="btn btn-outline-warning"
                  v-if="company.is_active"
                  @click="deactivate(company.id)"
                >Deactivate</button>
                <button
                  class="btn btn-outline-danger"
                  :disabled="company.is_blacklisted"
                  @click="blacklist(company.id)"
                >Blacklist</button>
              </div>
            </td>
          </tr>
          <tr v-if="companies.length === 0">
            <td colspan="6" class="text-center py-4">No companies found.</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Company Profile Details Modal -->
    <div class="modal fade" id="companyProfileModal" tabindex="-1" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content" v-if="selectedCompany">
          <div class="modal-header">
            <h5 class="modal-title fw-bold">Company Profile: {{ selectedCompany.company_name }}</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
          </div>
          <div class="modal-body">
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
            <hr />
            <div class="mb-2">
              <strong>Approval Status:</strong> <span class="badge text-capitalize" :class="approvalBadgeClass(selectedCompany.approval_status)">{{ selectedCompany.approval_status }}</span>
            </div>
            <div class="mb-2">
              <strong>Account Active:</strong> {{ selectedCompany.is_active ? 'Yes' : 'No' }}
            </div>
            <div class="mb-2">
              <strong>Blacklisted:</strong> {{ selectedCompany.is_blacklisted ? 'Yes' : 'No' }}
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
  getAllCompanies,
  searchCompanies as searchCompaniesApi,
  activateCompany,
  deactivateCompany,
  blacklistCompany,
  getCompanyDetails
} from "@/api/admin";

const companies = ref([]);
const loading = ref(false);
const error = ref("");
const searchQuery = ref("");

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

function approvalBadgeClass(status) {
  if (status === "approved") return "bg-success";
  if (status === "rejected") return "bg-danger";
  return "bg-warning text-dark";
}

async function loadCompanies() {
  error.value = "";
  loading.value = true;
  try {
    const response = await getAllCompanies();
    companies.value = response.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load companies.";
  } finally {
    loading.value = false;
  }
}

async function searchCompanies() {
  if (!searchQuery.value) {
    loadCompanies();
    return;
  }
  error.value = "";
  loading.value = true;
  try {
    const response = await searchCompaniesApi(searchQuery.value);
    companies.value = response.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Search failed.";
  } finally {
    loading.value = false;
  }
}

async function activate(id) {
  try {
    await activateCompany(id);
    loadCompanies();
  } catch {
    alert("Cannot activate company.");
  }
}

async function deactivate(id) {
  try {
    await deactivateCompany(id);
    loadCompanies();
  } catch {
    alert("Cannot deactivate company.");
  }
}

async function blacklist(id) {
  const reason = prompt("Enter blacklist reason:");
  if (reason === null) return;
  try {
    await blacklistCompany(id, reason);
    loadCompanies();
  } catch {
    alert("Cannot blacklist company.");
  }
}

onMounted(loadCompanies);
</script>
