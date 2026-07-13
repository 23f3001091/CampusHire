<template>

<div class="auth-page">

<div class="container">

<div class="row justify-content-center">

<div class="col-lg-8">

<div class="card shadow">

<div class="card-body p-5">

<h2 class="text-center mb-4">

Complete Company Profile

</h2>

<form @submit.prevent="submitForm">

<div class="row">

<div class="col-md-6 mb-3">

<label class="form-label">

Company Name

</label>

<input
v-model.trim="form.company_name"
class="form-control"
required>

</div>

<div class="col-md-6 mb-3">

<label class="form-label">

Industry

</label>

<input
v-model.trim="form.industry"
class="form-control"
required>

</div>

<div class="col-md-6 mb-3">

<label class="form-label">

Website

</label>

<input
v-model.trim="form.website"
class="form-control">

</div>

<div class="col-md-6 mb-3">

<label class="form-label">

HR Name

</label>

<input
v-model.trim="form.hr_name"
class="form-control"
required>

</div>

<div class="col-md-6 mb-3">

<label class="form-label">

HR Email

</label>

<input
v-model.trim="form.hr_email"
type="email"
class="form-control"
required>

</div>

<div class="col-md-6 mb-3">

<label class="form-label">

HR Phone

</label>

<input
v-model.trim="form.hr_phone"
class="form-control"
required>

</div>

<div class="col-12 mb-4">

<label class="form-label">

Description

</label>

<textarea
rows="4"
v-model.trim="form.description"
class="form-control">

</textarea>

</div>

</div>

<div
v-if="error"
class="alert alert-danger">

{{error}}

</div>

<button
class="btn btn-primary w-100"
:disabled="loading">

{{loading?"Saving...":"Complete Profile"}}

</button>

</form>

</div>

</div>

</div>

</div>

</div>

</div>

</template>

<script setup>

import {reactive,ref} from "vue"

import {useRouter} from "vue-router"

import {createCompanyProfile} from "@/api/profile"

const router=useRouter()

const loading=ref(false)

const error=ref("")

const form=reactive({

company_name:"",

industry:"",

website:"",

hr_name:"",

hr_email:"",

hr_phone:"",

description:""

})

async function submitForm(){

loading.value=true

error.value=""

try{

await createCompanyProfile(form)

router.push("/waiting-approval")

}

catch(err){

error.value=

err.response?.data?.message||

"Unable to create profile."

}

finally{

loading.value=false

}

}

</script>