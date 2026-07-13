<template>

<div class="auth-page">

<div class="container">

<div class="row justify-content-center">

<div class="col-lg-6">

<div class="card shadow">

<div class="card-body text-center p-5">

<!-- Pending Approval State -->
<template v-if="approvalStatus === 'pending'">
<i class="bi bi-hourglass-split display-1 text-warning"></i>

<h2 class="mt-4">
Approval Pending
</h2>

<p class="lead">
Your company profile has been submitted successfully.
</p>

<p class="text-muted">
Please wait for the administrator to approve your company.
You will be able to access the dashboard once approved.
</p>
</template>

<!-- Rejected State -->
<template v-else-if="approvalStatus === 'rejected'">
<i class="bi bi-x-circle display-1 text-danger"></i>

<h2 class="mt-4 text-danger">
Application Rejected
</h2>

<p class="lead">
Unfortunately, your company application has been rejected.
</p>

<div v-if="rejectionReason" class="alert alert-danger mt-3" role="alert">
<strong>Reason:</strong> {{ rejectionReason }}
</div>

<p class="text-muted">
If you believe this is a mistake, please contact the administrator for more information.
</p>
</template>

<button
class="btn btn-outline-danger mt-3"
@click="logout">

Logout

</button>

</div>

</div>

</div>

</div>

</div>

</div>

</template>

<script setup>
import { useRouter } from "vue-router"
import { removeToken } from "@/utils/token"
import { getProfile } from "@/api/profile"
import { onMounted, onUnmounted, ref } from "vue"

const router = useRouter()
const approvalStatus = ref("pending")
const rejectionReason = ref("")
let pollInterval = null

async function checkApprovalStatus() {
  try {
    const profile = (await getProfile()).data.data
    
    approvalStatus.value = profile.approval_status
    
    if (profile.approval_status === "approved") {
      clearInterval(pollInterval)
      router.push("/company/dashboard")
    } else if (profile.approval_status === "rejected") {
      rejectionReason.value = profile.rejection_reason || "No reason provided"
    }
  } catch (error) {
    console.error("Error checking approval status:", error)
  }
}

function logout() {
  removeToken()
  clearInterval(pollInterval)
  router.push("/login")
}

// Start polling for approval status every 5 seconds
onMounted(() => {
  checkApprovalStatus()
  pollInterval = setInterval(checkApprovalStatus, 5000)
})

// Clean up polling when component is unmounted
onUnmounted(() => {
  clearInterval(pollInterval)
})
</script>