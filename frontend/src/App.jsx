import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './hooks/useAuth'

// Auth Pages
import Login from './pages/auth/Login'
import Register from './pages/auth/Register'
import ForgotPassword from './pages/auth/ForgotPassword'
import ResetPassword from './pages/auth/ResetPassword'

// CA Pages
import Dashboard from './pages/ca/Dashboard'
import Clients from './pages/ca/Clients'
import ClientDetail from './pages/ca/ClientDetail'
import Documents from './pages/ca/Documents'
import FeeStructure from './pages/ca/FeeStructure'
import Invoices from './pages/ca/Invoices'
import Reports from './pages/ca/Reports'
import Settings from './pages/ca/Settings'
import CreateClient from './pages/ca/CreateClient'
import ClientDocuments from './pages/ca/ClientDocuments'
import ClientsAdd from './pages/ca/ClientsAdd'


// Client Pages
import ClientDashboard from './pages/client/ClientDashboard'
import UploadDocuments from './pages/client/UploadDocuments'
import ViewInvoices from './pages/client/ViewInvoices'
import StatusTracker from './pages/client/StatusTracker'


// Super Admin Pages
import SuperAdminDashboard from './pages/Superadmin/Dashboard'
import CAManagement from './pages/Superadmin/CAManagmemt'
import AuditLogs from './pages/Superadmin/AuditLogs'
import SystemSettings from './pages/Superadmin/SystemSettings'
import CreateCA from './pages/Superadmin/CreateCA'

// Test component
import TestTailwind from './components/TestTailwind'

const PrivateRoute = ({ children, roles }) => {
  const { isAuthenticated, user, isLoading } = useAuth()
  
  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-[#1B2A4A] mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  
  if (roles && !roles.includes(user?.role)) {
    return <Navigate to="/" replace />
  }
  
  return children
}

function App() {
  return (
    <Routes>
      {/* Public Routes */}
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      <Route path="/reset-password/:token" element={<ResetPassword />} />
      <Route path="/test" element={<TestTailwind />} />
      
      {/* Super Admin Routes */}
      <Route path="/super-admin/dashboard" element={
        <PrivateRoute roles={['SuperAdmin']}>
          <SuperAdminDashboard />
        </PrivateRoute>
      } />
      <Route path="/super-admin/ca-management" element={
        <PrivateRoute roles={['SuperAdmin']}>
          <CAManagement />
        </PrivateRoute>
      } />
      <Route path="/super-admin/audit-logs" element={
        <PrivateRoute roles={['SuperAdmin']}>
          <AuditLogs />
        </PrivateRoute>
      } />
      <Route path="/super-admin/settings" element={
        <PrivateRoute roles={['SuperAdmin']}>
          <SystemSettings />
        </PrivateRoute>
      } />
      <Route path="/super-admin/create-ca" element={
  <PrivateRoute roles={['SuperAdmin']}>
    <CreateCA />
  </PrivateRoute>
} />
      
      {/* CA Routes */}
      <Route path="/ca/dashboard" element={
        <PrivateRoute roles={['CA', 'Admin']}>
          <Dashboard />
        </PrivateRoute>
      } />
      <Route path="/ca/clients" element={
        <PrivateRoute roles={['CA', 'Admin']}>
          <Clients />
        </PrivateRoute>
      } />
      <Route path="/ca/clients/:id" element={
        <PrivateRoute roles={['CA', 'Admin']}>
          <ClientDetail />
        </PrivateRoute>
      } />
      <Route path="/ca/documents" element={
        <PrivateRoute roles={['CA', 'Admin']}>
          <Documents />
        </PrivateRoute>
      } />
      <Route path="/ca/fees" element={
        <PrivateRoute roles={['CA', 'Admin']}>
          <FeeStructure />
        </PrivateRoute>
      } />
      <Route path="/ca/invoices" element={
        <PrivateRoute roles={['CA', 'Admin']}>
          <Invoices />
        </PrivateRoute>
      } />
      <Route path="/ca/reports" element={
        <PrivateRoute roles={['CA', 'Admin']}>
          <Reports />
        </PrivateRoute>
      } />
      <Route path="/ca/settings" element={
        <PrivateRoute roles={['CA', 'Admin']}>
          <Settings />
        </PrivateRoute>
      } />
      <Route path="/ca/clients/add" element={
  <PrivateRoute roles={['CA', 'Admin']}>
    <CreateClient />
  </PrivateRoute>
} />
<Route path="/ca/clients/:id/documents" element={
  <PrivateRoute roles={['CA', 'Admin']}>
    <ClientDocuments />
  </PrivateRoute>
} />
<Route path="/ca/clients/add" element={
  <PrivateRoute roles={['CA', 'Admin']}>
    <ClientsAdd />
  </PrivateRoute>
} />
      
      
      {/* Client Routes */}
      <Route path="/client/dashboard" element={
        <PrivateRoute roles={['Client']}>
          <ClientDashboard />
        </PrivateRoute>
      } />
      <Route path="/client/documents" element={
        <PrivateRoute roles={['Client']}>
          <UploadDocuments />
        </PrivateRoute>
      } />
      <Route path="/client/invoices" element={
        <PrivateRoute roles={['Client']}>
          <ViewInvoices />
        </PrivateRoute>
      } />
      <Route path="/client/status" element={
        <PrivateRoute roles={['Client']}>
          <StatusTracker />
        </PrivateRoute>
      } />
      
      {/* Default */}
      <Route path="/" element={<Navigate to="/login" replace />} />
    </Routes>
  )
}

export default App