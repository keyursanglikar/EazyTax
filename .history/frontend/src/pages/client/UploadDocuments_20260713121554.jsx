import React, { useState } from 'react'
import Sidebar from '../../components/common/Layout/Sidebar'
import Topbar from '../../components/common/Layout/Topbar'
import { Upload, File, X, CheckCircle } from 'lucide-react'

const UploadDocuments = () => {
  const [files, setFiles] = useState([])
  const [isDragging, setIsDragging] = useState(false)

  const handleDrop = (e) => {
    e.preventDefault()
    setIsDragging(false)
    const droppedFiles = Array.from(e.dataTransfer.files)
    setFiles([...files, ...droppedFiles])
  }

  const removeFile = (index) => {
    setFiles(files.filter((_, i) => i !== index))
  }

  return (
    <div className="flex h-screen bg-background">
      <Sidebar />
      <div className="flex-1 ml-64">
        <Topbar />
        <main className="p-6">
          <h1 className="text-2xl font-bold mb-6">Upload Documents</h1>

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2">
              <div 
                className={`border-2 border-dashed rounded-xl p-12 text-center transition-colors ${
                  isDragging ? 'border-primary-500 bg-primary-50' : 'border-gray-300'
                }`}
                onDragOver={(e) => { e.preventDefault(); setIsDragging(true) }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={handleDrop}
              >
                <Upload className="mx-auto text-gray-400 mb-4" size={48} />
                <p className="text-gray-600 mb-2">Drag and drop your documents here</p>
                <p className="text-sm text-gray-400 mb-4">or</p>
                <button className="btn-primary">Browse Files</button>
                <p className="text-xs text-gray-400 mt-4">
                  Supported formats: PDF, JPG, PNG, ZIP (Max 100MB)
                </p>
              </div>

              {files.length > 0 && (
                <div className="mt-6">
                  <h3 className="font-semibold mb-3">Uploaded Files ({files.length})</h3>
                  <div className="space-y-2">
                    {files.map((file, index) => (
                      <div key={index} className="flex items-center justify-between bg-white p-3 rounded-lg shadow-sm">
                        <div className="flex items-center space-x-3">
                          <File size={20} className="text-primary-500" />
                          <div>
                            <p className="text-sm font-medium">{file.name}</p>
                            <p className="text-xs text-gray-500">
                              {(file.size / 1024 / 1024).toFixed(2)} MB
                            </p>
                          </div>
                        </div>
                        <button 
                          onClick={() => removeFile(index)}
                          className="text-red-500 hover:text-red-600"
                        >
                          <X size={20} />
                        </button>
                      </div>
                    ))}
                  </div>
                  <button className="btn-primary mt-4 w-full">Upload All Files</button>
                </div>
              )}
            </div>

            <div>
              <div className="bg-white rounded-xl shadow-sm p-6">
                <h3 className="font-semibold mb-4">Required Documents</h3>
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm">PAN Card</span>
                    <CheckCircle size={16} className="text-green-500" />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Aadhaar Card</span>
                    <CheckCircle size={16} className="text-green-500" />
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Bank Statements</span>
                    <span className="text-xs text-yellow-600">Pending</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm">Form 16</span>
                    <span className="text-xs text-yellow-600">Pending</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  )
}

export default UploadDocuments