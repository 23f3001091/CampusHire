<template>
  <div class="container py-5">
    <div class="d-flex flex-column flex-md-row justify-content-between align-items-start align-items-md-center gap-3 mb-4">
      <div>
        <h2>Placement Drives</h2>
        <p class="text-muted">Review and manage placement drives and approval status.</p>
      </div>
      <div class="d-flex gap-2">
        <RouterLink class="btn btn-secondary" to="/admin/dashboard">Back</RouterLink>
        <button class="btn btn-primary" @click="loadDrives">Reload</button>
      </div>
    </div>

    <div class="row gy-3 mb-4">
      <div class="col-md-8">
        <input
          v-model.trim="searchQuery"
          @keyup.enter="searchDrives"
          class="form-control"
          placeholder="Search drives by company or job title"
        />
      </div>
      <div class="col-md-2">
        <button class="btn btn-outline-primary w-100" @click="searchDrives">Search</button>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div class="mb-5">
      <h5 class="mb-3">Pending approval</h5>
      <div class="table-responsive rounded shadow-sm border">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>Company</th>
              <th>Role</th>
              <th>Deadline</th>
              <th class="text-center">Applications</th>
              <th class="text-center">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in pendingDrives" :key="drive.id">
              <td>{{ drive.company_name }}</td>
              <td>{{ drive.job_title }}</td>
              <td>{{ formatDate(drive.application_deadline) }}</td>
              <td class="text-center">{{ drive.applications || 0 }}</td>
              <td class="text-center">
                <button class="btn btn-sm btn-outline-info me-1" @click="viewDrive(drive.id)">Details</button>
                <button class="btn btn-sm btn-success me-1" @click="approve(drive.id)">Approve</button>
                <button class="btn btn-sm btn-danger" @click="reject(drive.id)">Reject</button>
              </td>
            </tr>
            <tr v-if="pendingDrives.length === 0">
              <td colspan="5" class="text-center py-4">No pending placement drives.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div>
      <h5 class="mb-3">All drives</h5>
      <div class="table-responsive rounded shadow-sm border">
        <table class="table table-hover align-middle mb-0">
          <thead class="table-light">
            <tr>
              <th>Company</th>
              <th>Role</th>
              <th>Status</th>
              <th>Deadline</th>
              <th class="text-center">Applications</th>
              <th class="text-center">Details</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="drive in allDrives" :key="drive.id">
              <td>{{ drive.company_name }}</td>
              <td>{{ drive.job_title }}</td>
              <td>{{ drive.status }}</td>
              <td>{{ formatDate(drive.application_deadline) }}</td>
              <td class="text-center">{{ drive.applications || 0 }}</td>
              <td class="text-center">
                <button class="btn btn-sm btn-outline-info" @click="viewDrive(drive.id)">View</button>
              </td>
            </tr>
            <tr v-if="allDrives.length === 0">
              <td colspan="6" class="text-center py-4">No placement drives available.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { RouterLink, useRouter } from "vue-router";
import {
  getPendingPlacementDrives,
  getAllPlacementDrives,
  approvePlacementDrive,
  rejectPlacementDrive,
  searchPlacementDrives,
} from "@/api/admin";

const router = useRouter();
const pendingDrives = ref([]);
const allDrives = ref([]);
const searchQuery = ref("");
const error = ref("");

function formatDate(value) {
  if (!value) return "-";
  return new Date(value).toLocaleDateString();
}

async function loadDrives() {
  error.value = "";
  try {
    const [pending, all] = await Promise.all([
      getPendingPlacementDrives(),
      getAllPlacementDrives(),
    ]);
    pendingDrives.value = pending.data.data;
    allDrives.value = all.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Unable to load placement drives.";
  }
}

async function searchDrives() {
  if (!searchQuery.value) {
    loadDrives();
    return;
  }
  error.value = "";
  try {
    const response = await searchPlacementDrives(searchQuery.value);
    allDrives.value = response.data.data;
  } catch (err) {
    error.value = err.response?.data?.message || "Search failed.";
  }
}

async function approve(id) {
  try {
    await approvePlacementDrive(id);
    loadDrives();
  } catch {
    alert("Cannot approve drive.");
  }
}

async function reject(id) {
  const reason = prompt("Enter rejection reason:");
  if (reason === null) return;
  try {
    await rejectPlacementDrive(id, reason);
    loadDrives();
  } catch {
    alert("Cannot reject drive.");
  }
}

function viewDrive(id) {
  router.push(`/admin/placement-drive/${id}`);
}

onMounted(loadDrives);
</script>
