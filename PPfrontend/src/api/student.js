import api from "./axios";

export function getStudentDashboard() {
  return api.get("/student/dashboard");
}

export function getAvailableDrives() {
  return api.get("/student/placement-drives");
}

export function applyDrive(driveId) {
  return api.post(`/student/placement-drive/${driveId}/apply`);
}

export function getApplications() {
  return api.get("/student/applications");
}

export function withdrawApplication(applicationId) {
  return api.delete(`/student/application/${applicationId}/withdraw`);
}

export function getPlacementHistory() {
  return api.get("/student/placement-history");
}

export function respondToOffer(offerId, status) {
  return api.put(`/student/offer/${offerId}/status`, { status });
}

export function getApplicationDetails(applicationId) {
  return api.get(`/student/application/${applicationId}`);
}

export function getStudentProfile() {
  return api.get("/student/profile");
}

export function updateStudentProfile(data) {
  return api.put("/student/profile", data);
}

export function getCompanies() {
  return api.get("/student/companies");
}

export function getStudentCompanyDetails(companyId) {
  return api.get(`/student/company/${companyId}`);
}

export function triggerCSVExport() {
  return api.post("/student/export-applications");
}





