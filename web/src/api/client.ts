import type { AxiosInstance } from 'axios';
import axios from 'axios';

const API_BASE = import.meta.env.VITE_API_BASE || '/api';

type PayProofApi = AxiosInstance & {
  dashboard: any;
  analysisApi: any;
};

export const api = axios.create({
  baseURL: API_BASE,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
}) as PayProofApi;

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired - redirect to login
      window.location.href = '/login';
    }
    return Promise.reject(error);
  },
);

export interface User {
  id: number;
  phone: string;
  display_name: string;
  upi_id: string;
  balance: number;
  sandbox_enabled: boolean;
}

export interface Transaction {
  reference: string;
  amount: number;
  status: string;
  verdict: string;
  created_at: string;
  direction: 'debit' | 'credit';
  sender_upi: string;
  receiver_upi: string;
  note?: string;
}

export interface Event {
  event_id: string;
  event_type: string;
  level: string;
  title: string;
  message: string;
  created_at: string;
  read_at?: string;
}

export interface RiskCheck {
  module: string;
  risk_score: number;
  level: 'GREEN' | 'YELLOW' | 'RED';
  reasons: string[];
  evidence: Record<string, any>;
  recommended_action: string;
  timestamp: string;
}

export interface UnifiedVerdict {
  overall_level: 'GREEN' | 'YELLOW' | 'RED';
  overall_score: number;
  assessments: RiskCheck[];
  campaign_id?: string;
  campaign_timeline: any[];
  recommended_action: string;
  bilingual_reasons: {
    en: string[];
    hi: string[];
  };
}

export interface DashboardSummary {
  total_checks: number;
  green_count: number;
  yellow_count: number;
  red_count: number;
  recent_checks: RiskCheck[];
  balance: number;
  upi_id: string;
}

export interface AnalyticsData {
  module_breakdown: Record<string, number>;
  flagged_over_time: { date: string; count: number }[];
  risk_distribution: { level: string; count: number }[];
}

// Auth
export const authApi = {
  otpRequest: (phone: string) =>
    api.post('/auth/otp/request', { phone }),
  otpVerify: (phone: string, otp: string) =>
    api.post('/auth/otp/verify', { phone, otp }),
  deviceRegister: (phone: string, device_id: string, public_key: string) =>
    api.post('/auth/device/register', { phone, device_id, public_key }),
  pinSet: (phone: string, pin: string) =>
    api.post('/auth/pin/set', { phone, pin }),
  pinVerify: (phone: string, pin: string) =>
    api.post('/auth/pin/verify', { phone, pin }),
  logout: (phone: string) =>
    api.post('/auth/logout', { phone }),
};

// Sandbox
export const sandboxApi = {
  register: (display_name: string, upi_id: string) =>
    api.post('/sandbox/register', { display_name, upi_id }),
  pinSet: (upi_id: string, pin: string) =>
    api.post('/sandbox/pin/set', { upi_id, pin }),
  pay: (data: {
    sender_upi: string;
    receiver_upi: string;
    amount: number;
    note?: string;
    idempotency_key?: string;
    verdict?: string;
    risk_score?: number;
  }) => api.post('/sandbox/pay', data),
  request: (data: {
    merchant_upi: string;
    customer_upi: string;
    amount: number;
    note?: string;
  }) => api.post('/sandbox/request', data),
  balance: (upi_id: string) =>
    api.get('/sandbox/balance', { params: { upi_id } }),
  transactions: (upi_id: string) =>
    api.get('/sandbox/transactions', { params: { upi_id } }),
  messages: (upi_id: string) =>
    api.get('/sandbox/messages', { params: { upi_id } }),
  reset: () => api.post('/sandbox/reset'),
  scenarios: (name: string) =>
    api.get(`/sandbox/scenarios/${name}`),
};

// Events
export const eventsApi = {
  getEvents: (after?: string, limit = 50) =>
    api.get('/events', { params: { after, limit } }),
  markRead: (user_id: number, event_ids: string[]) =>
    api.post('/events/read', { user_id, event_ids }),
  getSettings: (user_id: number) =>
    api.get('/events/notification-settings', { params: { user_id } }),
  updateSettings: (data: any) =>
    api.put('/events/notification-settings', data),
};

// Analysis
export const analysisApi = {
  analyzeLink: (url: string) =>
    api.post('/links/analyze', { url }),
  analyzeMessage: (text: string) =>
    api.post('/messages/analyze', { text }),
  checkDirection: (text: string, is_qr = false, is_uri = false, amount?: number) =>
    api.post('/direction/check', { text, is_qr, is_uri, amount }),
  analyzeQR: (raw: string) =>
    api.post('/qr/analyze', { raw }),
  matchPlaybook: (text: string) =>
    api.post('/playbooks/match', { text }),
  fullRiskAnalysis: (data: {
    sender_upi?: string;
    receiver_upi?: string;
    amount?: number;
    qr_payload?: string;
    message?: string;
    link?: string;
  }) => api.post('/risk/analyze', data),
};

// Dashboard
export const dashboardApi = {
  summary: () => api.get('/dashboard/summary'),
  timeseries: (days = 30) =>
    api.get('/dashboard/timeseries', { params: { days } }),
  checks: (params: {
    page?: number;
    limit?: number;
    level?: string;
    module?: string;
    search?: string;
  }) => api.get('/dashboard/checks', { params }),
  exportCSV: (params: any) =>
    api.get('/dashboard/checks/export.csv', { params, responseType: 'blob' }),
};

// Analytics
export const analyticsApi = {
  moduleBreakdown: () => api.get('/analytics/modules'),
  flaggedOverTime: (days = 30) =>
    api.get('/analytics/flagged-over-time', { params: { days } }),
  riskDistribution: () => api.get('/analytics/risk-distribution'),
};

// Reputation
export const reputationApi = {
  report: (data: {
    target_type: 'vpa' | 'domain' | 'phone';
    target: string;
    category: string;
  }) => api.post('/reputation/report', data),
  check: (target_type: 'vpa' | 'domain' | 'phone', target: string) =>
    api.get('/reputation/check', { params: { target_type, target } }),
  downloadBloom: () => api.get('/reputation/bloom'),
};

// Buddy
export const buddyApi = {
  createPairingCode: (user_id: string) =>
    api.post('/buddy/pairing-code', { user_id }),
  pair: (user_id: string, buddy_user_id: string, pairing_code: string) =>
    api.post('/buddy/pair', { user_id, buddy_user_id, pairing_code }),
  getPairs: (user_id: string) =>
    api.get('/buddy/pairs', { params: { user_id } }),
  unpair: (user_id: string, buddy_user_id: string) =>
    api.post('/buddy/unpair', { user_id, buddy_user_id }),
  getAlerts: (buddy_user_id: string) =>
    api.get('/buddy/alerts', { params: { buddy_user_id } }),
  respond: (alert_id: string, buddy_user_id: string, reply: string) =>
    api.post('/buddy/respond', { alert_id, buddy_user_id, reply }),
};

// Attach API modules to the main API client
Object.assign(api, {
  dashboard: dashboardApi,
  analysisApi: {
    ...analysisApi,
    exportCSV: (params: any) => dashboardApi.exportCSV(params),
  },
});
export default api;