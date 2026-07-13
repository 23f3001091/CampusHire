<template>

<div class="container py-5">

<div class="d-flex justify-content-between align-items-center mb-5">

<div>

<h2>

Admin Dashboard

</h2>

<p class="text-muted">

Manage CampusHire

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

<i class="bi bi-building display-4 text-primary"></i>

<h5 class="mt-3">

Pending Companies

</h5>

<RouterLink
class="btn btn-primary mt-2"
to="/admin/pending-companies">

View

</RouterLink>

</div>

</div>

<div class="col-md-4">

<div class="dashboard-card text-center">

<i class="bi bi-person display-4 text-primary"></i>

<h5>

Students

</h5>

<p>

Coming Soon

</p>

</div>

</div>

<div class="col-md-4">

<div class="dashboard-card text-center">

<i class="bi bi-graph-up display-4 text-primary"></i>

<h5>

Reports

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