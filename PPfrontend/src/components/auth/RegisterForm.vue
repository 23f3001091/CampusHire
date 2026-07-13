<template>
  <form @submit.prevent="submit">

    <!-- Role -->

    <div class="mb-3">

      <label class="form-label">Register As</label>

      <select
        v-model="role"
        class="form-select"
      >
        <option value="student">Student</option>
        <option value="company">Company</option>
      </select>

    </div>

    <!-- Email -->

    <div class="mb-3">

      <label class="form-label">Email</label>

      <input
        v-model.trim="email"
        type="email"
        class="form-control"
        placeholder="Enter your email"
        required
      >

    </div>

    <!-- Password -->

    <div class="mb-3">

      <label class="form-label">Password</label>

      <input
        v-model="password"
        type="password"
        class="form-control"
        placeholder="Minimum 8 characters"
        required
      >

    </div>

    <!-- Confirm Password -->

    <div class="mb-4">

      <label class="form-label">Confirm Password</label>

      <input
        v-model="confirmPassword"
        type="password"
        class="form-control"
        required
      >

    </div>

    <div
      v-if="error"
      class="alert alert-danger"
    >
      {{ error }}
    </div>

    <button
      class="btn btn-primary w-100"
      :disabled="loading"
    >

      {{ loading ? "Creating Account..." : "Register" }}

    </button>

  </form>
</template>

<script setup>

import { ref } from "vue";

const emit = defineEmits(["submit"]);

const role = ref("student");

const email = ref("");

const password = ref("");

const confirmPassword = ref("");

const error = ref("");

const loading = ref(false);

function submit() {

  error.value = "";

  if (!email.value || !password.value) {

    error.value = "All fields are required.";

    return;

  }

  if (password.value.length < 8) {

    error.value = "Password must be at least 8 characters.";

    return;

  }

  if (password.value !== confirmPassword.value) {

    error.value = "Passwords do not match.";

    return;

  }

  loading.value = true;

  emit("submit", {

    role: role.value,

    email: email.value,

    password: password.value,

    done() {

      loading.value = false;

    },

    setError(message) {

      loading.value = false;

      error.value = message;

    }

  });

}

</script>