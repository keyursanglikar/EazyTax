import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import DashboardLayout from '../../components/common/Layout/DashboardLayout'
import { 
  User, 
  Mail, 
  Phone, 
  Building2, 
  MapPin, 
  CreditCard, 
  FileText, 
  Briefcase,
  Calendar,
  Save,
  X,
  Loader2,
  Upload,
  CheckCircle,
  AlertCircle,
  Users,
  DollarSign,
  FileCheck,
  Plus,
  Trash2
} from 'lucide-react'
import axios from 'axios'
import safeToast from '../../utils/toast'

const CreateClient = () => {
  const navigate = useNavigate()
  const [isLoading, setIsLoading] = useState(false)
  const [financialYears, setFinancialYears] = useState([])
  const [documentTypes, setDocumentTypes] = useState([
    '