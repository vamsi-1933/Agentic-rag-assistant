import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE || "http://localhost:8000",
});

export const askQuestion = (question) =>
  api.post("/v1/ask", { question }).then((r) => r.data);

export const getTraces = (limit = 50) =>
  api.get(`/v1/traces?limit=${limit}`).then((r) => r.data);

export const getTrace = (id) =>
  api.get(`/v1/traces/${id}`).then((r) => r.data);

export const getEvalReport = () =>
  api.get("/v1/eval/report").then((r) => r.data);