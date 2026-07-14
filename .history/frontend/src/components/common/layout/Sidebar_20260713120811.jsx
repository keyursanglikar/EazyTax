import React, { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { 
  LayoutDashboard, 
  Users, 
  FileText, 
  DollarSign, 
  BarChart3, 
  Settings,
  LogOut,
  Menu,
  X
} from 'lucide-react'
import { useAuth } from '../../../hooks/useAuth'

const Sidebar = () => {
  const location = useLocation()
  const { logout, user } = useAuth()
  const [isOpen, setIsOpen] = useState(true)
  
  const navItems = user?.role === 'Client' ? [
    { path: '/client/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/client/documents', icon: FileText, label: 'Documents' },
    { path: '/client/invoices', icon: DollarSign, label: 'Invoices' },
    { path: '/client/status', icon: BarChart3, label: 'Status' },
  ] : [
    { path: '/ca/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/ca/clients', icon: Users, label: 'Clients' },
    { path: '/ca/documents', icon: FileText, label: 'Documents' },
    { path: '/ca/fees', icon: DollarSign, label: 'Fee Structure' },
    { path: '/ca/invoices', icon: BarChart3, label: 'Invoices' },
    { path: '/ca/reports', icon: BarChart3, label: 'Reports' },
    { path: '/ca/settings', icon: Settings, label: 'Settings' },
  ]

  return (
    <aside className={`bg-primary-500 text-white h-screen fixed top-0 left-0 z-50 transition-all duration-300 ${
      isOpen ? 'w-64' : 'w-20'
    }`}>
      <div className="flex items-center justify-between p-4 border-b border-primary-400">
        {isOpen && <span className="text-xl font-bold">CA Firm</span>}
        <button 
          onClick={() => setIsOpen(!isOpen)}
          className="p-2 rounded-lg hover:bg-primary-400 transition-colors"
        >
          {isOpen ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>

      <nav className="mt-8">
        {navItems.map((item) => {
          const isActive = location.pathname === item.path
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center px-4 py-3 transition-colors ${
                isActive 
                  ? 'bg-primary-600 border-r-4 border-white' 
                  : 'hover:bg-primary-400'
              }`}
            >
              <item.icon size={20} className="min-w-[20px]" />
              {isOpen && <span className="ml-3">{item.label}</span>}
            </Link>
          )
        })}
      </nav>

      <div className="absolute bottom-0 w-full border-t border-primary-400 p-4">
        <button
          onClick={logout}
          className="flex items-center w-full px-4 py-2 rounded-lg hover:bg-primary-400 transition-colors"
        >
          <LogOut size={20} />
          {isOpen && <span className="ml-3">Logout</span>}
        </button>
      </div>
    </aside>
  )
}

export default Sidebar