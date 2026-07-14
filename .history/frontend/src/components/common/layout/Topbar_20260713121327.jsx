import React, { useState } from 'react'
import { Bell, User, Search, Menu } from 'lucide-react'
import { useAuth } from '../../../hooks/useAuth'

const Topbar = () => {
  const { user } = useAuth()
  const [showNotifications, setShowNotifications] = useState(false)
  const [showProfile, setShowProfile] = useState(false)

  return (
    <header className="bg-white border-b border-gray-200 h-16 flex items-center justify-between px-6">
      <div className="flex items-center flex-1">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={20} />
          <input
            type="text"
            placeholder="Search clients, documents, invoices..."
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          />
        </div>
      </div>

      <div className="flex items-center space-x-4">
        <button 
          className="relative p-2 rounded-lg hover:bg-gray-100 transition-colors"
          onClick={() => setShowNotifications(!showNotifications)}
        >
          <Bell size={20} />
          <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
        </button>

        <div className="relative">
          <button 
            className="flex items-center space-x-2 p-2 rounded-lg hover:bg-gray-100 transition-colors"
            onClick={() => setShowProfile(!showProfile)}
          >
            <div className="w-8 h-8 rounded-full bg-primary-500 text-white flex items-center justify-center">
              {user?.name?.charAt(0) || 'U'}
            </div>
            <span className="text-sm font-medium hidden md:block">{user?.name}</span>
          </button>

          {showProfile && (
            <div className="absolute right-0 mt-2 w-48 bg-white rounded-lg shadow-lg border border-gray-200 py-2 z-50">
              <div className="px-4 py-2 border-b border-gray-200">
                <p className="text-sm font-medium">{user?.name}</p>
                <p className="text-xs text-gray-500">{user?.email}</p>
                <span className="text-xs text-primary-500 font-medium">{user?.role}</span>
              </div>
              <button className="w-full text-left px-4 py-2 text-sm hover:bg-gray-100 transition-colors">
                Profile Settings
              </button>
              <button className="w-full text-left px-4 py-2 text-sm hover:bg-gray-100 transition-colors text-red-600">
                Logout
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  )
}

export default Topbar