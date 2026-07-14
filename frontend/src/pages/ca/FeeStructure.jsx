import React from 'react'
import Sidebar from '../../components/common/Layout/Sidebar'
import Topbar from '../../components/common/Layout/Topbar'
import { Plus, Edit, Trash2, DollarSign } from 'lucide-react'

const FeeStructure = () => {
  const categories = [
    { id: 1, name: 'Income Tax Return', code: 'ITR', fees: 1500, gst: 18 },
    { id: 2, name: 'GST Return', code: 'GST', fees: 1200, gst: 18 },
    { id: 3, name: 'Company Registration', code: 'COMPANY', fees: 5000, gst: 18 },
    { id: 4, name: 'Trademark Registration', code: 'TRADEMARK', fees: 4500, gst: 18 },
  ]

  return (
    <div className="flex h-screen bg-background">
      <Sidebar />
      <div className="flex-1 ml-64">
        <Topbar />
        <main className="p-6">
          <div className="flex items-center justify-between mb-6">
            <h1 className="text-2xl font-bold">Fee Structure</h1>
            <button className="btn-primary flex items-center">
              <Plus size={20} className="mr-2" />
              Add Category
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="bg-white rounded-xl shadow-sm p-4">
              <p className="text-sm text-gray-500">Total Categories</p>
              <p className="text-2xl font-bold">8</p>
            </div>
            <div className="bg-white rounded-xl shadow-sm p-4">
              <p className="text-sm text-gray-500">Active Services</p>
              <p className="text-2xl font-bold">6</p>
            </div>
          </div>

          <div className="bg-white rounded-xl shadow-sm p-6">
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-gray-200">
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Category</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Code</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Fees (₹)</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">GST %</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Status</th>
                    <th className="text-left py-3 px-4 text-sm font-medium text-gray-600">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {categories.map((cat) => (
                    <tr key={cat.id} className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                      <td className="py-3 px-4">{cat.name}</td>
                      <td className="py-3 px-4">{cat.code}</td>
                      <td className="py-3 px-4">₹{cat.fees}</td>
                      <td className="py-3 px-4">{cat.gst}%</td>
                      <td className="py-3 px-4">
                        <span className="px-2 py-1 bg-green-100 text-green-700 rounded-full text-xs font-medium">
                          Active
                        </span>
                      </td>
                      <td className="py-3 px-4 space-x-2">
                        <button className="text-blue-500 hover:text-blue-600">
                          <Edit size={18} />
                        </button>
                        <button className="text-red-500 hover:text-red-600">
                          <Trash2 size={18} />
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}

export default FeeStructure