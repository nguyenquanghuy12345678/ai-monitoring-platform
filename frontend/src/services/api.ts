import axios, { AxiosInstance, AxiosRequestConfig } from 'axios'
import toast from 'react-hot-toast'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

class ApiClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token')
        if (token) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          localStorage.removeItem('auth_token')
          window.location.href = '/login'
        }
        const message = error.response?.data?.detail || error.message || 'An error occurred'
        toast.error(message)
        return Promise.reject(error)
      }
    )
  }

  async get<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.get<T>(url, config)
    return response.data
  }

  async post<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.post<T>(url, data, config)
    return response.data
  }

  async put<T>(url: string, data?: any, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.put<T>(url, data, config)
    return response.data
  }

  async delete<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    const response = await this.client.delete<T>(url, config)
    return response.data
  }
}

export const apiClient = new ApiClient()

// API endpoints
export const api = {
  // Health check
  health: () => apiClient.get('/health'),

  // Data sources
  dataSources: {
    list: () => apiClient.get('/api/v1/data-sources'),
    get: (id: string) => apiClient.get(`/api/v1/data-sources/${id}`),
    create: (data: any) => apiClient.post('/api/v1/data-sources', data),
    update: (id: string, data: any) => apiClient.put(`/api/v1/data-sources/${id}`, data),
    delete: (id: string) => apiClient.delete(`/api/v1/data-sources/${id}`),
    metrics: (id: string) => apiClient.get(`/api/v1/data-sources/${id}/metrics`),
  },

  // Metrics
  metrics: {
    list: (params?: any) => apiClient.get('/api/v1/metrics', { params }),
    get: (id: string) => apiClient.get(`/api/v1/metrics/${id}`),
    data: (id: string, params?: any) => apiClient.get(`/api/v1/metrics/${id}/data`, { params }),
  },

  // Anomalies
  anomalies: {
    list: (params?: any) => apiClient.get('/api/v1/anomalies', { params }),
    get: (id: string) => apiClient.get(`/api/v1/anomalies/${id}`),
    update: (id: string, data: any) => apiClient.put(`/api/v1/anomalies/${id}`, data),
    stats: () => apiClient.get('/api/v1/anomalies/stats'),
  },

  // Predictions
  predictions: {
    list: (params?: any) => apiClient.get('/api/v1/predictions', { params }),
    get: (id: string) => apiClient.get(`/api/v1/predictions/${id}`),
    forecast: (metricId: string, horizon: number) =>
      apiClient.post('/api/v1/predictions/forecast', { metric_id: metricId, horizon }),
  },

  // Models
  models: {
    list: () => apiClient.get('/api/v1/models'),
    get: (id: string) => apiClient.get(`/api/v1/models/${id}`),
    train: (data: any) => apiClient.post('/api/v1/models/train', data),
    evaluate: (id: string) => apiClient.post(`/api/v1/models/${id}/evaluate`),
    performance: (id: string) => apiClient.get(`/api/v1/models/${id}/performance`),
  },

  // Alerts
  alerts: {
    list: (params?: any) => apiClient.get('/api/v1/alerts', { params }),
    get: (id: string) => apiClient.get(`/api/v1/alerts/${id}`),
    acknowledge: (id: string) => apiClient.post(`/api/v1/alerts/${id}/acknowledge`),
    resolve: (id: string) => apiClient.post(`/api/v1/alerts/${id}/resolve`),
    rules: {
      list: () => apiClient.get('/api/v1/alert-rules'),
      create: (data: any) => apiClient.post('/api/v1/alert-rules', data),
      update: (id: string, data: any) => apiClient.put(`/api/v1/alert-rules/${id}`, data),
      delete: (id: string) => apiClient.delete(`/api/v1/alert-rules/${id}`),
    },
  },

  // Dashboards
  dashboards: {
    list: () => apiClient.get('/api/v1/dashboards'),
    get: (id: string) => apiClient.get(`/api/v1/dashboards/${id}`),
    create: (data: any) => apiClient.post('/api/v1/dashboards', data),
    update: (id: string, data: any) => apiClient.put(`/api/v1/dashboards/${id}`, data),
    delete: (id: string) => apiClient.delete(`/api/v1/dashboards/${id}`),
  },

  // Use cases
  useCases: {
    analyze: (data: any) => apiClient.post('/api/v1/analyze', data),
    predict: (data: any) => apiClient.post('/api/v1/predict', data),
  },
}

export default api
