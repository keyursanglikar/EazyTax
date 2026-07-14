import React, { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { 
  LayoutDashboard, 
  Users, 
  FileText, 
  DollarSign, 
  BarChart3, 
  Settings,
  LogOut,
  Menu,
  X,
  UserPlus,
  Building2,
  Activity,
  Shield,
  UserCog,
  FileCheck,
  Upload,
  CreditCard,
  Clock
} from 'lucide-react'
import { useAuth } from '../../../hooks/useAuth'

const Sidebar = () => {
  const location = useLocation()
  const navigate = useNavigate()
  const { logout, user } = useAuth()
  const [isOpen, setIsOpen] = useState(true)
  const [isMobile, setIsMobile] = useState(false)

  // Handle responsive sidebar
  React.useEffect(() => {
    const handleResize = () => {
      const mobile = window.innerWidth < 768
      setIsMobile(mobile)
      if (mobile) {
        setIsOpen(false)
      } else {
        setIsOpen(true)
      }
    }
    handleResize()
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const toggleSidebar = () => {
    setIsOpen(!isOpen)
  }

  // Navigation items based on user role
  const getNavItems = () => {
    if (!user) return []

    switch(user.role) {
      case 'SuperAdmin':
        return [
          { 
            path: '/super-admin/dashboard', 
            icon: LayoutDashboard, 
            label: 'Dashboard',
            description: 'Overview & Stats'
          },
          { 
            path: '/super-admin/ca-management', 
            icon: Building2, 
            label: 'CA Management',
            description: 'Manage CA Accounts'
          },
          { 
            path: '/super-admin/audit-logs', 
            icon: Activity, 
            label: 'Audit Logs',
            description: 'System Activities'
          },
          { 
            path: '/super-admin/settings', 
            icon: Settings, 
            label: 'System Settings',
            description: 'Configure System'
          },
        ]

      case 'Client':
        return [
          { 
            path: '/client/dashboard', 
            icon: LayoutDashboard, 
            label: 'Dashboard',
            description: 'Your Overview'
          },
          { 
            path: '/client/documents', 
            icon: Upload, 
            label: 'Documents',
            description: 'Upload & View'
          },
          { 
            path: '/client/invoices', 
            icon: CreditCard, 
            label: 'Invoices',
            description: 'Billing & Payments'
          },
          { 
            path: '/client/status', 
            icon: Clock, 
            label: 'Status Tracker',
            description: 'Case Progress'
          },
        ]

      default: // CA or Staff
        return [
          { 
            path: '/ca/dashboard', 
            icon: LayoutDashboard, 
            label: 'Dashboard',
            description: 'Overview & Stats'
          },
          { 
            path: '/ca/clients', 
            icon: Users, 
            label: 'Clients',
            description: 'Manage Clients'
          },
          { 
            path: '/ca/documents', 
            icon: FileText, 
            label: 'Documents',
            description: 'Document Management'
          },
          { 
            path: '/ca/fees', 
            icon: DollarSign, 
            label: 'Fee Structure',
            description: 'Manage Fees'
          },
          { 
            path: '/ca/invoices', 
            icon: BarChart3, 
            label: 'Invoices',
            description: 'Billing & Invoicing'
          },
          { 
            path: '/ca/reports', 
            icon: FileCheck, 
            label: 'Reports',
            description: 'Analytics & Reports'
          },
          { 
            path: '/ca/settings', 
            icon: Settings, 
            label: 'Settings',
            description: 'Account Settings'
          },
        ]
    }
  }

  const navItems = getNavItems()

  // Get user role badge color
  const getRoleBadgeColor = () => {
    switch(user?.role) {
      case 'SuperAdmin':
        return 'bg-purple-100 text-purple-700'
      case 'CA':
        return 'bg-blue-100 text-blue-700'
      case 'Client':
        return 'bg-green-100 text-green-700'
      default:
        return 'bg-gray-100 text-gray-700'
    }
  }

  // Get user initials
  const getUserInitials = () => {
    if (!user?.name) return 'U'
    return user.name
      .split(' ')
      .map(word => word[0])
      .join('')
      .toUpperCase()
      .slice(0, 2)
  }

  // Mobile overlay
  if (isMobile && isOpen) {
    return (
      <>
        <div 
          className="fixed inset-0 bg-black/50 z-40"
          onClick={() => setIsOpen(false)}
        />
        <aside className={`
          fixed top-0 left-0 h-full bg-primary-500 text-white z-50
          transition-transform duration-300 ease-in-out
          w-72
          ${isOpen ? 'translate-x-0' : '-translate-x-full'}
          flex flex-col
        `}>
          {renderSidebarContent()}
        </aside>
      </>
    )
  }

  // Desktop sidebar
  return (
    <aside className={`
      fixed top-0 left-0 h-full bg-primary-500 text-white z-40
      transition-all duration-300 ease-in-out
      ${isOpen ? 'w-64' : 'w-20'}
      hidden md:flex flex-col
    `}>
      {renderSidebarContent()}
    </aside>
  )

  function renderSidebarContent() {
    return (
      <>
        {/* Logo & Toggle */}
        <div className="flex items-center justify-between p-4 border-b border-primary-400 flex-shrink-0">
          <div className={`flex items-center space-x-2 ${!isOpen && 'justify-center w-full'}`}>
            <div className="w-8 h-8 bg-white rounded-lg flex items-center justify-center flex-shrink-0">
              <span className="text-primary-500 font-bold text-sm">CA</span>
            </div>
            {isOpen && (
              <span className="text-lg font-bold truncate">CA Firm</span>
            )}
          </div>
          {!isMobile && (
            <button 
              onClick={toggleSidebar}
              className="p-2 rounded-lg hover:bg-primary-400 transition-colors flex-shrink-0"
            >
              {isOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          )}
          {isMobile && (
            <button 
              onClick={() => setIsOpen(false)}
              className="p-2 rounded-lg hover:bg-primary-400 transition-colors flex-shrink-0"
            >
              <X size={20} />
            </button>
          )}
        </div>

        {/* User Profile */}
        {user && (
          <div className={`p-4 border-b border-primary-400 ${!isOpen && 'flex justify-center'}`}>
            <div className={`flex items-center ${isOpen ? 'space-x-3' : 'justify-center'}`}>
              <div className="w-10 h-10 rounded-full bg-white text-primary-500 flex items-center justify-center font-bold text-sm flex-shrink-0">
                {getUserInitials()}
              </div>
              {isOpen && (
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium truncate">{user.name || 'User'}</p>
                  <span className={`text-xs px-2 py-0.5 rounded-full inline-block ${getRoleBadgeColor()}`}>
                    {user.role || 'User'}
                  </span>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto py-4">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`
                  flex items-center px-4 py-3 transition-all duration-200
                  ${isActive 
                    ? 'bg-primary-600 border-r-4 border-white' 
                    : 'hover:bg-primary-400'
                  }
                  ${!isOpen && 'justify-center px-2'}
                  group relative
                `}
                title={!isOpen ? item.label : ''}
              >
                <item.icon size={20} className={`flex-shrink-0 ${isActive ? 'text-white' : 'text-primary-200'}`} />
                {isOpen && (
                  <div className="ml-3 flex-1 min-w-0">
                    <p className={`text-sm font-medium truncate ${isActive ? 'text-white' : 'text-primary-100'}`}>
                      {item.label}
                    </p>
                    <p className="text-xs text-primary-300 truncate">{item.description}</p>
                  </div>
                )}
                {!isOpen && (
                  <div className="absolute left-16 top-1/2 -translate-y-1/2 bg-gray-900 text-white text-xs px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
                    {item.label}
                  </div>
                )}
              </Link>
            )
          })}
        </nav>

        {/* Bottom Section */}
        <div className="border-t border-primary-400 p-4 flex-shrink-0">
          {isOpen && (
            <div className="mb-3 p-3 bg-primary-600 rounded-lg">
              <p className="text-xs text-primary-200">Need help?</p>
              <p className="text-xs font-medium">Contact support</p>
            </div>
          )}
          <button
            onClick={handleLogout}
            className={`
              flex items-center w-full px-4 py-2 rounded-lg 
              hover:bg-primary-400 transition-colors
              ${!isOpen && 'justify-center px-2'}
              group relative
            `}
          >
            <LogOut size={20} className="flex-shrink-0 text-primary-200" />
            {isOpen && <span className="ml-3 text-sm text-primary-100">Logout</span>}
            {!isOpen && (
              <div className="absolute left-16 top-1/2 -translate-y-1/2 bg-gray-900 text-white text-xs px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
                Logout
              </div>
            )}
          </button>
          {isOpen && (
            <div className="mt-3 text-xs text-primary-300 text-center">
              Version 1.0.0
            </div>
          )}
        </div>
      </>
    )
  }
}

export default Sidebar