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

  // Helper function to extract error message from various error formats
  const getErrorMessage = (error) => {
    console.log('Extracting error message from:', error)
    
    if (!error) return 'An unknown error occurred'
    
    // If it's a string, return it directly
    if (typeof error === 'string') return error
    
    // If it's an Error object
    if (error instanceof Error) return error.message || 'An error occurred'
    
    // If it's an axios error response
    if (error.response) {
      const data = error.response.data
      console.log('Error response data:', data)
      
      // Check if detail is a string
      if (typeof data === 'string') return data
      
      // Check if detail is an array of validation errors
      if (data.detail && Array.isArray(data.detail)) {
        const messages = data.detail.map(err => {
          if (typeof err === 'string') return err
          if (err.msg) return err.msg
          if (err.message) return err.message
          return JSON.stringify(err)
        })
        return messages.join(', ')
      }
      
      // Check if detail is an object with msg
      if (data.detail && typeof data.detail === 'object' && data.detail.msg) {
        return data.detail.msg
      }
      
      // Check if detail is a string
      if (data.detail && typeof data.detail === 'string') {
        return data.detail
      }
      
      // Check if message exists
      if (data.message) return data.message
      
      // If nothing else, stringify the data
      try {
        return JSON.stringify(data)
      } catch {
        return 'An error occurred on the server'
      }
    }
    
    // If it's a plain object with msg property
    if (error.msg) return error.msg
    
    // If it's a plain object with message property
    if (error.message) return error.message
    
    // Last resort - try to stringify
    try {
      return JSON.stringify(error)
    } catch {
      return 'An unknown error occurred'
    }
  }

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
      
      // Extract error message using helper
      const errorMessage = getErrorMessage(error)
      console.log('Extracted error message:', errorMessage)
      
      // Only show toast if we have a valid string
      if (errorMessage && typeof errorMessage === 'string') {
        toast.error(errorMessage)
      } else {
        toast.error('Login failed. Please try again.')
      }
      
      return { 
        success: false, 
        error: errorMessage || 'Login failed. Please try again.'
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