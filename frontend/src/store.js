import { create } from 'zustand'
import axios from 'axios'

const API_URL = '/api'

export const useStore = create((set, get) => ({
  // Auth
  token: localStorage.getItem('token'),
  userId: localStorage.getItem('userId'),
  user: null,
  loading: false,

  login: async (username, password) => {
    set({ loading: true })
    try {
      const response = await axios.post(`${API_URL}/auth/login`, {
        username,
        password
      })
      const { access_token, user_id } = response.data
      localStorage.setItem('token', access_token)
      localStorage.setItem('userId', user_id)
      set({ token: access_token, userId: user_id, loading: false })
      return true
    } catch (error) {
      console.error('Login failed:', error)
      set({ loading: false })
      return false
    }
  },

  register: async (username, email, password) => {
    set({ loading: true })
    try {
      const response = await axios.post(`${API_URL}/auth/register`, {
        username,
        email,
        password
      })
      set({ loading: false })
      return true
    } catch (error) {
      console.error('Registration failed:', error)
      set({ loading: false })
      return false
    }
  },

  logout: () => {
    localStorage.removeItem('token')
    localStorage.removeItem('userId')
    set({ token: null, userId: null, user: null })
  },

  // Subscribers
  subscribers: [],
  currentSubscriber: null,
  searchResults: null,

  searchSubscriber: async (phone) => {
    const token = get().token
    if (!token) return null

    try {
      const response = await axios.get(`${API_URL}/subscribers/search?phone=${phone}`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      set({ searchResults: response.data, currentSubscriber: response.data.subscriber })
      return response.data
    } catch (error) {
      console.error('Search failed:', error)
      return null
    }
  },

  getSubscribers: async () => {
    const token = get().token
    if (!token) return

    try {
      const response = await axios.get(`${API_URL}/subscribers`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      set({ subscribers: response.data })
    } catch (error) {
      console.error('Failed to fetch subscribers:', error)
    }
  },

  // Antennas
  antennas: [],
  kmzUploadResult: null,

  getAntennas: async () => {
    const token = get().token
    if (!token) return

    try {
      const response = await axios.get(`${API_URL}/antennas`, {
        headers: { Authorization: `Bearer ${token}` }
      })
      set({ antennas: response.data })
    } catch (error) {
      console.error('Failed to fetch antennas:', error)
    }
  },

  uploadKmz: async (file, description = '', importAsAntennas = true) => {
    const token = get().token
    if (!token || !file) return null

    const formData = new FormData()
    formData.append('file', file)
    formData.append('description', description)
    formData.append('import_as_antennas', String(importAsAntennas))

    try {
      const response = await axios.post(`${API_URL}/kmz/upload`, formData, {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data'
        }
      })
      set({ kmzUploadResult: response.data })
      await get().getAntennas()
      return response.data
    } catch (error) {
      console.error('KMZ upload failed:', error)
      return null
    }
  },

  importDemoSites: async () => {
    const token = get().token
    if (!token) return null

    try {
      const response = await axios.post(`${API_URL}/kmz/import-demo`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      })
      await get().getAntennas()
      return response.data
    } catch (error) {
      console.error('Demo import failed:', error)
      return null
    }
  },

  downloadDemoFile: async (format = 'kmz') => {
    const token = get().token
    if (!token) return false

    const endpoint = format === 'csv' ? '/kmz/demo-sites.csv' : '/kmz/demo-sites.kmz'
    const filename = format === 'csv' ? 'togo_demo_sites.csv' : 'togo_demo_sites.kmz'

    try {
      const response = await axios.get(`${API_URL}${endpoint}`, {
        headers: { Authorization: `Bearer ${token}` },
        responseType: 'blob'
      })

      const blob = new Blob([response.data])
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = filename
      document.body.appendChild(a)
      a.click()
      a.remove()
      window.URL.revokeObjectURL(url)
      return true
    } catch (error) {
      console.error('Demo file download failed:', error)
      return false
    }
  },
}))
