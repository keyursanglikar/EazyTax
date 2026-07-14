import React from 'react'
import { motion } from 'framer-motion'
import { 
  Users, 
  FileText, 
  DollarSign, 
  Clock,
  TrendingUp,
  ArrowUpRight,
  ArrowDownRight
} from 'lucide-react'
import StatCard from '../../components/common/Cards/StatCard'
import Sidebar from '../../components/common/Layout/Sidebar'
import Topbar from '../../components/common/Layout/Topbar'

const Dashboard = () => {
  const stats = [
    { title: 'Total Clients', value: '156', icon: Users, trend: 12, color: 'blue' },
    { title: 'Active Cases', value: '43', icon: FileText, trend: -3, color: 'orange' },
    { title: 'Revenue This Month', value: '₹2,45,000', icon: DollarSign, trend: 18, color: 'green' },
    { title: 'Pending Documents', value: '27', icon: Clock, trend: -8, color: 'red' },
  ]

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
              <StatCard key={index} {...stat} />
            ))}
          </motion.div>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-lg font-semibold mb-4">Recent Activity</h2>
              <div className="space-y-4">
                {[1, 2, 3, 4, 5].map((item) => (
                  <div key={item} className="flex items-center justify-between py-2 border-b">
                    <div className="flex items-center space-x-3">
                      <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center">
                        <Users size={20} className="text-primary-500" />
                      </div>
                      <div>
                        <p className="text-sm font-medium">New client added</p>
                        <p className="text-xs text-gray-500">2 hours ago</p>
                      </div>
                    </div>
                    <span className="text-sm text-green-600">Completed</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
              <div className="space-y-3">
                <button className="btn-primary w-full text-sm">Add New Client</button>
                <button className="btn-secondary w-full text-sm">Request Documents</button>
                <button className="btn-outline w-full text-sm">Generate Invoice</button>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}

export default Dashboard