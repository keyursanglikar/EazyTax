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
  Mail
} from 'lucide-react'
import StatCard from '../../components/common/Cards/MetricCard'
import Sidebar from '../../components/common/Layout/Sidebar'
import Topbar from '../../components/common/Layout/Topbar'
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
      
      const response = await axios.get(`${API_URL}/ca/dashboard`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      
      const data = response.data
      setStats([
        { title: 'Total Clients', value: data.total_clients || '0', icon: Users, trend: data.client_growth || 0, color: 'blue' },
        { title: 'Active Cases', value: data.active_cases || '0', icon: FileText, trend: 0, color: 'orange' },
        { title: 'Revenue This Month', value: `₹${data.revenue || '0'}`, icon: DollarSign, trend: data.revenue_growth || 0, color: 'green' },
        { title: 'Pending Documents', value: data.pending_documents || '0', icon: Clock, trend: 0, color: 'red' },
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
      // Set mock notifications for demo
      setNotifications([
        {
          id: 1,
          type: 'login',
          message: 'Client John Doe logged in',
          time: new Date().toISOString(),
          read: false,
          client_name: 'John Doe',
          client_email: 'john@example.com'
        }
      ])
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
    <div className="flex h-screen bg-background">
      <Sidebar />
      <div className="flex-1 ml-64">
        <Topbar />
        <main className="p-6">
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8"
          >
            {stats.map((stat, index) => (
              <StatCard key={index} {...stat} loading={isLoading} />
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
                          {activity.icon ? (
                            <activity.icon size={20} className="text-primary-500" />
                          ) : (
                            <Users size={20} className="text-primary-500" />
                          )}
                        </div>
                        <div>
                          <p className="text-sm font-medium">{activity.title}</p>
                          <p className="text-xs text-gray-500">{activity.time}</p>
                        </div>
                      </div>
                      <span className="text-sm text-green-600">{activity.status}</span>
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
                            {format(new Date(notification.time), 'MMM dd, yyyy h:mm a')}
                          </p>
                          {notification.client_name && (
                            <p className="text-xs text-gray-400 mt-1">
                              Client: {notification.client_name} ({notification.client_email})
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
        </main>
      </div>
    </div>
  )
}

export default Dashboard