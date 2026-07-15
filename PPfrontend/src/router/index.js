import { createRouter, createWebHistory } from "vue-router";

// View Imports
import LandingView from "@/views/landing/LandingView.vue";
import LoginView from "@/views/auth/LoginView.vue";
import RegisterView from "@/views/auth/RegisterView.vue";
import StudentProfileView from "@/views/profile/StudentProfileView.vue";
import CompanyProfileView from "@/views/profile/CompanyProfileView.vue";
import StudentDashboard from "@/views/student/StudentDashboard.vue";
import StudentDrives from "@/views/student/StudentDrives.vue";
import StudentApplications from "@/views/student/StudentApplications.vue";
import StudentCompanyDetails from "@/views/student/StudentCompanyDetails.vue";
import StudentDriveDetails from "@/views/student/StudentDriveDetails.vue";
import CompanyDashboard from "@/views/company/CompanyDashboard.vue";
import CompanyDrives from "@/views/company/CompanyDrives.vue";
import CompanyDriveDetails from "@/views/company/CompanyDriveDetails.vue";
import AdminDashboard from "@/views/admin/AdminDashboard.vue";
import WaitingApproval from "@/views/common/WaitingApproval.vue";
import NotFound from "@/views/common/NotFound.vue";
import PendingCompanies from "@/views/admin/PendingCompanies.vue";
import AdminCompanies from "@/views/admin/AdminCompanies.vue";
import AdminStudents from "@/views/admin/AdminStudents.vue";
import AdminPlacementDrives from "@/views/admin/AdminPlacementDrives.vue";
import AdminDriveDetails from "@/views/admin/AdminDriveDetails.vue";

// Component & API Imports
import ProtectedLayout from "@/components/common/ProtectedLayout.vue";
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
    path: "/waiting-approval",
    component: WaitingApproval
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
    path: "/",
    component: ProtectedLayout,
    children: [
      {
        path: "student/dashboard",
        component: StudentDashboard
      },
      {
        path: "student/company/:id",
        component: StudentCompanyDetails
      },
      {
        path: "student/drive/:id",
        component: StudentDriveDetails
      },
      {
        path: "student/drives",
        component: StudentDrives
      },
      {
        path: "student/applications",
        component: StudentApplications
      },
      {
        path: "company/dashboard",
        component: CompanyDashboard
      },
      {
        path: "company/drives",
        component: CompanyDrives
      },
      {
        path: "company/drive/:id",
        component: CompanyDriveDetails
      },
      {
        path: "admin/dashboard",
        component: AdminDashboard
      },
      {
        path: "admin/companies",
        component: AdminCompanies
      },
      {
        path: "admin/students",
        component: AdminStudents
      },
      {
        path: "admin/placement-drives",
        component: AdminPlacementDrives
      },
      {
        path: "admin/placement-drive/:id",
        component: AdminDriveDetails
      },
      {
        path: "admin/pending-companies",
        component: PendingCompanies
      }
    ]
  },
  {
    path: "/:pathMatch(.*)*",
    name: "NotFound",
    component: NotFound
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