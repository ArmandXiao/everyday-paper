import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
  timeout: 30000
})

// Request interceptor for auth
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('token')
      window.location.href = '/auth'
    }
    return Promise.reject(error)
  }
)

// Types
export interface Paper {
  id: number
  arxiv_id: string
  title: string
  abstract: string
  authors: string[]
  categories: string[]
  published_date?: string
  summary?: string
  key_points?: string[]
  methodology?: string
  significance?: string
  relevance_score?: number
  is_collected?: boolean
}

export interface PaperSummary {
  id: number
  arxiv_id: string
  title: string
  authors: string[]
  published_date?: string
  relevance_score?: number
  is_collected: boolean
}

export interface Topic {
  id: number
  name: string
  description?: string
  keywords?: string[]
  is_active: boolean
  owner_id: number
  created_at: string
  updated_at?: string
}

export interface Collection {
  id: number
  user_id: number
  paper_id: number
  tags?: string[]
  notes?: string
  rating?: number
  is_favorite: boolean
  paper: PaperSummary
  created_at: string
  updated_at?: string
}

export interface WeeklyReport {
  id: number
  user_id: number
  title: string
  week_start_date: string
  week_end_date: string
  summary?: string
  trending_topics?: string[]
  notable_papers?: any[]
  insights?: string
  recommendations?: string
  total_papers: number
  papers_by_category?: Record<string, number>
  created_at: string
  updated_at?: string
}

// API functions
export const authApi = {
  login: (username: string, password: string) => {
    const formData = new FormData()
    formData.append('username', username)
    formData.append('password', password)
    return api.post('/auth/login', formData)
  },
  register: (data: any) => api.post('/auth/register', data),
  getCurrentUser: () => api.get('/auth/me')
}

export const papersApi = {
  search: (params: any) => api.get('/papers/search', { params }),
  getById: (id: number) => api.get(`/papers/${id}`),
  getByTopic: (topicId: number, limit = 50) => api.get(`/papers/topic/${topicId}`, { params: { limit } }),
  getTrending: (days = 7, limit = 10) => api.get('/papers/trending', { params: { days, limit } })
}

export const topicsApi = {
  create: (data: any) => api.post('/topics', data),
  getAll: (includeInactive = false) => api.get('/topics', { params: { include_inactive: includeInactive } }),
  getById: (id: number) => api.get(`/topics/${id}`),
  update: (id: number, data: any) => api.put(`/topics/${id}`, data),
  delete: (id: number) => api.delete(`/topics/${id}`),
  regenerateKeywords: (id: number, numKeywords = 7) =>
    api.post(`/topics/${id}/regenerate-keywords`, null, { params: { num_keywords: numKeywords } }),
  getStats: (id: number) => api.get(`/topics/${id}/stats`)
}

export const collectionsApi = {
  add: (data: any) => api.post('/collections', data),
  getAll: (params: any = {}) => api.get('/collections', { params }),
  getById: (id: number) => api.get(`/collections/${id}`),
  update: (id: number, data: any) => api.put(`/collections/${id}`, data),
  remove: (id: number) => api.delete(`/collections/${id}`),
  getTags: () => api.get('/collections/tags/list')
}

export const reportsApi = {
  getWeekly: (limit = 10) => api.get('/reports/weekly', { params: { limit } }),
  getById: (id: number) => api.get(`/reports/weekly/${id}`),
  generate: (weekStart?: string) => {
    const params = weekStart ? { week_start: weekStart } : {}
    return api.post('/reports/weekly/generate', null, { params })
  }
}

export const usersApi = {
  getStats: () => api.get('/users/stats'),
  getSystemStats: () => api.get('/users/stats/system')
}

export const adminApi = {
  triggerPaperFetch: () => api.post('/admin/tasks/fetch-papers'),
  triggerReportGeneration: () => api.post('/admin/tasks/generate-reports'),
  getTaskStatus: () => api.get('/admin/tasks/status')
}