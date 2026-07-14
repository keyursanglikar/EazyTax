import React, { createContext, useState, useEffect, useContext } from 'react'

// Create the context
const AuthContext = createContext(null)

export const AuthProvider = ({ children }) => {
  console.log('AuthProvider mounted')
  const [user, setUser] = useState(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  useEffect(() => {
    console.log('AuthProvider useEffect running')
    const initAuth = async () => {
      try {
        const token = localStorage.getItem('access_token')
        if (token) {
          // For testing, use mock data
          const mockUser = {
            id: 1,
            name: 'CA Demo',
            email: 'ca@example.com',
            role: 'CA'
          }
          setUser(mockUser)
          setIsAuthenticated(true)
        }
      } catch (error) {
        console.error('Auth init error:', error)
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        setIsAuthenticated(false)
      } finally {
        setIsLoading(false)
      }
    }
    initAuth()
  }, [])

const login = async (email, password) => {
  console.log('Login called with:', email)
  try {
    let mockUser
    
    if (email.includes('superadmin')) {
      mockUser = {
        id: 0,
        name: 'Super Admin',
        email: 'superadmin@system.com',
        role: 'SuperAdmin'
      }
    } else if (email.includes('client')) {
      mockUser = {
        id: 2,
        name: 'Client Demo',
        email: email,
        role: 'Client'
      }
    } else {
      mockUser = {
        id: 1,
        name: 'CA Demo',
        email: email,
        role: 'CA'
      }
    }
    
    localStorage.setItem('access_token', 'mock_token')
    localStorage.setItem('refresh_token', 'mock_refresh_token')
    
    setUser(mockUser)
    setIsAuthenticated(true)
    return { success: true, user: mockUser }
  } catch (error) {
    console.error('Login error:', error)
    return { success: false, error: error.message }
  }
}
  const logout = () => {
    console.log('Logout called')
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    setUser(null)
    setIsAuthenticated(false)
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