<template>

<div class="auth-page">

<div class="container">

<div class="row justify-content-center">

<div class="col-lg-5">

<div class="card">

<div class="card-body p-5">

<h2 class="text-center mb-4">

Welcome Back

</h2>

<LoginForm
@submit="handleLogin"
/>

            <div class="text-center mt-4">
              Don't have an account?
              <RouterLink to="/register">Register</RouterLink>
            </div>

            <div class="text-center mt-3 border-top pt-3">
              <RouterLink to="/" class="text-decoration-none text-secondary small">
                <i class="bi bi-arrow-left me-1"></i> Back to Landing Page
              </RouterLink>
            </div>

</div>

</div>

</div>

</div>

</div>

</div>

</template>

<script setup>
import LoginForm from "@/components/auth/LoginForm.vue"
import { login } from "@/api/auth"
import { getProfile } from "@/api/profile"
import { saveToken, removeToken } from "@/utils/token" // Import removeToken here
import { useRouter } from "vue-router"

const router = useRouter()

async function handleLogin(form) {
  try {
    const response = await login({
      email: form.email,
      password: form.password
    })

    // 1. Save token tentatively
    saveToken(response.data.data.access_token)

    // 2. Fetch the profile data
    const profile = (await getProfile()).data.data

    // 3. Navigate based on role and profile completion
    switch(profile.role) {
      case "student":
        router.push(profile.profile_completed ? "/student/dashboard" : "/student/profile")
        break
      case "company":
        if (!profile.profile_completed) {
          router.push("/company/profile")
        } else if (profile.approval_status === "approved") {
          router.push("/company/dashboard")
        } else {
          router.push("/waiting-approval")
        }
        break
      case "admin":
        router.push("/admin/dashboard")
        break
    }
  } catch(error) {
    removeToken() 

    form.setError(
      error.response?.data?.message || "Login failed. Please try again."
    )
  }
}
</script>