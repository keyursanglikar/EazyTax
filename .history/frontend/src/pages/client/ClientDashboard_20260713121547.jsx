import React from 'react'
import Sidebar from '../../components/common/Layout/Sidebar'
import Topbar from '../../components/common/Layout/Topbar'
import { FileText, DollarSign, Clock, CheckCircle, Upload, Eye } from 'lucide-react'

const ClientDashboard = () => {
  return (
    <div className="flex h-screen bg-background">
      <Sidebar />
      <div className="flex-1 ml-64">
        <Topbar />
        <main className="p-6">
          <div className="mb-6">
            <h1 className="text-2xl font-bold">Welcome back, John!</h1>
            <p className="text-gray-500">Track your documents and bills here</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-white rounded-xl shadow-sm p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Documents</p>
                  <p className="text-2xl font-bold">12</p>
                </div>
                <FileText size={24} className="text-primary-500" />
              </div>
            </div>
            <div className="bg-white rounded-xl shadow-sm p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Pending</p>
                  <p className="text-2xl font-bold">3</p>
                </div>
                <Clock size={24} className="text-orange-500" />
              </div>
            </div>
            <div className="bg-white rounded-xl shadow-sm p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Approved</p>
                  <p className="text-2xl font-bold">9</p>
                </div>
                <CheckCircle size={24} className="text-green-500" />
              </div>
            </div>
            <div className="bg-white rounded-xl shadow-sm p-4">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">Total Bills</p>
                  <p className="text-2xl font-bold">₹45,000</p>
                </div>
                <DollarSign size={24} className="text-green-500" />
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h3 className="font-semibold mb-4">Quick Actions</h3>
              <div className="space-y-3">
                <button className="w-full btn-primary flex items-center justify-center">
                  <Upload size={20} className="mr-2" />
                  Upload Documents
                </button>
                <button className="w-full btn-outline flex items-center justify-center">
                  <Eye size={20} className="mr-2" />
                  View Status
                </button>
              </div>
            </div>

            <div className="bg-white rounded-xl shadow-sm p-6">
              <h3 className="font-semibold mb-4">Recent Activities</h3>
              <div className="space-y-3">
                <div className="flex items-center justify-between py-2 border-b">
                  <div>
                    <p className="text-sm font-medium">Document approved</p>
                    <p className="text-xs text-gray-500">2 hours ago</p>
                  </div>
                  <CheckCircle size={16} className="text-green-500" />
                </div>
                <div className="flex items-center justify-between py-2 border-b">
                  <div>
                    <p className="text-sm font-medium">New invoice generated</p>
                    <p className="text-xs text-gray-500">1 day ago</p>
                  </div>
                  <DollarSign size={16} className="text-primary-500" />
                </div>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}

export default ClientDashboard