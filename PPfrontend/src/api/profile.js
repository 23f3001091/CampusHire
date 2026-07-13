import api from "./axios";

export function getProfile() {
  return api.get("/profile/me");
}

export function createStudentProfile(data) {
  return api.post("/profile/student", data);
}

export function createCompanyProfile(data) {
  return api.post("/profile/company", data);
}