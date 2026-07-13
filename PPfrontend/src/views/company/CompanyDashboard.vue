<template>

<div class="container py-5">

<div class="d-flex justify-content-between align-items-center mb-5">

<div>

<h2 class="fw-bold">

Company Dashboard

</h2>

<p class="text-muted">

Manage recruitment activities.

</p>

</div>

<button
class="btn btn-outline-danger"
@click="logout">

Logout

</button>

</div>

<div class="row g-4">

<div class="col-md-4">

<div class="dashboard-card text-center">

<i class="bi bi-calendar-event display-4 text-primary"></i>

<h5 class="mt-3">

Placement Drives

</h5>

<p>

Coming Soon

</p>

</div>

</div>

<div class="col-md-4">

<div class="dashboard-card text-center">

<i class="bi bi-people display-4 text-primary"></i>

<h5>

Applicants

</h5>

<p>

Coming Soon

</p>

</div>

</div>

<div class="col-md-4">

<div class="dashboard-card text-center">

<i class="bi bi-bar-chart display-4 text-primary"></i>

<h5>

Analytics

</h5>

<p>

Coming Soon

</p>

</div>

</div>

</div>

</div>

</template>

<script setup>

import {useRouter} from "vue-router"

import {removeToken} from "@/utils/token"

const router=useRouter()

function logout(){

removeToken()

router.replace("/login")

}

</script>