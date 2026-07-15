<template>
  <div class="layout-wrapper" :class="{ 'sidebar-collapsed': !isSidebarOpen }">
    <!-- Sidebar -->
    <aside class="sidebar bg-dark text-white border-end">
      <div class="sidebar-header p-3 d-flex justify-content-between align-items-center">
        <span class="fs-4 fw-bold text-white">🎓 CampusHire</span>
        <button class="btn btn-sm btn-dark d-md-none" @click="toggleSidebar">
          <i class="bi bi-x-lg"></i>
        </button>
      </div>
      
      <div class="user-info p-3 border-bottom border-secondary text-center">
        <div class="avatar-placeholder mb-2 mx-auto bg-primary rounded-circle d-flex align-items-center justify-content-center text-white fw-bold">
          {{ userInitials }}
        </div>
        <div class="fw-semibold text-truncate px-1">{{ userEmail }}</div>
        <span class="badge bg-primary text-capitalize mt-1">{{ userRole }}</span>
      </div>

      <nav class="nav flex-column p-2">
        <template v-if="userRole === 'admin'">
          <router-link to="/admin/dashboard" class="nav-link py-2" active-class="active">
            <i class="bi bi-speedometer2 me-2"></i> Dashboard
          </router-link>
          <router-link to="/admin/pending-companies" class="nav-link py-2" active-class="active">
            <i class="bi bi-hourglass-split me-2"></i> Pending Companies
          </router-link>
          <router-link to="/admin/companies" class="nav-link py-2" active-class="active">
            <i class="bi bi-building me-2"></i> Manage Companies
          </router-link>
          <router-link to="/admin/students" class="nav-link py-2" active-class="active">
            <i class="bi bi-people me-2"></i> Manage Students
          </router-link>
          <router-link to="/admin/placement-drives" class="nav-link py-2" active-class="active">
            <i class="bi bi-briefcase me-2"></i> Placement Drives
          </router-link>
        </template>

        <template v-else-if="userRole === 'company'">
          <router-link to="/company/dashboard" class="nav-link py-2" active-class="active">
            <i class="bi bi-speedometer2 me-2"></i> Dashboard
          </router-link>
          <router-link to="/company/drives" class="nav-link py-2" active-class="active">
            <i class="bi bi-briefcase me-2"></i> Manage Drives
          </router-link>
          <router-link to="/company/profile" class="nav-link py-2" active-class="active">
            <i class="bi bi-person-lines-fill me-2"></i> Profile
          </router-link>
        </template>

        <template v-else-if="userRole === 'student'">
          <router-link to="/student/dashboard" class="nav-link py-2" active-class="active">
            <i class="bi bi-speedometer2 me-2"></i> Dashboard
          </router-link>
          <router-link to="/student/drives" class="nav-link py-2" active-class="active">
            <i class="bi bi-search me-2"></i> Browse Drives
          </router-link>
          <router-link to="/student/applications" class="nav-link py-2" active-class="active">
            <i class="bi bi-file-earmark-text me-2"></i> Applications & Offers
          </router-link>
          <router-link to="/student/profile" class="nav-link py-2" active-class="active">
            <i class="bi bi-person-lines-fill me-2"></i> Profile
          </router-link>
        </template>
      </nav>
    </aside>

    <!-- Main Content Panel -->
    <div class="content-panel">
      <!-- Navbar -->
      <nav class="navbar navbar-expand navbar-light bg-white border-bottom px-4 py-2">
        <button class="btn btn-outline-secondary me-3" @click="toggleSidebar">
          <i class="bi bi-list"></i>
        </button>

        <div class="ms-auto d-flex align-items-center gap-3">
          <!-- Notification Dropdown -->
          <div class="dropdown">
            <button class="btn btn-light position-relative p-2 rounded-circle" type="button" @click="toggleDropdown">
              <i class="bi bi-bell-fill fs-5 text-secondary"></i>
              <span v-if="unreadCount > 0" class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger">
                {{ unreadCount }}
              </span>
            </button>
            <ul class="dropdown-menu dropdown-menu-end shadow border-0 p-0 notification-menu" :class="{ 'show': isDropdownOpen }" style="min-width: 320px; max-height: 400px; overflow-y: auto; position: absolute; right: 0;">
              <li class="p-3 border-bottom bg-light d-flex justify-content-between align-items-center">
                <span class="fw-bold">Notifications</span>
                <button v-if="unreadCount > 0" class="btn btn-link btn-sm text-decoration-none p-0 text-primary fw-bold" @click.stop="markAllRead">Mark all read</button>
              </li>
              <li v-for="notif in notifications" :key="notif.id" class="dropdown-item p-3 border-bottom" :class="{ 'bg-unread': !notif.is_read }" @click="markAsRead(notif)">
                <div class="d-flex justify-content-between fw-bold mb-1 fs-7">
                  <span class="text-primary">{{ notif.title }}</span>
                  <span class="text-muted fw-normal fs-8">{{ formatDate(notif.created_at) }}</span>
                </div>
                <div class="text-wrap fs-8 text-secondary" v-html="notif.message"></div>
              </li>

              <li v-if="notifications.length === 0" class="p-4 text-center text-muted">
                No notifications yet
              </li>
            </ul>
          </div>

          <button class="btn btn-outline-danger btn-sm" @click="handleLogout">
            <i class="bi bi-box-arrow-right me-1"></i> Logout
          </button>
        </div>
      </nav>

      <!-- Page Content -->
      <main class="page-content p-4">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, onUnmounted } from "vue";
import { useRouter } from "vue-router";
import { getProfile } from "@/api/profile";
import { getUnreadCount, getNotifications, markNotificationRead, markAllNotificationsRead } from "@/api/notification";
import { removeToken } from "@/utils/token";


const router = useRouter();
const isSidebarOpen = ref(true);
const userEmail = ref("");
const userRole = ref("");
const userInitials = computed(() => {
  return userEmail.value ? userEmail.value.slice(0, 2).toUpperCase() : "U";
});

const notifications = ref([]);
const unreadCount = ref(0);
let pollInterval = null;
const isDropdownOpen = ref(false);

function toggleDropdown(event) {
  event.stopPropagation();
  isDropdownOpen.value = !isDropdownOpen.value;
  if (isDropdownOpen.value) {
    loadNotifications();
  }
}

function closeDropdown() {
  isDropdownOpen.value = false;
}

function toggleSidebar() {
  isSidebarOpen.value = !isSidebarOpen.value;
}

async function loadUserProfile() {
  try {
    const res = await getProfile();
    userEmail.value = res.data.data.email;
    userRole.value = res.data.data.role;
  } catch (err) {
    handleLogout();
  }
}

async function loadNotificationsCount() {
  try {
    const res = await getUnreadCount();
    unreadCount.value = res.data.count;
  } catch {}
}

async function loadNotifications() {
  try {
    const res = await getNotifications();
    notifications.value = res.data.data;
  } catch {}
}

async function markAsRead(notif) {
  if (notif.is_read) return;
  try {
    await markNotificationRead(notif.id);
    notif.is_read = true;
    loadNotificationsCount();
  } catch {}
}

async function markAllRead() {
  try {
    await markAllNotificationsRead();
    notifications.value.forEach(n => n.is_read = true);
    unreadCount.value = 0;
  } catch {}
}

function formatDate(val) {
  if (!val) return "";
  const d = new Date(val);
  return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function handleLogout() {
  removeToken();
  clearInterval(pollInterval);
  router.replace("/");
}

onMounted(() => {
  loadUserProfile();
  loadNotificationsCount();
  pollInterval = setInterval(loadNotificationsCount, 15000);
  window.addEventListener("click", closeDropdown);
});

onUnmounted(() => {
  clearInterval(pollInterval);
  window.removeEventListener("click", closeDropdown);
});
</script>

<style scoped>
.layout-wrapper {
  display: flex;
  min-height: 100vh;
}
.sidebar {
  width: 260px;
  flex-shrink: 0;
  transition: margin-left 0.3s;
  background-color: #1e293b !important;
}
.sidebar-header {
  border-bottom: 1px solid #334155;
}
.avatar-placeholder {
  width: 48px;
  height: 48px;
}
.nav-link {
  color: #94a3b8;
  border-radius: 8px;
  margin: 4px 12px;
  display: flex;
  align-items: center;
  font-weight: 500;
  text-decoration: none;
}
.nav-link:hover {
  background-color: #334155;
  color: #fff;
}
.nav-link.active {
  background-color: #4f46e5;
  color: #fff;
}
.content-panel {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.page-content {
  background-color: #f8fafc;
  flex-grow: 1;
}
.bg-unread {
  background-color: #f0fdf4;
}
.bg-unread:hover {
  background-color: #dcfce7;
}
.fs-7 {
  font-size: 0.85rem;
}
.fs-8 {
  font-size: 0.75rem;
}
.avatar-placeholder {
  box-shadow: 0 4px 10px rgba(79, 70, 229, 0.2);
}

@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    z-index: 1050;
    height: 100vh;
    margin-left: -260px;
  }
  .layout-wrapper:not(.sidebar-collapsed) .sidebar {
    margin-left: 0;
  }
}
</style>
