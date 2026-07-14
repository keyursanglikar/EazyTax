import axiosInstance from './axios.config'

export const authAPI = {
  login: (credentials) => 
    axiosInstance.post('/auth/login', credentials),
  
  register: (userData) => 
    axiosInstance.post('/auth/register', userData),
  
  forgotPassword: (email) => 
    axiosInstance.post('/auth/forgot-password', { email }),
  
  resetPassword: (token, password) => 
    axiosInstance.post('/auth/reset-password', { token, password }),
  
  verifyEmail: (token) => 
    axiosInstance.post('/auth/verify-email', { token }),
  
  getCurrentUser: () => 
    axiosInstance.get('/auth/me').then(res => res.data),
  
  logout: () => 
    axiosInstance.post('/auth/logout'),
}