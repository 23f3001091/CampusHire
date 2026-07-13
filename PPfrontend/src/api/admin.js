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