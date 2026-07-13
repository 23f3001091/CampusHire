<template>
  <div class="auth-page">
    <div class="container">
      <div class="row justify-content-center">

        <div class="col-lg-8">

          <div class="card shadow">

            <div class="card-body p-5">

              <h2 class="mb-4 text-center">
                Complete Student Profile
              </h2>

              <form @submit.prevent="submitForm">

                <div class="row">

                  <div class="col-md-6 mb-3">

                    <label class="form-label">Full Name</label>

                    <input
                      v-model.trim="form.full_name"
                      class="form-control"
                      required
                    >

                  </div>

                  <div class="col-md-6 mb-3">

                    <label class="form-label">
                      Roll Number
                    </label>

                    <input
                      v-model.trim="form.roll_number"
                      class="form-control"
                      required
                    >

                  </div>

                  <div class="col-md-6 mb-3">

                    <label class="form-label">
                      Branch
                    </label>

                    <input
                      v-model.trim="form.branch"
                      class="form-control"
                      required
                    >

                  </div>

                  <div class="col-md-6 mb-3">

                    <label class="form-label">
                      Department
                    </label>

                    <input
                      v-model.trim="form.department"
                      class="form-control"
                      required
                    >

                  </div>

                  <div class="col-md-6 mb-3">

                    <label class="form-label">
                      Current Year
                    </label>

                    <select
                      class="form-select"
                      v-model="form.current_year"
                    >

                      <option value="">Select</option>

                      <option
                        v-for="year in 6"
                        :key="year"
                        :value="year"
                      >

                        {{ year }}

                      </option>

                    </select>

                  </div>

                  <div class="col-md-6 mb-4">

                    <label class="form-label">
                      CGPA
                    </label>

                    <input
                      v-model="form.cgpa"
                      type="number"
                      step="0.01"
                      min="0"
                      max="10"
                      class="form-control"
                    >

                  </div>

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

                  {{ loading ? "Saving..." : "Complete Profile" }}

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

import { reactive, ref } from "vue"

import { useRouter } from "vue-router"

import { createStudentProfile } from "@/api/profile"

const router = useRouter()

const loading = ref(false)

const error = ref("")

const form = reactive({

    full_name:"",

    roll_number:"",

    branch:"",

    department:"",

    current_year:"",

    cgpa:""

})

async function submitForm(){

    error.value=""

    loading.value=true

    try{

        await createStudentProfile(form)

        router.push("/student/dashboard")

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