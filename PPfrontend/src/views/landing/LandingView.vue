<template>

<Navbar/>

<section
class="hero"
id="home">

<div class="container">

<div class="row align-items-center">

<div class="col-lg-6">

<h1 class="display-4 fw-bold">

Campus Recruitment
Made Easy

</h1>

<p class="lead my-4">

CampusHire streamlines campus placements by connecting students,
companies and placement officers.

</p>

<RouterLink
to="/login"
class="btn btn-primary btn-lg me-3">

Login

</RouterLink>

<RouterLink
to="/register"
class="btn btn-outline-primary btn-lg">

Register

</RouterLink>

</div>

<div class="col-lg-6 text-center">

<i
class="bi bi-mortarboard-fill text-primary"
style="font-size:12rem">
</i>

</div>

</div>

</div>

</section>

<section
class="section bg-white"
id="about">

<div class="container">

<h2 class="section-title text-center">

Why CampusHire?

</h2>

<div class="row g-4">

<div class="col-md-4">

<div class="card feature-card p-4 text-center">

<i class="bi bi-person-workspace display-4 text-primary"></i>

<h4 class="mt-3">

Students

</h4>

<p>

Build your profile and apply for drives.

</p>

</div>

</div>

<div class="col-md-4">

<div class="card feature-card p-4 text-center">

<i class="bi bi-building display-4 text-primary"></i>

<h4>

Companies

</h4>

<p>

Create recruitment drives and hire talent.

</p>

</div>

</div>

<div class="col-md-4">

<div class="card feature-card p-4 text-center">

<i class="bi bi-people display-4 text-primary"></i>

<h4>

Placement Cell

</h4>

<p>

Manage campus placements efficiently.

</p>

</div>

</div>

</div>

</div>

</section>

<Footer/>

</template>

<script setup>

import Navbar from "@/components/layout/Navbar.vue"

import Footer from "@/components/layout/Footer.vue"

</script>