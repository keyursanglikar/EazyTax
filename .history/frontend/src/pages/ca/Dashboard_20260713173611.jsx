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