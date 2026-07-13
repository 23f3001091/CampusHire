<template>
  <div class="container py-5">

    <div class="d-flex justify-content-between align-items-center mb-5">

      <div>

        <h2 class="fw-bold">
          Student Dashboard
        </h2>

        <p class="text-muted">
          Welcome to CampusHire
        </p>

      </div>

      <button
        class="btn btn-outline-danger"
        @click="logout"
      >

        <i class="bi bi-box-arrow-right"></i>

        Logout

      </button>

    </div>

    <div class="row g-4">

      <div class="col-md-4">

        <div class="dashboard-card text-center">

          <i class="bi bi-file-earmark-person display-4 text-primary"></i>

          <h5 class="mt-3">
            My Profile
          </h5>

          <p class="text-muted">
            Profile completed successfully.
          </p>

        </div>

      </div>

      <div class="col-md-4">

        <div class="dashboard-card text-center">

          <i class="bi bi-building display-4 text-primary"></i>

          <h5 class="mt-3">

            Placement Drives

          </h5>

          <p class="text-muted">

            Coming Soon

          </p>

        </div>

      </div>

      <div class="col-md-4">

        <div class="dashboard-card text-center">

          <i class="bi bi-file-earmark-text display-4 text-primary"></i>

          <h5 class="mt-3">

            Applications

          </h5>

          <p class="text-muted">

            Coming Soon

          </p>

        </div>

      </div>

    </div>

  </div>
</template>

<script setup>

import { useRouter } from "vue-router"

import { removeToken } from "@/utils/token"

const router = useRouter()

function logout(){

    removeToken()

    router.replace("/login")

}

</script>