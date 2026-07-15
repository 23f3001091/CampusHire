import api from "./axios";

export function getNotifications() {
  return api.get("/notification/");
}

export function getUnreadCount() {
  return api.get("/notification/count");
}

export function markNotificationRead(id) {
  return api.put(`/notification/${id}/read`);
}

export function markAllNotificationsRead() {
  return api.put("/notification/read-all");
}
