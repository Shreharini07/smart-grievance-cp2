import axios from "axios";

const BASE = "http://localhost:5000/api";

export const login = (email, password, role) =>
  axios.post(`${BASE}/login`, { email, password, role });

export const getComplaints = (params) =>
  axios.get(`${BASE}/complaints`, { params });

// Uses FormData to support file uploads
export const submitComplaint = (formData) =>
  axios.post(`${BASE}/complaints`, formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });

export const updateStatus = (id, status) =>
  axios.patch(`${BASE}/complaints/${id}`, { status });

export const flagComplaint = (id) =>
  axios.patch(`${BASE}/complaints/${id}/flag`);

export const getStats = () =>
  axios.get(`${BASE}/stats`);

export const classifyPreview = (text) =>
  axios.post(`${BASE}/classify`, { text });

export const triggerEscalation = () =>
  axios.post(`${BASE}/escalate`);