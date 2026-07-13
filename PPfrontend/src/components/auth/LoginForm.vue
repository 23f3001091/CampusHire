<template>

<form @submit.prevent="submit">

<div class="mb-3">

<label>Email</label>

<input
v-model="email"
type="email"
class="form-control"
required>

</div>

<div class="mb-3">

<label>Password</label>

<input
v-model="password"
type="password"
class="form-control"
required>

</div>

<div
v-if="error"
class="alert alert-danger">

{{error}}

</div>

<button
class="btn btn-primary w-100">

Login

</button>

</form>

</template>

<script setup>

import {ref} from "vue"

const emit=defineEmits(["submit"])

const email=ref("")

const password=ref("")

const error=ref("")

function submit(){

error.value=""

emit("submit",{

email:email.value,

password:password.value,

setError(message){

error.value=message

}

})

}

</script>