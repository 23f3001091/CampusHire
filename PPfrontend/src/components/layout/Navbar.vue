<template>
  <nav class="navbar navbar-expand-lg navbar-light bg-white shadow-sm sticky-top">
    <div class="container">

      <RouterLink class="navbar-brand fw-bold text-primary fs-3" to="/">
        🎓 CampusHire
      </RouterLink>

      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#navbarNav"
      >
        <span class="navbar-toggler-icon"></span>
      </button>

      <div
        class="collapse navbar-collapse"
        id="navbarNav"
      >

        <ul class="navbar-nav ms-auto">

          <li class="nav-item">
            <a class="nav-link" href="#home">Home</a>
          </li>

          <li class="nav-item">
            <a class="nav-link" href="#about">About</a>
          </li>

          <li class="nav-item">
            <a class="nav-link" href="#features">Features</a>
          </li>

          <li class="nav-item ms-lg-3">

            <RouterLink
              to="/login"
              class="btn btn-outline-primary me-2"
            >
              Login
            </RouterLink>

            <RouterLink
              to="/register"
              class="btn btn-primary"
            >
              Register
            </RouterLink>

          </li>

        </ul>

      </div>

    </div>
  </nav>
</template>