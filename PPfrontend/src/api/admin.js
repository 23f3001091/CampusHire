import api from "./axios";

export function getPendingCompanies() {
  return api.get("/admin/companies/pending");
}

export function approveCompany(id) {
  return api.put(`/admin/company/${id}/approve`);
}

export function rejectCompany(id, reason) {
  return api.put(`/admin/company/${id}/reject`, {
    reason,
  });
}

export function getAllCompanies() {
  return api.get("/admin/companies");
}

export function searchCompanies(query) {
  return api.get("/admin/companies/search", {
    params: { q: query },
  });
}

export function activateCompany(id) {
  return api.put(`/admin/company/${id}/activate`);
}

export function deactivateCompany(id) {
  return api.put(`/admin/company/${id}/deactivate`);
}

export function blacklistCompany(id, reason) {
  return api.put(`/admin/company/${id}/blacklist`, { reason });
}

export function getAllStudents() {
  return api.get("/admin/students");
}

export function searchStudents(query) {
  return api.get("/admin/students/search", {
    params: { q: query },
  });
}

export function activateStudent(id) {
  return api.put(`/admin/student/${id}/activate`);
}

export function deactivateStudent(id) {
  return api.put(`/admin/student/${id}/deactivate`);
}

export function blacklistStudent(id, reason) {
  return api.put(`/admin/student/${id}/blacklist`, { reason });
}

export function getPendingPlacementDrives() {
  return api.get("/admin/placement-drives/pending");
}

export function getAllPlacementDrives() {
  return api.get("/admin/placement-drives");
}

export function approvePlacementDrive(id) {
  return api.put(`/admin/placement-drive/${id}/approve`);
}

export function rejectPlacementDrive(id, reason) {
  return api.put(`/admin/placement-drive/${id}/reject`, { reason });
}

export function searchPlacementDrives(query) {
  return api.get("/admin/placement-drives/search", {
    params: { q: query },
  });
}

export function getAdminDashboard() {
  return api.get("/admin/dashboard");
}

export function getPlacementDriveDetails(id) {
  return api.get(`/admin/placement-drive/${id}`);
}

export function getStudentDetails(id) {
  return api.get(`/admin/student/${id}`);
}

export function getCompanyDetails(id) {
  return api.get(`/admin/company/${id}`);
}

export function getAllApplications() {
  return api.get("/admin/applications");
}

export function getApplicationDetails(id) {
  return api.get(`/admin/application/${id}`);
}


