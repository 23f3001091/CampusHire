import { createRouter, createWebHistory } from "vue-router";

// View Imports
import LandingView from "@/views/landing/LandingView.vue";
import LoginView from "@/views/auth/LoginView.vue";
import RegisterView from "@/views/auth/RegisterView.vue";
import StudentProfileView from "@/views/profile/StudentProfileView.vue";
import CompanyProfileView from "@/views/profile/CompanyProfileView.vue";
import StudentDashboard from "@/views/student/StudentDashboard.vue";
import CompanyDashboard from "@/views/company/CompanyDashboard.vue";
import AdminDashboard from "@/views/admin/AdminDashboard.vue";
import WaitingApproval from "@/views/common/WaitingApproval.vue";
import NotFound from "@/views/common/NotFound.vue";
import PendingCompanies from "@/views/admin/PendingCompanies.vue";

// Utility & API Imports
import { getToken } from "@/utils/token";
import { getProfile } from "@/api/profile";

const routes = [
  {
    path: "/",
    name: "Landing",
    component: LandingView,
    meta: { public: true }
  },
  {
    path: "/login",
    name: "Login",
    component: LoginView,
    meta: { public: true }
  },
  {
    path: "/register",
    name: "Register",
    component: RegisterView,
    meta: { public: true }
  },
  {
    path: "/student/profile",
    component: StudentProfileView
  },
  {
    path: "/company/profile",
    component: CompanyProfileView
  },
  {
    path: "/student/dashboard",
    component: StudentDashboard
  },
  {
    path: "/company/dashboard",
    component: CompanyDashboard
  },
  {
    path: "/admin/dashboard",
    component: AdminDashboard
  },
  {
    path: "/waiting-approval",
    component: WaitingApproval
  },
  {
    path: "/admin/pending-companies",
    component: PendingCompanies
  }, // <-- Fixed: Added the missing comma here
  {
    path: "/:pathMatch(.*)*",
    name: "NotFound",
    component: NotFound // <-- Fixed: Cleaned up duplicate component property/import
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

// Navigation guard to check authentication and role-based access
router.beforeEach(async (to) => {
  // 1. Allow public routes instantly
  if (to.meta.public) {
    return true;
  }

  // 2. Enforce authentication token presence
  const token = getToken();
  if (!token) {
    return "/login";
  }

  try {
    const profile = (await getProfile()).data.data;

    // 3. Role-Based Route Protection Gates
    switch (profile.role) {
      case "student":
        if (!to.path.startsWith("/student")) {
          return "/student/dashboard";
        }
        break;

      case "company":
        // Optimized to prevent un-onboarded/un-approved companies from forcing direct URL access
        if (profile.profile_completed) {
          if (profile.approval_status === "approved") {
            if (!to.path.startsWith("/company")) {
              return "/company/dashboard";
            }
            return true;
          } else {
            // Pending approval state constraint
            if (to.path !== "/waiting-approval") {
              return "/waiting-approval";
            }
            return true;
          }
        } else {
          // Mandatory Profile Creation Wall
          if (to.path !== "/company/profile") {
            return "/company/profile";
          }
          return true;
        }

      case "admin":
        if (!to.path.startsWith("/admin")) {
          return "/admin/dashboard";
        }
        break;
    }
    
    return true; // Proceed if path parameters match role alignments perfectly
  } catch {
    // Catch token expirations or missing data mappings safely
    return "/login";
  }
});

export default router;