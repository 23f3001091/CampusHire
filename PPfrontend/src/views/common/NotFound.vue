<template>
  <div class="container text-center vh-100 d-flex flex-column justify-content-center align-items-center">
    <div class="row">
      <div class="col-12">
        <h1 class="display-1 fw-bold text-primary">404</h1>
        <h2 class="mb-4">Page Not Found</h2>
        <p class="text-muted mb-4 col-md-8 mx-auto">
          Oops! The page you are looking for doesn't exist, has been removed, 
          or you might not have the correct authorization role to access it.
        </p>
        <button @click="goHome" class="btn btn-primary px-4 py-2">
          Back to Safety
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

function goHome() {
  // Safe redirect fallback
  router.push('/');
}
</script>

<style scoped>
/* Optional custom stylistic styling */
h1 {
  letter-spacing: -2px;
}
</style>