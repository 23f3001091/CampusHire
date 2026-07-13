import api from "./axios";

export function register(data) {
  return api.post("/auth/register", data);
}

export function login(data) {
  return api.post("/auth/login", data);
}