<template>
  <div class="container py-5">
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <div class="card shadow border-0">
          <div class="card-body p-5">
            <div class="d-flex justify-content-between align-items-center mb-4">
              <h2 class="fw-bold text-primary mb-0">
                {{ isEditing ? "Update Student Profile" : "Complete Student Profile" }}
              </h2>
              <router-link v-if="isEditing" class="btn btn-outline-secondary btn-sm" to="/student/dashboard">
                <i class="bi bi-arrow-left"></i> Dashboard
              </router-link>
            </div>

            <form @submit.prevent="submitForm">
              <!-- Academic Information (Disabled if Editing) -->
              <h5 class="fw-bold text-dark border-bottom pb-2 mb-3">Academic Information</h5>
              <div class="row mb-4">
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Full Name</label>
                  <input v-model.trim="form.full_name" class="form-control" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Roll Number</label>
                  <input v-model.trim="form.roll_number" class="form-control" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Branch</label>
                  <input v-model.trim="form.branch" class="form-control" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Department</label>
                  <input v-model.trim="form.department" class="form-control" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Current Academic Year</label>
                  <select class="form-select" v-model.number="form.current_year" required>
                    <option value="">Select Year</option>
                    <option v-for="year in 6" :key="year" :value="year">{{ year }}</option>
                  </select>
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Cumulative CGPA</label>
                  <input v-model.number="form.cgpa" type="number" step="0.01" min="0" max="10" class="form-control" required />
                </div>
              </div>

              <!-- Contact & Social Links (Always Editable) -->
              <h5 class="fw-bold text-dark border-bottom pb-2 mb-3">Contact & Professional Profiles</h5>
              <div class="row mb-4">
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Phone Number</label>
                  <input v-model.trim="form.phone" type="tel" class="form-control" placeholder="e.g. +91 9876543210" />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Resume URL</label>
                  <input v-model.trim="form.resume_url" type="url" class="form-control" placeholder="Link to Google Drive / OneDrive resume" />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">LinkedIn Profile URL</label>
                  <input v-model.trim="form.linkedin_url" type="url" class="form-control" placeholder="https://linkedin.com/in/..." />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">GitHub Profile URL</label>
                  <input v-model.trim="form.github_url" type="url" class="form-control" placeholder="https://github.com/..." />
                </div>
              </div>

              <!-- Skills & Certifications -->
              <h5 class="fw-bold text-dark border-bottom pb-2 mb-3">Skills & Certifications</h5>
              <div class="row mb-4">
                <div class="col-12 mb-3">
                  <label class="form-label fw-semibold">Skills (Comma-separated)</label>
                  <input v-model="form.skills_string" type="text" class="form-control" placeholder="e.g. Python, VueJS, SQL, Docker" />
                </div>
                <div class="col-12 mb-3">
                  <label class="form-label fw-semibold">Certifications (Comma-separated)</label>
                  <input v-model="form.certifications_string" type="text" class="form-control" placeholder="e.g. AWS Cloud Practitioner, Google IT Support" />
                </div>
              </div>

              <div v-if="error" class="alert alert-danger mb-4">{{ error }}</div>

              <button class="btn btn-primary w-100 py-2 fs-6 fw-bold" :disabled="submitting">
                {{ submitting ? "Saving Changes..." : (isEditing ? "Update Profile" : "Complete Profile") }}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, onMounted } from "vue";
import { useRouter } from "vue-router";
import { getProfile, createStudentProfile } from "@/api/profile";
import { getStudentProfile, updateStudentProfile } from "@/api/student";

const router = useRouter();
const submitting = ref(false);
const isEditing = ref(false);
const error = ref("");

const form = reactive({
  full_name: "",
  roll_number: "",
  branch: "",
  department: "",
  current_year: "",
  cgpa: "",
  phone: "",
  resume_url: "",
  linkedin_url: "",
  github_url: "",
  skills_string: "",
  certifications_string: ""
});

async function checkExistingProfile() {
  try {
    const profileRes = await getProfile();
    const data = profileRes.data.data;
    if (data.profile_completed) {
      isEditing.value = true;
      // Fetch details to prepopulate
      const detailRes = await getStudentProfile();
      const p = detailRes.data.data;
      form.full_name = p.full_name;
      form.roll_number = p.roll_number;
      form.branch = p.branch;
      form.department = p.department;
      form.current_year = p.current_year;
      form.cgpa = p.cgpa;
      form.phone = p.phone || "";
      form.resume_url = p.resume_url || "";
      form.linkedin_url = p.linkedin_url || "";
      form.github_url = p.github_url || "";
      
      if (p.skills && Array.isArray(p.skills)) {
        form.skills_string = p.skills.join(", ");
      } else {
        form.skills_string = "";
      }
      
      if (p.certifications && Array.isArray(p.certifications)) {
        form.certifications_string = p.certifications.join(", ");
      } else {
        form.certifications_string = "";
      }
    }
  } catch (err) {
    console.error("Failed to check student profile state:", err);
  }
}

async function submitForm() {
  submitting.value = true;
  error.value = "";

  const skills = form.skills_string.split(",").map(s => s.trim()).filter(Boolean);
  const certifications = form.certifications_string.split(",").map(s => s.trim()).filter(Boolean);

  try {
    if (isEditing.value) {
      const payload = {
        full_name: form.full_name,
        roll_number: form.roll_number,
        branch: form.branch,
        department: form.department,
        current_year: form.current_year,
        cgpa: form.cgpa,
        phone: form.phone,
        resume_url: form.resume_url,
        linkedin_url: form.linkedin_url,
        github_url: form.github_url,
        skills,
        certifications
      };
      await updateStudentProfile(payload);
      alert("Profile updated successfully!");
      router.push("/student/dashboard");
    } else {
      const payload = {
        full_name: form.full_name,
        roll_number: form.roll_number,
        branch: form.branch,
        department: form.department,
        current_year: form.current_year,
        cgpa: form.cgpa,
        phone: form.phone,
        resume_url: form.resume_url,
        linkedin_url: form.linkedin_url,
        github_url: form.github_url,
        skills,
        certifications
      };
      await createStudentProfile(payload);
      alert("Profile completed successfully!");
      router.push("/student/dashboard");
    }
  } catch (err) {
    error.value = err.response?.data?.message || "Failed to submit profile.";
  } finally {
    submitting.value = false;
  }
}

onMounted(checkExistingProfile);
</script>

<style scoped>
.card {
  box-shadow: 0 15px 30px rgba(0, 0, 0, 0.08) !important;
}
</style>