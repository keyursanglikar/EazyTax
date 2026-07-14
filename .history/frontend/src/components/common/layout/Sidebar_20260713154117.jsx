import React, { useState, useEffect } from 'react'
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
  Clock,
  Home,
  FileSpreadsheet,
  ChevronDown,
  ChevronRight,
  Plus,
  List,
  FolderOpen,
  Receipt,
  TrendingUp,
  HelpCircle,
  Mail,
  Bell,
  Calendar,
  ClipboardList,
  BookOpen,
  Database,
  PieChart,
  MessageSquare,
  Download,
  Eye,
  CheckSquare,
  AlertTriangle,
  Users as UsersIcon,
  UserCheck,
  UserX,
  RefreshCw,
  Trash2,
  Edit,
  Search,
  Filter,
  Globe,
  Lock,
  Key,
  Smartphone,
  Monitor,
  Server,
  Cloud,
  ShieldCheck,
  Zap,
  Award,
  Star,
  Heart,
  Target,
  Compass,
  MapPin,
  Briefcase,
  GraduationCap,
  Award as AwardIcon,
  Trophy,
  Medal,
  Crown,
  Flag,
  Book,
  Library,
  Layers,
  Grid,
  Sliders,
  ToggleLeft,
  ToggleRight,
  Circle,
  Square,
  Hexagon,
  Octagon,
  Diamond,
  Triangle
} from 'lucide-react'
import { useAuth } from '../../../hooks/useAuth'

const Sidebar = () => {
  const location = useLocation()
  const navigate = useNavigate()
  const { logout, user } = useAuth()
  const [isOpen, setIsOpen] = useState(true)
  const [isMobile, setIsMobile] = useState(false)
  const [expandedMenus, setExpandedMenus] = useState({})

  // Handle responsive sidebar
  useEffect(() => {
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

  const toggleMenu = (menuKey) => {
    setExpandedMenus(prev => ({
      ...prev,
      [menuKey]: !prev[menuKey]
    }))
  }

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

  // Get user role display name
  const getRoleDisplayName = () => {
    switch(user?.role) {
      case 'SuperAdmin':
        return 'Super Admin'
      case 'CA':
        return 'CA Firm'
      case 'Client':
        return 'Client'
      default:
        return 'User'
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

  // Navigation items based on user role
  const getNavItems = () => {
    if (!user) return []

    switch(user.role) {
      case 'SuperAdmin':
        return [
          {
            id: 'super-dashboard',
            label: 'Dashboard',
            icon: LayoutDashboard,
            path: '/super-admin/dashboard',
            description: 'Overview & Stats'
          },
          {
            id: 'super-ca-management',
            label: 'CA Management',
            icon: Building2,
            path: '/super-admin/ca-management',
            description: 'Manage CA Accounts',
            children: [
              { id: 'super-all-cas', label: 'All CAs', path: '/super-admin/ca-management', icon: List },
              { id: 'super-create-ca', label: 'Create CA', path: '/super-admin/create-ca', icon: UserPlus },
            ]
          },
          {
            id: 'super-client-management',
            label: 'Client Management',
            icon: UsersIcon,
            path: '/super-admin/clients',
            description: 'Manage All Clients',
            children: [
              { id: 'super-all-clients', label: 'All Clients', path: '/super-admin/clients', icon: List },
              { id: 'super-create-client', label: 'Create Client', path: '/super-admin/create-client', icon: UserPlus },
            ]
          },
          {
            id: 'super-audit-logs',
            label: 'Audit Logs',
            icon: Activity,
            path: '/super-admin/audit-logs',
            description: 'System Activities'
          },
          {
            id: 'super-settings',
            label: 'System Settings',
            icon: Settings,
            path: '/super-admin/settings',
            description: 'Configure System'
          },
        ]

      case 'Client':
        return [
          {
            id: 'client-dashboard',
            label: 'Dashboard',
            icon: LayoutDashboard,
            path: '/client/dashboard',
            description: 'Your Overview'
          },
          {
            id: 'client-documents',
            label: 'Documents',
            icon: FolderOpen,
            path: '/client/documents',
            description: 'Upload & View',
            children: [
              { id: 'client-upload', label: 'Upload Documents', path: '/client/documents', icon: Upload },
              { id: 'client-my-docs', label: 'My Documents', path: '/client/documents', icon: FileText },
            ]
          },
          {
            id: 'client-invoices',
            label: 'Invoices & Payments',
            icon: CreditCard,
            path: '/client/invoices',
            description: 'Billing & Payments',
            children: [
              { id: 'client-all-invoices', label: 'All Invoices', path: '/client/invoices', icon: Receipt },
              { id: 'client-payment-history', label: 'Payment History', path: '/client/invoices', icon: CreditCard },
            ]
          },
          {
            id: 'client-status',
            label: 'Status Tracker',
            icon: Clock,
            path: '/client/status',
            description: 'Case Progress'
          },
          {
            id: 'client-support',
            label: 'Support',
            icon: HelpCircle,
            path: '/client/support',
            description: 'Get Help'
          },
        ]

      default: // CA or Staff
        return [
          {
            id: 'ca-dashboard',
            label: 'Dashboard',
            icon: LayoutDashboard,
            path: '/ca/dashboard',
            description: 'Overview & Stats'
          },
          {
            id: 'ca-clients',
            label: 'Clients',
            icon: UsersIcon,
            path: '/ca/clients',
            description: 'Manage Clients',
            children: [
              { id: 'ca-all-clients', label: 'All Clients', path: '/ca/clients', icon: List },
              { id: 'ca-add-client', label: 'Add Client', path: '/ca/clients/add', icon: UserPlus },
            ]
          },
          {
            id: 'ca-documents',
            label: 'Documents',
            icon: FileText,
            path: '/ca/documents',
            description: 'Document Management',
            children: [
              { id: 'ca-all-docs', label: 'All Documents', path: '/ca/documents', icon: FileText },
              { id: 'ca-request-docs', label: 'Request Documents', path: '/ca/documents/request', icon: Upload },
            ]
          },
          {
            id: 'ca-fees',
            label: 'Fee Structure',
            icon: DollarSign,
            path: '/ca/fees',
            description: 'Manage Fees'
          },
          {
            id: 'ca-invoices',
            label: 'Invoices',
            icon: BarChart3,
            path: '/ca/invoices',
            description: 'Billing & Invoicing',
            children: [
              { id: 'ca-all-invoices', label: 'All Invoices', path: '/ca/invoices', icon: Receipt },
              { id: 'ca-generate-invoice', label: 'Generate Invoice', path: '/ca/invoices/generate', icon: Plus },
            ]
          },
          {
            id: 'ca-reports',
            label: 'Reports',
            icon: TrendingUp,
            path: '/ca/reports',
            description: 'Analytics & Reports'
          },
          {
            id: 'ca-settings',
            label: 'Settings',
            icon: Settings,
            path: '/ca/settings',
            description: 'Account Settings'
          },
        ]
    }
  }

  const navItems = getNavItems()

  // Check if a path is active
  const isPathActive = (path) => {
    if (!path) return false
    return location.pathname === path || location.pathname.startsWith(path + '/')
  }

  // Check if any child path is active
  const isChildActive = (children) => {
    if (!children) return false
    return children.some(child => isPathActive(child.path))
  }

  // Render sidebar content
  const renderSidebarContent = () => {
    return (
      <>
        {/* Logo & Toggle */}
        <div className="flex items-center justify-between p-4 border-b border-primary-400 flex-shrink-0">
          <div className={`flex items-center space-x-2 ${!isOpen && 'justify-center w-full'}`}>
            <div className="w-8 h-8 bg-white rounded-lg flex items-center justify-center flex-shrink-0 shadow-md">
              <span className="text-primary-500 font-bold text-sm">CA</span>
            </div>
            {isOpen && (
              <span className="text-lg font-bold truncate text-white">CA Firm</span>
            )}
          </div>
          {!isMobile && (
            <button 
              onClick={toggleSidebar}
              className="p-2 rounded-lg hover:bg-primary-400 transition-colors flex-shrink-0 text-white hover:text-white"
              aria-label="Toggle Sidebar"
            >
              {isOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          )}
          {isMobile && (
            <button 
              onClick={() => setIsOpen(false)}
              className="p-2 rounded-lg hover:bg-primary-400 transition-colors flex-shrink-0 text-white"
              aria-label="Close Sidebar"
            >
              <X size={20} />
            </button>
          )}
        </div>

        {/* User Profile */}
        {user && (
          <div className={`p-4 border-b border-primary-400 ${!isOpen && 'flex justify-center'}`}>
            <div className={`flex items-center ${isOpen ? 'space-x-3' : 'justify-center'}`}>
              <div className="w-10 h-10 rounded-full bg-white text-primary-500 flex items-center justify-center font-bold text-sm flex-shrink-0 shadow-md">
                {getUserInitials()}
              </div>
              {isOpen && (
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium truncate text-white">{user.name || 'User'}</p>
                  <div className="flex items-center space-x-2">
                    <span className={`text-xs px-2 py-0.5 rounded-full inline-block ${getRoleBadgeColor()}`}>
                      {getRoleDisplayName()}
                    </span>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto py-4 scrollbar-thin scrollbar-thumb-primary-400 scrollbar-track-transparent">
          {navItems.map((item, index) => {
            const hasChildren = item.children && item.children.length > 0
            const isExpanded = expandedMenus[index] || isChildActive(item.children)
            const isActive = isPathActive(item.path)
            const Icon = item.icon

            if (hasChildren) {
              return (
                <div key={item.id || index} className="mb-1">
                  <button
                    onClick={() => isOpen && toggleMenu(index)}
                    className={`
                      w-full flex items-center px-4 py-3 transition-all duration-200
                      ${isActive ? 'bg-primary-600' : 'hover:bg-primary-400'}
                      ${!isOpen && 'justify-center px-2'}
                      group relative
                    `}
                    title={!isOpen ? item.label : ''}
                    aria-expanded={isExpanded}
                  >
                    <Icon size={20} className={`flex-shrink-0 ${isActive ? 'text-white' : 'text-primary-200'}`} />
                    {isOpen && (
                      <div className="flex-1 flex items-center justify-between ml-3">
                        <div className="flex-1 min-w-0 text-left">
                          <p className={`text-sm font-medium truncate ${isActive ? 'text-white' : 'text-primary-100'}`}>
                            {item.label}
                          </p>
                          <p className="text-xs text-primary-300 truncate">{item.description}</p>
                        </div>
                        {isExpanded ? (
                          <ChevronDown size={16} className="text-primary-300 flex-shrink-0" />
                        ) : (
                          <ChevronRight size={16} className="text-primary-300 flex-shrink-0" />
                        )}
                      </div>
                    )}
                    {!isOpen && (
                      <div className="absolute left-16 top-1/2 -translate-y-1/2 bg-gray-900 text-white text-xs px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
                        {item.label}
                      </div>
                    )}
                  </button>
                  
                  {isOpen && isExpanded && (
                    <div className="ml-4 pl-4 border-l-2 border-primary-400 mt-1">
                      {item.children.map((child) => {
                        const isChildActive = isPathActive(child.path)
                        const ChildIcon = child.icon
                        return (
                          <Link
                            key={child.id || child.path}
                            to={child.path}
                            className={`
                              flex items-center px-4 py-2.5 rounded-lg transition-all duration-200
                              ${isChildActive ? 'bg-primary-600 text-white' : 'text-primary-100 hover:bg-primary-400 hover:text-white'}
                            `}
                          >
                            <ChildIcon size={16} className="flex-shrink-0" />
                            <span className="ml-3 text-sm">{child.label}</span>
                          </Link>
                        )
                      })}
                    </div>
                  )}
                </div>
              )
            }

            return (
              <Link
                key={item.id || index}
                to={item.path}
                className={`
                  flex items-center px-4 py-3 transition-all duration-200
                  ${isActive ? 'bg-primary-600 border-r-4 border-white' : 'hover:bg-primary-400'}
                  ${!isOpen && 'justify-center px-2'}
                  group relative
                `}
                title={!isOpen ? item.label : ''}
              >
                <Icon size={20} className={`flex-shrink-0 ${isActive ? 'text-white' : 'text-primary-200'}`} />
                {isOpen && (
                  <div className="flex-1 min-w-0 ml-3">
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
              <p className="text-xs font-medium text-white">Contact support</p>
              <div className="mt-2 flex space-x-2">
                <button className="text-xs bg-white/20 text-white px-2 py-1 rounded hover:bg-white/30 transition-colors">
                  <Mail className="w-3 h-3 inline mr-1" />
                  Email
                </button>
                <button className="text-xs bg-white/20 text-white px-2 py-1 rounded hover:bg-white/30 transition-colors">
                  <HelpCircle className="w-3 h-3 inline mr-1" />
                  Help
                </button>
              </div>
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
            <div className="mt-3 flex items-center justify-between text-xs text-primary-300">
              <span>Version 1.0.0</span>
              <span className="flex items-center">
                <span className="w-1.5 h-1.5 bg-green-400 rounded-full mr-1.5 animate-pulse"></span>
                Online
              </span>
            </div>
          )}
        </div>
      </>
    )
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
          shadow-2xl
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
      shadow-lg
    `}>
      {renderSidebarContent()}
    </aside>
  )
}

export default Sidebar