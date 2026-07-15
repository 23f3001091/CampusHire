import api from "./axios";

export function getCompanyDashboard() {
  return api.get("/company/dashboard");
}

export function getCompanyProfile() {
  return api.get("/company/profile");
}

export function updateCompanyProfile(data) {
  return api.put("/company/profile", data);
}

export function createPlacementDrive(data) {
  return api.post("/company/placement-drive", data);
}

export function getPlacementDrives() {
  return api.get("/company/placement-drives");
}

export function placement_drive_details(driveId) {
  return api.get(`/company/placement-drive/${driveId}`);
}

export function publishDrive(id) {
  return api.put(`/company/placement-drive/${id}/publish`);
}

export function completeDrive(id) {
  return api.put(`/company/placement-drive/${id}/complete`);
}

export function cancelDrive(id) {
  return api.put(`/company/placement-drive/${id}/cancel`);
}

export function getDriveApplications(driveId) {
  return api.get(`/company/placement-drive/${driveId}/applications`);
}

export function updateApplicationStatus(applicationId, status, remarks = "") {
  return api.put(`/company/application/${applicationId}/status`, {
    status,
    remarks,
  });
}

export function getCompanyOffers() {
  return api.get("/company/offers");
}

export function revokeOffer(offerId) {
  return api.put(`/company/offer/${offerId}/revoke`);
}

export function scheduleInterview(applicationId, data) {
  return api.post(`/company/application/${applicationId}/interview`, data);
}

export function getInterviews(applicationId) {
  return api.get(`/company/application/${applicationId}/interviews`);
}

export function updateInterviewResult(interviewId, result) {
  return api.put(`/company/interview/${interviewId}`, { result });
}

export function deleteInterview(interviewId) {
  return api.delete(`/company/interview/${interviewId}`);
}

export function issueOffer(applicationId, data) {
  return api.post(`/company/application/${applicationId}/offer`, data);
}

export function updatePlacementDrive(driveId, data) {
  return api.put(`/company/placement-drive/${driveId}`, data);
}

export function getApplicationDetails(applicationId) {
  return api.get(`/company/application/${applicationId}`);
}

export function triggerPlacementsExport() {
  return api.post("/company/export-placements");
}

export function triggerPlacementReport() {
  return api.post("/company/generate-report");
}


