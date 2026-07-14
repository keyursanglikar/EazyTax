import React, { createContext, useState, useEffect, useContext } from 'react'
import axios from 'axios'
import { toast } from 'sonner'

// Create the context
const AuthContext = createContext(null)

// API Base URL
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

export const AuthProvider = ({ children }) => {
  console.log('AuthProvider mounted')
  const [user, setUser] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  // Initialize auth state from localStorage
  useEffect(() => {
    console.log('AuthProvider useEffect running')
    const initAuth = async () => {
      try {
        const token = localStorage.getItem('access_token')
        if (token) {
          // Try to get current user from backend
          try {
            const response = await axios.get(`${API_URL}/auth/me`, {
              headers: {
                Authorization: `Bearer ${token}`
              }
            })
            const userData = response.data
            console.log('User data from API:', userData)
            setUser(userData)
            setIsAuthenticated(true)
          } catch (error) {
            console.error('Failed to get user:', error)
            // If token is invalid, clear it
            localStorage.removeItem('access_token')
            localStorage.removeItem('refresh_token')
            setIsAuthenticated(false)
            setUser(null)
          }
        }
      } catch (error) {
        console.error('Auth init error:', error)
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        setIsAuthenticated(false)
        setUser(null)
      } finally {
        setIsLoading(false)
      }
    }
    initAuth()
  }, [])

  // Login function - calls real backend
  const login = async (email, password) => {
    console.log('Login called with:', email)
    
    try {
      const response = await axios.post(`${API_URL}/auth/login`, {
        email,
        password
      })
      
      console.log('Login response:', response.data)
      
      const { access_token, refresh_token, user: userData } = response.data
      
      // Store tokens
      localStorage.setItem('access_token', access_token)
      localStorage.setItem('refresh_token', refresh_token)
      
      console.log('User data from login:', userData)
      
      setUser(userData)
      setIsAuthenticated(true)
      
      toast.success(`Welcome ${userData.name || 'User'}!`)
      
      return { 
        success: true, 
        user: userData 
      }
    } catch (error) {
      console.error('Login error:', error)
      
      let errorMessage = 'Login failed. Please try again.'
      
      if (error.response) {
        // The request was made and the server responded with a status code
        console.log('Error response:', error.response.data)
        
        // Handle different error response formats
        if (typeof error.response.data === 'string') {
          errorMessage = error.response.data
        } else if (error.response.data?.detail) {
          // If detail is an object with msg property (Pydantic validation error)
          if (typeof error.response.data.detail === 'object' && error.response.data.detail.msg) {
            errorMessage = error.response.data.detail.msg
          } else if (Array.isArray(error.response.data.detail)) {
            // Array of validation errors
            errorMessage = error.response.data.detail.map(e => e.msg || e.message).join(', ')
          } else {
            errorMessage = String(error.response.data.detail)
          }
        } else if (error.response.data?.message) {
          errorMessage = error.response.data.message
        }
      } else if (error.request) {
        // The request was made but no response was received
        console.log('Error request:', error.request)
        errorMessage = 'No response from server. Please check your connection.'
      }
      
      // Ensure we always pass a string to toast
      toast.error(String(errorMessage))
      
      return { 
        success: false, 
        error: String(errorMessage)
      }
    }
  }

  // Logout function
  const logout = () => {
    console.log('Logout called')
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    setUser(null)
    setIsAuthenticated(false)
    toast.info('Logged out successfully')
  }

  const value = {
    user,
    isLoading,
    isAuthenticated,
    login,
    logout
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}

// Custom hook - MUST be used inside AuthProvider
export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

// Export AuthContext for debugging
export { AuthContext }