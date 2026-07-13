<template>

<div class="auth-page">

<div class="container">

<div class="row justify-content-center">

<div class="col-lg-5">

<div class="card shadow">

<div class="card-body p-5">

<h2 class="text-center mb-4">

Create Account

</h2>

<RegisterForm
@submit="handleRegister"
/>

<div class="text-center mt-4">

Already have an account?

<RouterLink
to="/login">

Login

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

import RegisterForm from "@/components/auth/RegisterForm.vue";

import { register } from "@/api/auth";

import { useRouter } from "vue-router";

const router = useRouter();

async function handleRegister(form) {

  try {

    await register({

      email: form.email,

      password: form.password,

      role: form.role

    });

    form.done();

    alert("Registration successful! Please login.");

    router.push("/login");

  }

  catch (error) {

    form.setError(

      error.response?.data?.message ||

      "Registration failed."

    );

  }

}

</script>