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

  // SAFE error message extractor - ALWAYS returns a string
  const safeGetErrorMessage = (error) => {
    console.log('Extracting error message from:', error)
    
    // If it's null or undefined
    if (!error) {
      return 'An unknown error occurred'
    }
    
    // If it's already a string, return it
    if (typeof error === 'string') {
      return error
    }
    
    // If it's an Error object
    if (error instanceof Error) {
      return error.message || 'An error occurred'
    }
    
    // Handle axios error response
    if (error.response && error.response.data) {
      const data = error.response.data
      console.log('Error response data:', data)
      
      // If data is a string
      if (typeof data === 'string') {
        return data
      }
      
      // Handle detail field
      if (data.detail) {
        // If detail is a string
        if (typeof data.detail === 'string') {
          return data.detail
        }
        
        // If detail is an array of validation errors
        if (Array.isArray(data.detail)) {
          const messages = data.detail
            .map(err => {
              if (typeof err === 'string') return err
              if (err && err.msg) return err.msg
              if (err && err.message) return err.message
              return null
            })
            .filter(msg => msg !== null)
          
          if (messages.length > 0) {
            return messages.join(', ')
          }
        }
        
        // If detail is an object with msg
        if (typeof data.detail === 'object' && data.detail !== null) {
          if (data.detail.msg) return data.detail.msg
          if (data.detail.message) return data.detail.message
        }
      }
      
      // Handle message field
      if (data.message && typeof data.message === 'string') {
        return data.message
      }
      
      // Handle error field
      if (data.error && typeof data.error === 'string') {
        return data.error
      }
    }
    
    // If error has a message property
    if (error.message && typeof error.message === 'string') {
      return error.message
    }
    
    // If error has a msg property
    if (error.msg && typeof error.msg === 'string') {
      return error.msg
    }
    
    // Last resort - convert to string safely
    try {
      const stringified = JSON.stringify(error)
      // If it's an empty object or [object Object], return generic message
      if (stringified === '{}' || stringified === '[object Object]') {
        return 'An error occurred'
      }
      return stringified
    } catch {
      return 'An unknown error occurred'
    }
  }

  // Login function
  const login = async (email, password) => {
    console.log('Login called with:', email)
    
    try {
      const response = await axios.post(`${API_URL}/auth/login`, {
        email,
        password
      })
      
      console.log('Login response:', response.data)
      
      const { access_token, refresh_token, user: userData } = response.data
      
      localStorage.setItem('access_token', access_token)
      localStorage.setItem('refresh_token', refresh_token)
      
      console.log('User data from login:', userData)
      
      setUser(userData)
      setIsAuthenticated(true)
      
      // SAFE: Always pass a string to toast
      const userName = userData?.name || 'User'
      toast.success(`Welcome ${userName}!`)
      
      return { 
        success: true, 
        user: userData 
      }
    } catch (error) {
      console.error('Login error:', error)
      
      // Get safe error message (ALWAYS returns a string)
      const errorMessage = safeGetErrorMessage(error)
      console.log('Safe error message:', errorMessage)
      
      // SAFE: Always pass a string to toast
      toast.error(errorMessage)
      
      return { 
        success: false, 
        error: errorMessage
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

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

export { AuthContext }