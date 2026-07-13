<template>

<section
class="section"
id="features">

<div class="container">

<h2
class="section-title text-center">

Platform Features

</h2>

<div class="row g-4">

<div
class="col-md-6 col-lg-3"
v-for="feature in features"
:key="feature.title">

<div class="card feature-card h-100 p-4 text-center">

<i
:class="feature.icon"
class="display-5 text-primary">

</i>

<h5 class="mt-3">

{{feature.title}}

</h5>

<p>

{{feature.description}}

</p>

</div>

</div>

</div>

</div>

</section>

</template>

<script setup>

const features=[

{
title:"Placement Drives",
description:"Create and manage placement drives efficiently.",
icon:"bi bi-calendar-event"
},

{
title:"Applications",
description:"Students can apply and track application status.",
icon:"bi bi-file-earmark-text"
},

{
title:"Notifications",
description:"Receive instant updates for every placement activity.",
icon:"bi bi-bell"
},

{
title:"Resume Management",
description:"Upload and maintain professional resumes.",
icon:"bi bi-file-earmark-person"
}

]

</script>