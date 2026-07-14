import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../../hooks/useAuth'
import { motion } from 'framer-motion'
import { Eye, EyeOff, Loader2 } from 'lucide-react'

const Login = () => {
  console.log('Login component rendering')
  const navigate = useNavigate()
  
  // Wrap useAuth in try-catch for better error handling
  let auth
  try {
    auth = useAuth()
  } catch (error) {
    console.error('Auth context error:', error)
    // If auth context is not available, show error
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-[#1B2A4A] to-[#0F1A2E] p-4">
        <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md p-8 text-center">
          <h1 className="text-2xl font-bold text-red-600 mb-4">Error</h1>
          <p className="text-gray-600">Authentication system is not available. Please try again later.</p>
          <button 
            onClick={() => window.location.reload()}
            className="mt-4 btn-primary"
          >
            Reload Page
          </button>
        </div>
      </div>
    )
  }

  const { login } = auth
  const [formData, setFormData] = useState({ email: 'ca@example.com', password: 'password' })
  const [showPassword, setShowPassword] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    console.log('Login form submitted')
    setError('')
    setIsLoading(true)
    
    try {
      const result = await login(formData.email, formData.password)
      setIsLoading(false)
      
      if (result.success) {
        console.log('Login successful, navigating...')
        if (result.user?.role === 'Client') {
          navigate('/client/dashboard')
        } else {
          navigate('/ca/dashboard')
        }
      } else {
        setError(result.error || 'Login failed. Please try again.')
      }
    } catch (err) {
      setIsLoading(false)
      setError('An unexpected error occurred. Please try again.')
      console.error('Login error:', err)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-[#1B2A4A] to-[#0F1A2E] p-4">
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="bg-white rounded-2xl shadow-2xl w-full max-w-md p-8"
      >
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-[#1B2A4A]">CA Firm</h1>
          <p className="text-gray-600 mt-2">Welcome back! Please login to your account</p>
        </div>

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-600 rounded-lg text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Email Address
            </label>
            <input
              type="email"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1B2A4A] focus:border-transparent transition-all"
              placeholder="ca@example.com"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Password
            </label>
            <div className="relative">
              <input
                type={showPassword ? 'text' : 'password'}
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-[#1B2A4A] focus:border-transparent transition-all pr-12"
                placeholder="••••••••"
                required
              />
              <button
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700"
              >
                {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
              </button>
            </div>
          </div>

          <div className="flex items-center justify-between">
            <Link to="/forgot-password" className="text-sm text-[#1B2A4A] hover:text-[#16223b]">
              Forgot password?
            </Link>
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full bg-[#1B2A4A] text-white px-4 py-2 rounded-lg hover:bg-[#16223b] transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
          >
            {isLoading ? (
              <>
                <Loader2 className="animate-spin mr-2" size={20} />
                Logging in...
              </>
            ) : (
              'Sign In'
            )}
          </button>
        </form>

        <p className="text-center text-sm text-gray-600 mt-6">
          Don't have an account?{' '}
          <Link to="/register" className="text-[#1B2A4A] hover:text-[#16223b] font-medium">
            Sign up
          </Link>
        </p>
        
        <div className="mt-4 p-4 bg-gray-50 rounded-lg">
          <p className="text-xs text-gray-500 mb-2">Test Accounts (click to auto-fill):</p>
          <div className="space-y-1">
            <button 
              type="button"
              onClick={() => setFormData({ email: 'ca@example.com', password: 'password' })}
              className="text-xs text-[#1B2A4A] hover:underline block w-full text-left"
            >
              CA: ca@example.com
            </button>
            <button 
              type="button"
              onClick={() => setFormData({ email: 'client@example.com', password: 'password' })}
              className="text-xs text-[#1B2A4A] hover:underline block w-full text-left"
            >
              Client: client@example.com
            </button>
          </div>
        </div>
      </motion.div>
    </div>
  )
}

export default Login