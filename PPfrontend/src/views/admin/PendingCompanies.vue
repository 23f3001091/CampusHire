<template>
  <div class="container py-5">

    <div class="d-flex justify-content-between align-items-center mb-4">

      <div>

        <h2>Pending Companies</h2>

        <p class="text-muted">
          Review company registrations
        </p>

      </div>

      <RouterLink
        class="btn btn-outline-secondary"
        to="/admin/dashboard"
      >
        Back
      </RouterLink>

    </div>

    <div
      v-if="error"
      class="alert alert-danger"
    >
      {{ error }}
    </div>

    <div
      v-if="loading"
      class="text-center py-5"
    >

      <div class="spinner-border text-primary"></div>

    </div>

    <div
      v-else
      class="card"
    >

      <div class="table-responsive">

        <table class="table table-hover mb-0">

          <thead class="table-light">

            <tr>

              <th>Company</th>

              <th>Industry</th>

              <th>HR Name</th>

              <th>Email</th>

              <th class="text-center">
                Actions
              </th>

            </tr>

          </thead>

          <tbody>

            <tr
              v-for="company in companies"
              :key="company.id"
            >

              <td>{{ company.company_name }}</td>

              <td>{{ company.industry }}</td>

              <td>{{ company.hr_name }}</td>

              <td>{{ company.hr_email }}</td>

              <td class="text-center">

                <button
                  class="btn btn-success btn-sm me-2"
                  @click="approve(company.id)"
                >

                  Approve

                </button>

                <button
                  class="btn btn-danger btn-sm"
                  @click="reject(company.id)"
                >

                  Reject

                </button>

              </td>

            </tr>

            <tr v-if="companies.length===0">

              <td
                colspan="5"
                class="text-center py-4"
              >

                No pending companies.

              </td>

            </tr>

          </tbody>

        </table>

      </div>

    </div>

  </div>
</template>

<script setup>

import {ref,onMounted} from "vue"

import {

getPendingCompanies,

approveCompany,

rejectCompany

} from "@/api/admin"

const companies=ref([])

const loading=ref(true)

const error=ref("")

async function loadCompanies(){

loading.value=true

try{

companies.value=

(await getPendingCompanies())

.data.data

}

catch(err){

error.value=

err.response?.data?.message||

"Unable to load companies."

}

finally{

loading.value=false

}

}

async function approve(id){

try{

await approveCompany(id)

loadCompanies()

}

catch{

alert("Approval failed.")

}

}

async function reject(id){

const reason=

prompt("Enter rejection reason:")

if(reason===null)return

try{

await rejectCompany(id,reason)

loadCompanies()

}

catch{

alert("Rejection failed.")

}

}

onMounted(loadCompanies)

</script>