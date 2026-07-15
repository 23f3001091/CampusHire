<template>
  <div class="container py-5">
    <div class="row justify-content-center">
      <div class="col-lg-8">
        <div class="card shadow border-0">
          <div class="card-body p-5">
            <div class="d-flex justify-content-between align-items-center mb-4">
              <h2 class="fw-bold text-primary mb-0">
                {{ isEditing ? "Update Company Profile" : "Complete Company Profile" }}
              </h2>
              <router-link v-if="isEditing" class="btn btn-outline-secondary btn-sm" to="/company/dashboard">
                <i class="bi bi-arrow-left"></i> Dashboard
              </router-link>
            </div>

            <form @submit.prevent="submitForm">
              <h5 class="fw-bold text-dark border-bottom pb-2 mb-3">Organization Details</h5>
              <div class="row mb-4">
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Company Name</label>
                  <input v-model.trim="form.company_name" class="form-control bg-light" :disabled="isEditing" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label fw-semibold">Industry / Domain</label>
                  <input v-model.trim="form.industry" class="form-control bg-light" :disabled="isEditing" required />
                </div>
                <div class="col-12 mb-3">
                  <label class="form-label fw-semibold">Corporate Website URL</label>
                  <input v-model.trim="form.website" type="url" class="form-control" placeholder="https://example.com" />
                </div>
              </div>

              <h5 class="fw-bold text-dark border-bottom pb-2 mb-3">HR Representative Details</h5>
              <div class="row mb-4">
                <div class="col-md-4 mb-3">
                  <label class="form-label fw-semibold">HR Contact Name</label>
                  <input v-model.trim="form.hr_name" class="form-control" required />
                </div>
                <div class="col-md-4 mb-3">
                  <label class="form-label fw-semibold">HR Contact Email</label>
                  <input v-model.trim="form.hr_email" type="email" class="form-control" required />
                </div>
                <div class="col-md-4 mb-3">
                  <label class="form-label fw-semibold">HR Contact Phone</label>
                  <input v-model.trim="form.hr_phone" class="form-control" required />
                </div>
              </div>

              <h5 class="fw-bold text-dark border-bottom pb-2 mb-3">About the Company</h5>
              <div class="row mb-4">
                <div class="col-12 mb-3">
                  <label class="form-label fw-semibold">Description / About</label>
                  <textarea v-model.trim="form.description" rows="4" class="form-control" placeholder="Briefly describe your company, work culture, and recruitment needs..."></textarea>
                </div>
              </div>

              <div v-if="error" class="alert alert-danger mb-4">{{ error }}</div>

              <button class="btn btn-primary w-100 py-2 fs-6 fw-bold" :disabled="submitting">
                {{ submitting ? "Saving Changes..." : (isEditing ? "Update Profile" : "Submit for Admin Review") }}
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
import { getProfile, createCompanyProfile } from "@/api/profile";
import { getCompanyProfile, updateCompanyProfile } from "@/api/company";

const router = useRouter();
const submitting = ref(false);
const isEditing = ref(false);
const error = ref("");

const form = reactive({
  company_name: "",
  industry: "",
  website: "",
  hr_name: "",
  hr_email: "",
  hr_phone: "",
  description: ""
});

async function checkExistingProfile() {
  try {
    const profileRes = await getProfile();
    const data = profileRes.data.data;
    if (data.profile_completed) {
      isEditing.value = true;
      // Fetch details to prepopulate
      const detailRes = await getCompanyProfile();
      const p = detailRes.data.data;
      form.company_name = p.company_name;
      form.industry = p.industry;
      form.website = p.website || "";
      form.hr_name = p.hr_name;
      form.hr_email = p.hr_email;
      form.hr_phone = p.hr_phone;
      form.description = p.description || "";
    }
  } catch (err) {
    console.error("Failed to check company profile state:", err);
  }
}

async function submitForm() {
  submitting.value = true;
  error.value = "";

  try {
    if (isEditing.value) {
      const payload = {
        website: form.website,
        hr_name: form.hr_name,
        hr_email: form.hr_email,
        hr_phone: form.hr_phone,
        description: form.description
      };
      await updateCompanyProfile(payload);
      alert("Profile updated successfully!");
      router.push("/company/dashboard");
    } else {
      const payload = {
        company_name: form.company_name,
        industry: form.industry,
        website: form.website,
        hr_name: form.hr_name,
        hr_email: form.hr_email,
        hr_phone: form.hr_phone,
        description: form.description
      };
      await createCompanyProfile(payload);
      alert("Profile submitted for admin review.");
      router.push("/waiting-approval");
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