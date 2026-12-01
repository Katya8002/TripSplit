import api from "../../api/client";

export function fetchExpenses(tripId) {
  return api
    .get(`/trips/${tripId}/expenses/`)
    .then(({ data }) => data);
}

export function createExpense(tripId, payload) {
  return api
    .post(`/trips/${tripId}/expenses/`, payload)
    .then(({ data }) => data);
}

export function fetchMembers(tripId) {
  return api
    .get(`/trips/${tripId}/members/`)
    .then(({ data }) => data);
}
export function fetchBalances(tripId) {
  return api
    .get(`/trips/${tripId}/balances/`)
    .then(({ data }) => data);
}
export function createSettlement(tripId, payload) {
  return api
    .post(`/trips/${tripId}/settlements/`, payload)
    .then(({ data }) => data);
}
export function fetchCurrentUser() {
  return api
    .get("/auth/me/")
    .then(({ data }) => data);
}