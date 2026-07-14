import React, { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { 
  Users, 
  FileText, 
  DollarSign, 
  Clock,
  TrendingUp,
  Bell,
  CheckCircle,
  AlertCircle,
  UserCheck,
  Mail,
  ArrowUpRight,
  ArrowDownRight
} from 'lucide-react'
import DashboardLayout from '../../components/common/Layout/DashboardLayout'
import MetricCard from '../../components/common/Cards/MetricCard'
import axios from 'axios'
import safeToast from '../../utils/toast'
import { format } from 'date-fns'

const Dashboard = () => {
  const [stats, setStats] = useState([
    { title: 'Total Clients', value: '0', icon: Users, trend: 0, color: 'blue' },
    { title: 'Active Cases', value: '0', icon: FileText, trend: 0, color: 'orange' },
    { title: 'Revenue This Month', value: '₹0', icon: DollarSign, trend: 0, color: 'green' },
    { title: 'Pending Documents', value: '0', icon: Clock, trend: 0, color: 'red' },
  ])
  const [recentActivities, setRecentActivities] = useState([])
  const [notifications, setNotifications] = useState([])
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
    fetchNotifications()
  }, [])

  const fetchDashboardData = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
      
      const response = await axios.get(`${API_URL}/dashboard/ca`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      
      const data = response.data
      setStats([
        { 
          title: 'Total Clients', 
          value: data.total_clients || '0', 
          icon: Users, 
          trend: data.client_growth || 0, 
          color: 'blue' 
        },
        { 
          title: 'Active Cases', 
          value: data.active_clients || '0', 
          icon: FileText, 
          trend: 0, 
          color: 'orange' 
        },
        { 
          title: 'Revenue This Month', 
          value: `₹${data.total_revenue?.toLocaleString() || '0'}`, 
          icon: DollarSign, 
          trend: data.revenue_growth || 0, 
          color: 'green' 
        },
        { 
          title: 'Pending Documents', 
          value: data.pending_documents || '0', 
          icon: Clock, 
          trend: 0, 
          color: 'red' 
        },
      ])
      
      setRecentActivities(data.recent_activities || [])
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const fetchNotifications = async () => {
    try {
      const token = localStorage.getItem('access_token')
      const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
      
      const response = await axios.get(`${API_URL}/notifications`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      
      setNotifications(response.data || [])
    } catch (error) {
      console.error('Error fetching notifications:', error)
    }
  }

  const getNotificationIcon = (type) => {
    switch(type) {
      case 'login':
        return <UserCheck className="w-4 h-4 text-blue-500" />
      case 'document':
        return <FileText className="w-4 h-4 text-yellow-500" />
      case 'payment':
        return <DollarSign className="w-4 h-4 text-green-500" />
      default:
        return <Bell className="w-4 h-4 text-gray-500" />
    }
  }

  return (
    <DashboardLayout 
      title="Dashboard" 
      subtitle="Welcome back! Here's what's happening with your clients."
    >
      {/* Stats Grid */}
      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 md:gap-6 mb-6"
      >
        {stats.map((stat, index) => (
          <MetricCard key={index} {...stat} loading={isLoading} />
        ))}
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Recent Activity */}
        <div className="lg:col-span-2 bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Recent Activity</h2>
          <div className="space-y-4">
            {recentActivities.length === 0 ? (
              <p className="text-gray-500 text-center py-4">No recent activity</p>
            ) : (
              recentActivities.map((activity, index) => (
                <div key={index} className="flex items-center justify-between py-2 border-b">
                  <div className="flex items-center space-x-3">
                    <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center">
                      {activity.type === 'client_created' && <Users size={20} className="text-primary-500" />}
                      {activity.type === 'document_uploaded' && <FileText size={20} className="text-primary-500" />}
                      {activity.type === 'payment_received' && <DollarSign size={20} className="text-primary-500" />}
                    </div>
                    <div>
                      <p className="text-sm font-medium">{activity.title}</p>
                      <p className="text-xs text-gray-500">
                        {format(new Date(activity.time), 'MMM dd, yyyy h:mm a')}
                      </p>
                    </div>
                  </div>
                  <span className={`text-sm ${
                    activity.status === 'completed' ? 'text-green-600' : 'text-yellow-600'
                  }`}>
                    {activity.status === 'completed' ? (
                      <CheckCircle className="w-4 h-4 inline mr-1" />
                    ) : (
                      <Clock className="w-4 h-4 inline mr-1" />
                    )}
                    {activity.status}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Notifications */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center">
            <Bell className="w-5 h-5 mr-2 text-primary-500" />
            Notifications
            {notifications.filter(n => !n.read).length > 0 && (
              <span className="ml-2 bg-red-500 text-white text-xs px-2 py-0.5 rounded-full">
                {notifications.filter(n => !n.read).length}
              </span>
            )}
          </h2>
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {notifications.length === 0 ? (
              <p className="text-gray-500 text-center py-4 text-sm">No notifications</p>
            ) : (
              notifications.map((notification) => (
                <div 
                  key={notification.id} 
                  className={`p-3 rounded-lg border ${notification.read ? 'bg-white' : 'bg-blue-50 border-blue-200'}`}
                >
                  <div className="flex items-start space-x-3">
                    <div className="mt-1">
                      {getNotificationIcon(notification.type)}
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium">{notification.message}</p>
                      <p className="text-xs text-gray-500">
                        {format(new Date(notification.created_at), 'MMM dd, yyyy h:mm a')}
                      </p>
                      {notification.data?.client_name && (
                        <p className="text-xs text-gray-400 mt-1">
                          Client: {notification.data.client_name}
                        </p>
                      )}
                    </div>
                    {!notification.read && (
                      <span className="w-2 h-2 bg-blue-500 rounded-full flex-shrink-0"></span>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  )
}

export default Dashboard