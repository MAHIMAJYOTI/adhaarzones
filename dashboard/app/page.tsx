'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select'
import {
  BarChart3, TrendingUp, MapPin, AlertTriangle,
  Users, Activity, Target, Zap, Clock, Calendar,
  ArrowUp, ArrowDown, Minus, TrendingDown, Gauge, Award, AlertCircle
} from 'lucide-react'
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  AreaChart,
  Area,
  ComposedChart
} from 'recharts'
import { formatNumber } from './utils'

interface DistrictData {
  state: string
  district: string
  district_stress_ratio: string | number
  stress_category: string
  [key: string]: any
}

interface StateData {
  state: string
  state_stress_ratio?: number
  avg_stress?: number
  high_stress_districts?: number
  high_stress_count?: number
  district?: number
  [key: string]: any
}

interface ExecutiveSummary {
  total_districts_analyzed?: number
  total_states?: number
  high_stress_districts?: number
  moderate_stress_districts?: number
  low_stress_districts?: number
  avg_stress_ratio?: number
  [key: string]: any
}

interface AnomalyData {
  insight_type: string
  count: number
  description: string
  action?: string
}

const COLORS = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe']

export default function Dashboard() {
  const [districtData, setDistrictData] = useState<DistrictData[]>([])
  const [stateData, setStateData] = useState<StateData[]>([])
  const [executiveSummary, setExecutiveSummary] = useState<ExecutiveSummary>({})
  const [anomalies, setAnomalies] = useState<AnomalyData[]>([])
  const [dayOfWeekData, setDayOfWeekData] = useState<any[]>([])
  const [monthlyData, setMonthlyData] = useState<any[]>([])
  const [bestDistricts, setBestDistricts] = useState<DistrictData[]>([])
  const [worstDistricts, setWorstDistricts] = useState<DistrictData[]>([])
  const [riskData, setRiskData] = useState<any[]>([])
  const [persistenceData, setPersistenceData] = useState<any[]>([])
  const [trendData, setTrendData] = useState<any[]>([])
  const [efficiencyData, setEfficiencyData] = useState<any[]>([])
  const [qualityData, setQualityData] = useState<any[]>([])
  const [predictiveData, setPredictiveData] = useState<any[]>([])
  const [updateBreakdown, setUpdateBreakdown] = useState<any[]>([])
  const [geographicClustering, setGeographicClustering] = useState<any[]>([])
  const [policyRecommendations, setPolicyRecommendations] = useState<any[]>([])
  const [selectedState, setSelectedState] = useState<string>('all')
  const [selectedStressLevel, setSelectedStressLevel] = useState<string>('all')
  
  // Handle state selection change - prevent invalid states
  const handleStateChange = (value: string) => {
    if (value === '100000') {
      setSelectedState('all')
      return
    }
    setSelectedState(value)
  }
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadAllData()
  }, [])

  const loadAllData = async () => {
    try {
      // Load district data
      const districtResponse = await fetch('/data/district_stress_statistics.csv')
      if (!districtResponse.ok) {
        console.error('Failed to load district data:', districtResponse.status)
        return
      }
      const districtText = await districtResponse.text()
      const districts = parseCSV(districtText)
      console.log('Loaded districts:', districts.length, districts.slice(0, 3))
      setDistrictData(districts)

      // Load state data
      try {
        const stateResponse = await fetch('/data/state_level_insights.csv')
        if (stateResponse.ok) {
          const stateText = await stateResponse.text()
          const states = parseCSV(stateText)
          console.log('Loaded states:', states.length, states.slice(0, 3))
          setStateData(states)
        } else {
          throw new Error('State data not found')
        }
      } catch (e) {
        console.warn('State data load failed, generating from districts:', e)
        // Generate from districts
        const stateMap = new Map()
        districts.forEach((d: DistrictData) => {
          const state = String(d.state || '')
          if (!state || state === '100000') return
          if (!stateMap.has(state)) {
            stateMap.set(state, { state: state, districts: [], totalStress: 0, count: 0 })
          }
          const stateInfo = stateMap.get(state)
          stateInfo.districts.push(d)
          const stress = Number(d.district_stress_ratio || d.service_stress_ratio || 0)
          stateInfo.totalStress += stress
          stateInfo.count++
        })
        const states = Array.from(stateMap.values()).map(s => ({
          state: s.state,
          state_stress_ratio: s.totalStress / s.count,
          avg_stress: s.totalStress / s.count,
          high_stress_count: s.districts.filter((d: DistrictData) => d.stress_category === 'High Stress').length
        }))
        console.log('Generated states from districts:', states.length)
        setStateData(states)
      }

      // Load all other data files
      const dataFiles = [
        { key: 'executive', file: 'executive_summary.csv', setter: (data: any) => setExecutiveSummary(data[0] || {}) },
        { key: 'anomalies', file: 'anomalies_and_patterns.csv', setter: setAnomalies },
        { key: 'dayOfWeek', file: 'day_of_week_patterns.csv', setter: setDayOfWeekData },
        { key: 'monthly', file: 'monthly_patterns.csv', setter: setMonthlyData },
        { key: 'best', file: 'best_performing_districts.csv', setter: setBestDistricts },
        { key: 'worst', file: 'worst_performing_districts.csv', setter: setWorstDistricts },
        { key: 'risk', file: 'district_risk_assessment.csv', setter: setRiskData },
        { key: 'persistence', file: 'stress_persistence.csv', setter: setPersistenceData },
        { key: 'trend', file: 'stress_trend_change.csv', setter: setTrendData },
        { key: 'efficiency', file: 'district_efficiency_metrics.csv', setter: setEfficiencyData },
        { key: 'quality', file: 'service_quality_indicators.csv', setter: setQualityData },
        { key: 'predictive', file: 'predictive_indicators.csv', setter: setPredictiveData },
        { key: 'updateBreakdown', file: 'update_type_breakdown.csv', setter: setUpdateBreakdown },
        { key: 'clustering', file: 'geographic_clustering.csv', setter: setGeographicClustering },
        { key: 'policy', file: 'policy_action_recommendations.csv', setter: setPolicyRecommendations },
      ]

      for (const { file, setter } of dataFiles) {
        try {
          const response = await fetch(`/data/${file}`)
          if (!response.ok) {
            console.warn(`Failed to load ${file}: ${response.status}`)
            continue
          }
          const text = await response.text()
          const data = parseCSV(text)
          if (file === 'executive_summary.csv') {
            console.log('Executive summary:', data[0])
            setExecutiveSummary(data[0] || {})
          } else {
            console.log(`Loaded ${file}:`, data.length, 'rows')
            setter(data)
          }
        } catch (e) {
          console.warn(`Could not load ${file}:`, e)
        }
      }

    } catch (error) {
      console.error('Error loading data:', error)
    } finally {
      setLoading(false)
    }
  }

  const parseCSV = (text: string): any[] => {
    if (!text || text.trim().length === 0) return []
    const lines = text.trim().split('\n').filter(line => line.trim().length > 0)
    if (lines.length < 2) return []
    
    // Parse headers
    const headers = lines[0].split(',').map(h => h.trim())
    
    // Parse data rows - handle quoted fields
    return lines.slice(1).map((line, idx) => {
      const values: string[] = []
      let current = ''
      let inQuotes = false
      
      for (let i = 0; i < line.length; i++) {
        const char = line[i]
        if (char === '"') {
          inQuotes = !inQuotes
        } else if (char === ',' && !inQuotes) {
          values.push(current.trim())
          current = ''
        } else {
          current += char
        }
      }
      values.push(current.trim()) // Add last value
      
      const obj: any = {}
      headers.forEach((header, i) => {
        const value = values[i] || ''
        // Try to parse as number if it looks like a number
        if (value && !isNaN(Number(value)) && value !== '') {
          obj[header] = Number(value)
        } else {
          obj[header] = value
        }
      })
      return obj
    }).filter(row => Object.keys(row).length > 0) // Filter out empty rows
  }

  const filteredDistricts = districtData.filter(d => {
    const state = String(d.state || '')
    // Filter out invalid states
    if (!state || state === '100000' || state.trim().length === 0) return false
    // If invalid state is selected, return empty
    if (selectedState === '100000') return false
    const stateMatch = selectedState === 'all' || state === selectedState
    const stressMatch = selectedStressLevel === 'all' ||
      (selectedStressLevel === 'high' && d.stress_category === 'High Stress') ||
      (selectedStressLevel === 'moderate' && d.stress_category === 'Moderate Stress') ||
      (selectedStressLevel === 'low' && d.stress_category === 'Low Stress')
    return stateMatch && stressMatch
  })


  // Debug: Log data when it changes
  useEffect(() => {
    if (districtData.length > 0) {
      console.log('District data sample:', districtData[0])
      console.log('Total districts:', districtData.length)
      console.log('First district stress:', districtData[0]?.district_stress_ratio, districtData[0]?.service_stress_ratio)
    }
    if (stateData.length > 0) {
      console.log('State data sample:', stateData[0])
      console.log('Total states:', stateData.length)
    }
  }, [districtData, stateData])

  // Calculate stats from filtered data
  const calculateAvgStress = () => {
    if (filteredDistricts.length === 0) return 0
    const sum = filteredDistricts.reduce((sum, d) => sum + (Number(d.district_stress_ratio || d.service_stress_ratio || 0) || 0), 0)
    return sum / filteredDistricts.length
  }

  // Filter risk data based on selected filters
  const filteredRiskData = riskData.filter((r: any) => {
    if (selectedState !== 'all' && String(r.state || '') !== selectedState) return false
    if (selectedStressLevel !== 'all') {
      const district = districtData.find(d => d.district === r.district && d.state === r.state)
      if (!district) return false
      const match = 
        (selectedStressLevel === 'high' && district.stress_category === 'High Stress') ||
        (selectedStressLevel === 'moderate' && district.stress_category === 'Moderate Stress') ||
        (selectedStressLevel === 'low' && district.stress_category === 'Low Stress')
      if (!match) return false
    }
    return true
  })

  // Filter trend data based on selected filters
  const filteredTrendData = trendData.filter((t: any) => {
    if (selectedState !== 'all' && String(t.state || '') !== selectedState) return false
    if (selectedStressLevel !== 'all') {
      const district = districtData.find(d => d.district === t.district && d.state === t.state)
      if (!district) return false
      const match = 
        (selectedStressLevel === 'high' && district.stress_category === 'High Stress') ||
        (selectedStressLevel === 'moderate' && district.stress_category === 'Moderate Stress') ||
        (selectedStressLevel === 'low' && district.stress_category === 'Low Stress')
      if (!match) return false
    }
    return true
  })

  // Filter persistence data based on selected filters
  const filteredPersistenceData = persistenceData.filter((p: any) => {
    if (selectedState !== 'all' && String(p.state || '') !== selectedState) return false
    if (selectedStressLevel !== 'all') {
      const district = districtData.find(d => d.district === p.district && d.state === p.state)
      if (!district) return false
      const match = 
        (selectedStressLevel === 'high' && district.stress_category === 'High Stress') ||
        (selectedStressLevel === 'moderate' && district.stress_category === 'Moderate Stress') ||
        (selectedStressLevel === 'low' && district.stress_category === 'Low Stress')
      if (!match) return false
    }
    return true
  })

  // Calculate stats from ACTUAL CSV data (not random/generated)
  // Use executive summary when available, otherwise calculate from filtered districts
  const stats = {
    // Use executive summary total if available and no filters applied, otherwise use filtered count
    totalDistricts: (selectedState === 'all' && selectedStressLevel === 'all' && executiveSummary.total_districts_analyzed) 
      ? parseInt(executiveSummary.total_districts_analyzed.toString()) 
      : filteredDistricts.length,
    // Use executive summary counts when no filters, otherwise calculate from filtered data
    highStress: (selectedState === 'all' && selectedStressLevel === 'all' && executiveSummary.high_stress_districts)
      ? parseInt(executiveSummary.high_stress_districts.toString())
      : filteredDistricts.filter(d => d.stress_category === 'High Stress').length,
    moderateStress: (selectedState === 'all' && selectedStressLevel === 'all' && executiveSummary.moderate_stress_districts)
      ? parseInt(executiveSummary.moderate_stress_districts.toString())
      : filteredDistricts.filter(d => d.stress_category === 'Moderate Stress').length,
    lowStress: (selectedState === 'all' && selectedStressLevel === 'all' && executiveSummary.low_stress_districts)
      ? parseInt(executiveSummary.low_stress_districts.toString())
      : filteredDistricts.filter(d => d.stress_category === 'Low Stress').length,
    avgStress: (selectedState === 'all' && selectedStressLevel === 'all' && executiveSummary.avg_stress_ratio)
      ? parseFloat(executiveSummary.avg_stress_ratio.toString())
      : calculateAvgStress(),
    // At risk: from risk assessment CSV or calculated from districts
    atRisk: filteredRiskData.filter((r: any) => r.risk_level === 'High Risk' || r.predictive_category === 'Rapidly Worsening').length ||
      filteredDistricts.filter(d => {
        const stress = Number(d.district_stress_ratio || d.service_stress_ratio || 0)
        return d.stress_category === 'High Stress' || stress > 100
      }).length,
    // Worsening/Improving: from trend CSV data
    worsening: (selectedState === 'all' && selectedStressLevel === 'all' && executiveSummary.worsening_districts)
      ? parseInt(executiveSummary.worsening_districts.toString())
      : filteredTrendData.filter((t: any) => t.trend_category?.includes('Worsening') || t.predictive_category === 'Worsening').length,
    improving: (selectedState === 'all' && selectedStressLevel === 'all' && executiveSummary.improving_districts)
      ? parseInt(executiveSummary.improving_districts.toString())
      : filteredTrendData.filter((t: any) => t.trend_category?.includes('Improving') || t.predictive_category === 'Improving').length,
    persistent: filteredPersistenceData.filter((p: any) => p.persistence_category === 'Persistent Stress').length
  }

  const topDistricts = [...filteredDistricts]
    .filter(d => {
      const stress = Number(d.district_stress_ratio || d.service_stress_ratio || 0)
      return stress > 0 && !isNaN(stress)
    })
    .sort((a, b) => {
      const stressA = Number(a.district_stress_ratio || a.service_stress_ratio || 0)
      const stressB = Number(b.district_stress_ratio || b.service_stress_ratio || 0)
      return stressB - stressA
    })
    .slice(0, 10)

  const stressDistribution = [
    { name: 'Low', value: stats.lowStress, color: '#10b981' },
    { name: 'Moderate', value: stats.moderateStress, color: '#f59e0b' },
    { name: 'High', value: stats.highStress, color: '#ef4444' }
  ]

  // Calculate state comparison from filtered districts
  const stateComparison = (() => {
    // Filter out invalid state selection
    if (selectedState === '100000') return []
    
    if (selectedState !== 'all') {
      // If a specific state is selected, show only that state
      const stateDistricts = filteredDistricts.filter(d => {
        const state = String(d.state || '')
        return state === selectedState && state !== '100000'
      })
      if (stateDistricts.length === 0) return []
      const avgStress = stateDistricts.reduce((sum, d) => {
        return sum + (Number(d.district_stress_ratio || d.service_stress_ratio || 0) || 0)
      }, 0) / stateDistricts.length
      return [{
        state: selectedState.substring(0, 20),
        stress: avgStress
      }]
    }
    
    // Otherwise, aggregate by state from filtered districts
    const stateMap = new Map<string, { count: number; totalStress: number }>()
    filteredDistricts.forEach(d => {
      const state = String(d.state || '')
      if (!state || state === '100000') return
      if (!stateMap.has(state)) {
        stateMap.set(state, { count: 0, totalStress: 0 })
      }
      const stateInfo = stateMap.get(state)!
      stateInfo.count++
      stateInfo.totalStress += Number(d.district_stress_ratio || d.service_stress_ratio || 0) || 0
    })
    
    return Array.from(stateMap.entries())
      .map(([state, info]) => ({
        state: state.substring(0, 20),
        stress: info.totalStress / info.count
      }))
      .filter(s => s.stress > 0)
      .sort((a, b) => b.stress - a.stress)
      .slice(0, 15)
  })()

  const states = Array.from(new Set(districtData.map(d => String(d.state || '')).filter(Boolean).filter(s => s !== '100000'))).sort()

  // Get actual insights from anomalies
  const keyInsights = anomalies.length > 0 ? anomalies.map(a => ({
    title: a.insight_type,
    description: a.description,
    action: a.action || '',
    count: a.count
  })) : []

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen gradient-bg">
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          className="flex flex-col items-center gap-4"
        >
          <div className="animate-spin rounded-full h-16 w-16 border-4 border-primary border-t-transparent"></div>
          <p className="text-white/70 text-sm">Loading dashboard data...</p>
        </motion.div>
      </div>
    )
  }

  return (
    <div className="min-h-screen gradient-bg text-foreground overflow-x-hidden">
      {/* Header */}
      <motion.header
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.5 }}
        className="sticky top-0 z-50 w-full border-b border-white/10 glass backdrop-blur-xl"
      >
        <div className="container flex h-16 items-center justify-between px-4">
          <motion.div
            className="flex items-center space-x-3"
            initial={{ x: -20, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ delay: 0.2 }}
          >
            <motion.div
              className="gradient-primary p-3 rounded-xl shadow-lg"
              whileHover={{ scale: 1.1, rotate: 5 }}
              whileTap={{ scale: 0.95 }}
            >
              <BarChart3 className="h-6 w-6 text-white" />
            </motion.div>
            <div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-purple-400 via-pink-400 to-blue-400 bg-clip-text text-transparent neon-text">
                UIDAI Stress Zone Dashboard
              </h1>
              <p className="text-xs text-white/60">Real-time Analysis & Insights</p>
            </div>
          </motion.div>
        </div>
      </motion.header>

      <div className="container mx-auto px-4 py-8 space-y-6">
        {/* Stats Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 xl:grid-cols-8"
        >
          <StatCard
            title="Total Districts"
            value={formatNumber(stats.totalDistricts)}
            icon={<Users className="h-5 w-5" />}
            gradient="gradient-primary"
          />
          <StatCard
            title="High Stress"
            value={formatNumber(stats.highStress)}
            icon={<AlertTriangle className="h-5 w-5" />}
            gradient="gradient-secondary"
          />
          <StatCard
            title="Moderate"
            value={formatNumber(stats.moderateStress)}
            icon={<Activity className="h-5 w-5" />}
            gradient="from-yellow-500 to-orange-500"
          />
          <StatCard
            title="Low Stress"
            value={formatNumber(stats.lowStress)}
            icon={<Target className="h-5 w-5" />}
            gradient="gradient-success"
          />
          <StatCard
            title="Avg Ratio"
            value={typeof stats.avgStress === 'number' ? stats.avgStress.toFixed(2) : '0.00'}
            icon={<Gauge className="h-5 w-5" />}
            gradient="from-blue-500 to-cyan-500"
          />
          <StatCard
            title="At Risk"
            value={formatNumber(stats.atRisk)}
            icon={<Zap className="h-5 w-5" />}
            gradient="from-orange-500 to-red-500"
          />
          <StatCard
            title="Worsening"
            value={formatNumber(stats.worsening)}
            icon={<TrendingDown className="h-5 w-5" />}
            gradient="from-red-500 to-pink-500"
          />
          <StatCard
            title="Improving"
            value={formatNumber(stats.improving)}
            icon={<TrendingUp className="h-5 w-5" />}
            gradient="from-green-500 to-emerald-500"
          />
        </motion.div>

        {/* Filters */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <Card className="glass hover-glow border-white/20">
            <CardHeader>
              <CardTitle className="text-white">Filters</CardTitle>
              <CardDescription className="text-muted-foreground">Filter districts by state and stress level</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex gap-4 flex-wrap">
                <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
                  <Select value={selectedState} onValueChange={handleStateChange}>
                    <SelectTrigger className="w-[200px] bg-secondary/50 border-white/20 text-white">
                      <SelectValue placeholder="Select State" />
                    </SelectTrigger>
                    <SelectContent className="bg-card border-white/20">
                      <SelectItem value="all">All States</SelectItem>
                      {states.filter(s => s && s !== '100000' && s.trim().length > 0).map(state => (
                        <SelectItem key={state} value={state}>{state}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </motion.div>
                <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
                  <Select value={selectedStressLevel} onValueChange={setSelectedStressLevel}>
                    <SelectTrigger className="w-[200px] bg-secondary/50 border-white/20 text-white">
                      <SelectValue placeholder="Select Stress Level" />
                    </SelectTrigger>
                    <SelectContent className="bg-card border-white/20">
                      <SelectItem value="all">All Levels</SelectItem>
                      <SelectItem value="high">High Stress</SelectItem>
                      <SelectItem value="moderate">Moderate Stress</SelectItem>
                      <SelectItem value="low">Low Stress</SelectItem>
                    </SelectContent>
                  </Select>
                </motion.div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Main Content Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList className="grid w-full grid-cols-6 glass border-white/20 p-1 h-auto">
            <TabsTrigger
              value="overview"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all text-xs sm:text-sm"
            >
              Overview
            </TabsTrigger>
            <TabsTrigger
              value="districts"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all text-xs sm:text-sm"
            >
              Districts
            </TabsTrigger>
            <TabsTrigger
              value="analysis"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all text-xs sm:text-sm"
            >
              Analysis
            </TabsTrigger>
            <TabsTrigger
              value="temporal"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all text-xs sm:text-sm"
            >
              Temporal
            </TabsTrigger>
            <TabsTrigger
              value="insights"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all text-xs sm:text-sm"
            >
              Insights
            </TabsTrigger>
            <TabsTrigger
              value="policy"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all text-xs sm:text-sm"
            >
              Policy
            </TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <motion.div
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.4 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Stress Distribution</CardTitle>
                    <CardDescription className="text-muted-foreground">Distribution of districts by stress category</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div style={{ width: '100%', height: '300px' }}>
                      <ResponsiveContainer>
                        <PieChart>
                          <Pie
                            data={stressDistribution.filter(s => s.value > 0)}
                            cx="50%"
                            cy="45%"
                            labelLine={false}
                            label={({ name, percent, value }) => {
                              // Only show label if value is significant (> 1%)
                              if (percent < 0.01) return ''
                              // Use shorter labels to prevent overlap
                              const shortName = name.length > 8 ? name.substring(0, 8) : name
                              return `${shortName}\n${(percent * 100).toFixed(0)}%`
                            }}
                            outerRadius={80}
                            innerRadius={20}
                            fill="#8884d8"
                            dataKey="value"
                            animationBegin={0}
                            animationDuration={1000}
                          >
                            {stressDistribution.filter(s => s.value > 0).map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={entry.color} stroke="#1a1a2e" strokeWidth={2} />
                            ))}
                          </Pie>
                          <Legend
                            verticalAlign="bottom"
                            height={36}
                            formatter={(value, entry) => (
                              <span style={{ color: '#fff', fontSize: '12px' }}>
                                {value}: {stressDistribution.find(s => s.name === value)?.value || 0}
                              </span>
                            )}
                            iconType="circle"
                            wrapperStyle={{ fontSize: '12px', color: '#fff' }}
                          />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>

              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.5 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Top Stressed Districts</CardTitle>
                    <CardDescription className="text-muted-foreground">Top 10 districts by stress ratio</CardDescription>
                  </CardHeader>
                  <CardContent>
                    {topDistricts.length > 0 ? (
                      <div style={{ width: '100%', height: '300px' }}>
                        <ResponsiveContainer>
                          <BarChart data={topDistricts.map(d => {
                            const stress = Number(d.district_stress_ratio || d.service_stress_ratio || 0)
                            return {
                              name: (d.district || '').substring(0, 12),
                              stress: stress
                            }
                          }).filter(d => d.stress > 0)} margin={{ top: 20, right: 30, left: 20, bottom: 80 }}>
                          <defs>
                            <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="0%" stopColor="#667eea" stopOpacity={1} />
                              <stop offset="100%" stopColor="#764ba2" stopOpacity={1} />
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                          <XAxis
                            dataKey="name"
                            angle={-45}
                            textAnchor="end"
                            height={100}
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)', fontSize: 10 }}
                          />
                          <YAxis
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                          />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                          <Bar
                            dataKey="stress"
                            fill="url(#barGradient)"
                            radius={[8, 8, 0, 0]}
                            animationBegin={0}
                            animationDuration={1000}
                            isAnimationActive={true}
                            style={{ opacity: 1 }}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                    ) : (
                      <div className="flex items-center justify-center h-[300px] text-white/60">
                        <p>No district stress data available</p>
                      </div>
                    )}
                  </CardContent>
                </Card>
              </motion.div>
            </div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.6 }}
            >
              <Card className="glass hover-glow border-white/20">
                <CardHeader>
                  <CardTitle className="text-white">State Comparison</CardTitle>
                  <CardDescription className="text-muted-foreground">Top 15 states by average stress ratio</CardDescription>
                </CardHeader>
                <CardContent>
                  {stateComparison.length > 0 ? (
                    <div style={{ width: '100%', height: '400px' }}>
                      <ResponsiveContainer>
                        <BarChart data={stateComparison} layout="vertical" margin={{ top: 20, right: 30, left: 150, bottom: 20 }}>
                          <defs>
                            <linearGradient id="stateGradient" x1="0" y1="0" x2="1" y2="0">
                              <stop offset="0%" stopColor="#764ba2" stopOpacity={1} />
                              <stop offset="100%" stopColor="#667eea" stopOpacity={1} />
                            </linearGradient>
                          </defs>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                          <XAxis
                            type="number"
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                          />
                          <YAxis
                            dataKey="state"
                            type="category"
                            width={140}
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)', fontSize: 11 }}
                          />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                          <Bar
                            dataKey="stress"
                            fill="url(#stateGradient)"
                            radius={[0, 8, 8, 0]}
                            animationBegin={0}
                            animationDuration={1000}
                            isAnimationActive={true}
                            style={{ opacity: 1 }}
                          />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  ) : (
                    <div className="flex items-center justify-center h-[400px] text-white/60">
                      <p>No state comparison data available</p>
                    </div>
                  )}
                </CardContent>
              </Card>
            </motion.div>

            {/* Best vs Worst */}
            {(() => {
              // Filter best/worst districts based on selected filters
              const filteredBest = bestDistricts.filter(d => {
                const state = String(d.state || '')
                const stateMatch = selectedState === 'all' || state === selectedState
                return stateMatch
              })
              const filteredWorst = worstDistricts.filter(d => {
                const state = String(d.state || '')
                const stateMatch = selectedState === 'all' || state === selectedState
                return stateMatch
              })
              
              return (filteredBest.length > 0 || filteredWorst.length > 0) && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.7 }}
                  className="grid gap-4 md:grid-cols-2"
                >
                  {filteredBest.length > 0 && (
                    <Card className="glass hover-glow border-white/20">
                      <CardHeader>
                        <CardTitle className="text-white flex items-center gap-2">
                          <Award className="h-5 w-5 text-green-400" />
                          Best Performing Districts
                        </CardTitle>
                        <CardDescription className="text-muted-foreground">
                          Districts with low stress and high enrolment ({filteredBest.length} shown)
                        </CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-2 max-h-[300px] overflow-y-auto">
                          {filteredBest.slice(0, 10).map((d, idx) => (
                            <motion.div
                              key={idx}
                              initial={{ opacity: 0, x: -10 }}
                              animate={{ opacity: 1, x: 0 }}
                              transition={{ delay: 0.8 + idx * 0.05 }}
                              className="flex justify-between items-center p-3 rounded-lg bg-green-500/10 border border-green-500/20 hover:bg-green-500/20 transition-colors"
                            >
                              <span className="text-sm font-medium text-white">{d.district}, {d.state}</span>
                              <span className="text-sm text-green-300 font-semibold">Low Stress</span>
                            </motion.div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  )}
                  {filteredWorst.length > 0 && (
                    <Card className="glass hover-glow border-white/20">
                      <CardHeader>
                        <CardTitle className="text-white flex items-center gap-2">
                          <AlertCircle className="h-5 w-5 text-red-400" />
                          Worst Performing Districts
                        </CardTitle>
                        <CardDescription className="text-muted-foreground">
                          Districts with highest stress ratios ({filteredWorst.length} shown)
                        </CardDescription>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-2 max-h-[300px] overflow-y-auto">
                          {filteredWorst.slice(0, 10).map((d, idx) => (
                            <motion.div
                              key={idx}
                              initial={{ opacity: 0, x: 10 }}
                              animate={{ opacity: 1, x: 0 }}
                              transition={{ delay: 0.8 + idx * 0.05 }}
                              className="flex justify-between items-center p-3 rounded-lg bg-red-500/10 border border-red-500/20 hover:bg-red-500/20 transition-colors"
                            >
                              <span className="text-sm font-medium text-white">{d.district}, {d.state}</span>
                              <span className="text-sm text-red-300 font-semibold">
                                {Number(d.service_stress_ratio || d.district_stress_ratio || '0').toFixed(1)}
                              </span>
                            </motion.div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  )}
                </motion.div>
              )
            })()}
          </TabsContent>

          <TabsContent value="districts" className="space-y-4">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <Card className="glass hover-glow border-white/20">
                <CardHeader>
                  <CardTitle className="text-white">District Stress Statistics</CardTitle>
                  <CardDescription className="text-muted-foreground">Detailed view of all districts ({filteredDistricts.length} shown)</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="rounded-md border border-white/20 overflow-hidden">
                    <div className="max-h-[600px] overflow-auto">
                      <table className="w-full">
                        <thead className="sticky top-0 bg-secondary/90 backdrop-blur-sm z-10">
                          <tr>
                            <th className="px-4 py-3 text-left text-sm font-semibold text-white">State</th>
                            <th className="px-4 py-3 text-left text-sm font-semibold text-white">District</th>
                            <th className="px-4 py-3 text-left text-sm font-semibold text-white">Stress Ratio</th>
                            <th className="px-4 py-3 text-left text-sm font-semibold text-white">Category</th>
                          </tr>
                        </thead>
                        <tbody>
                          {filteredDistricts
                            .sort((a, b) => Number(b.district_stress_ratio) - Number(a.district_stress_ratio))
                            .slice(0, 100)
                            .map((district, idx) => (
                              <motion.tr
                                key={`${district.state}-${district.district}-${idx}`}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ delay: idx * 0.01 }}
                                className="border-b border-white/10 hover:bg-white/5 transition-colors"
                              >
                                <td className="px-4 py-3 text-sm text-white/90">{district.state}</td>
                                <td className="px-4 py-3 text-sm font-medium text-white">{district.district}</td>
                                <td className="px-4 py-3 text-sm text-white/80">{Number(district.district_stress_ratio).toFixed(2)}</td>
                                <td className="px-4 py-3 text-sm">
                                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                                    district.stress_category === 'High Stress' ? 'bg-red-500/20 text-red-300 border border-red-500/30' :
                                    district.stress_category === 'Moderate Stress' ? 'bg-yellow-500/20 text-yellow-300 border border-yellow-500/30' :
                                    'bg-green-500/20 text-green-300 border border-green-500/30'
                                  }`}>
                                    {district.stress_category}
                                  </span>
                                </td>
                              </motion.tr>
                            ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          </TabsContent>

          <TabsContent value="analysis" className="space-y-4">
            {/* Risk Assessment */}
            {filteredRiskData.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">District Risk Assessment</CardTitle>
                    <CardDescription className="text-muted-foreground">
                      Multi-factor risk scores combining stress, persistence, and trends ({filteredRiskData.length} shown)
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="rounded-md border border-white/20 overflow-hidden">
                      <div className="max-h-[400px] overflow-auto">
                        <table className="w-full">
                          <thead className="sticky top-0 bg-secondary/90 backdrop-blur-sm z-10">
                            <tr>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">State</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">District</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">Risk Score</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">Risk Level</th>
                            </tr>
                          </thead>
                          <tbody>
                            {filteredRiskData
                              .sort((a, b) => Number(b.risk_score || 0) - Number(a.risk_score || 0))
                              .slice(0, 30)
                              .map((r, idx) => (
                                <tr key={idx} className="border-b border-white/10 hover:bg-white/5">
                                  <td className="px-4 py-3 text-sm text-white/90">{r.state}</td>
                                  <td className="px-4 py-3 text-sm text-white">{r.district}</td>
                                  <td className="px-4 py-3 text-sm text-white/80">{Number(r.risk_score || 0).toFixed(1)}</td>
                                  <td className="px-4 py-3 text-sm">
                                    <span className={`px-2 py-1 rounded-full text-xs ${
                                      r.risk_level === 'High Risk' ? 'bg-red-500/20 text-red-300' :
                                      r.risk_level === 'Medium Risk' ? 'bg-yellow-500/20 text-yellow-300' :
                                      'bg-green-500/20 text-green-300'
                                    }`}>
                                      {r.risk_level}
                                    </span>
                                  </td>
                                </tr>
                              ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {/* Efficiency Metrics */}
            {efficiencyData.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
                className="grid gap-4 md:grid-cols-2"
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Top Efficient Districts</CardTitle>
                    <CardDescription className="text-muted-foreground">Districts with highest efficiency scores</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div style={{ width: '100%', height: '300px' }}>
                      <ResponsiveContainer>
                        <BarChart data={efficiencyData
                          .sort((a, b) => Number(b.efficiency_score || 0) - Number(a.efficiency_score || 0))
                          .slice(0, 10)
                          .map(d => ({
                            name: d.district?.substring(0, 15) || 'Unknown',
                            efficiency: Number(d.efficiency_score || 0)
                          }))} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                          <XAxis
                            dataKey="name"
                            angle={-45}
                            textAnchor="end"
                            height={80}
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)', fontSize: 9 }}
                          />
                          <YAxis stroke="rgba(255, 255, 255, 0.7)" tick={{ fill: 'rgba(255, 255, 255, 0.7)' }} />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                          <Bar dataKey="efficiency" fill="#4facfe" radius={[8, 8, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>

                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Capacity Distribution</CardTitle>
                    <CardDescription className="text-muted-foreground">Districts by capacity category</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div style={{ width: '100%', height: '300px' }}>
                      <ResponsiveContainer>
                        <PieChart>
                          <Pie
                            data={(() => {
                              const capacityCounts: any = {}
                              efficiencyData.forEach((d: any) => {
                                const cat = d.capacity_category || 'Unknown'
                                capacityCounts[cat] = (capacityCounts[cat] || 0) + 1
                              })
                              return Object.entries(capacityCounts).map(([name, value]) => ({
                                name,
                                value,
                                color: name.includes('High') ? '#10b981' : name.includes('Medium') ? '#f59e0b' : '#667eea'
                              }))
                            })()}
                            cx="50%"
                            cy="50%"
                            labelLine={false}
                            label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                            outerRadius={100}
                            dataKey="value"
                          >
                            {(() => {
                              const capacityCounts: any = {}
                              efficiencyData.forEach((d: any) => {
                                const cat = d.capacity_category || 'Unknown'
                                capacityCounts[cat] = (capacityCounts[cat] || 0) + 1
                              })
                              return Object.entries(capacityCounts).map(([name, value], idx) => ({
                                name,
                                value,
                                color: name.includes('High') ? '#10b981' : name.includes('Medium') ? '#f59e0b' : '#667eea'
                              }))
                            })().map((entry, index) => (
                              <Cell key={`cell-${index}`} fill={entry.color} />
                            ))}
                          </Pie>
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {/* Service Quality */}
            {qualityData.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.4 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Service Quality Indicators</CardTitle>
                    <CardDescription className="text-muted-foreground">Quality distribution across districts</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div style={{ width: '100%', height: '300px' }}>
                      <ResponsiveContainer>
                        <BarChart data={(() => {
                          const qualityCounts: any = {}
                          qualityData.forEach((d: any) => {
                            const cat = d.quality_category || 'Unknown'
                            qualityCounts[cat] = (qualityCounts[cat] || 0) + 1
                          })
                          return Object.entries(qualityCounts).map(([name, value]) => ({
                            name,
                            value,
                            color: name === 'Excellent' ? '#10b981' : name === 'Good' ? '#4facfe' : name === 'Fair' ? '#f59e0b' : '#ef4444'
                          }))
                        })()} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                          <XAxis
                            dataKey="name"
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                          />
                          <YAxis stroke="rgba(255, 255, 255, 0.7)" tick={{ fill: 'rgba(255, 255, 255, 0.7)' }} />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                          <Bar dataKey="value" fill="#667eea" radius={[8, 8, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}
          </TabsContent>

          <TabsContent value="temporal" className="space-y-4">
            {dayOfWeekData.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Day of Week Patterns</CardTitle>
                    <CardDescription className="text-muted-foreground">Enrolment and update patterns by day of week</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div style={{ width: '100%', height: '350px' }}>
                      <ResponsiveContainer>
                        <ComposedChart data={dayOfWeekData.map(d => ({
                          day: d.day_of_week,
                          enrolments: Number(d.total_enrolments || '0'),
                          updates: Number(d.total_updates || '0'),
                          stress: Number(d.dow_stress_ratio || '0')
                        }))} margin={{ top: 20, right: 30, left: 20, bottom: 20 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                          <XAxis
                            dataKey="day"
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                          />
                          <YAxis
                            yAxisId="left"
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                          />
                          <YAxis
                            yAxisId="right"
                            orientation="right"
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                          />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                          <Legend wrapperStyle={{ color: 'rgba(255, 255, 255, 0.8)' }} />
                          <Bar yAxisId="left" dataKey="enrolments" fill="#667eea" name="Enrolments" radius={[8, 8, 0, 0]} />
                          <Bar yAxisId="left" dataKey="updates" fill="#f5576c" name="Updates" radius={[8, 8, 0, 0]} />
                          <Line yAxisId="right" type="monotone" dataKey="stress" stroke="#764ba2" strokeWidth={2} name="Stress Ratio" />
                        </ComposedChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}
            {monthlyData.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Monthly Patterns</CardTitle>
                    <CardDescription className="text-muted-foreground">Enrolment and update patterns by month</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div style={{ width: '100%', height: '350px' }}>
                      <ResponsiveContainer>
                        <LineChart data={monthlyData.map(d => ({
                          month: d.month_name,
                          stress: Number(d.monthly_stress_ratio || '0'),
                          enrolments: Number(d.total_enrolments || '0'),
                          updates: Number(d.total_updates || '0')
                        }))} margin={{ top: 20, right: 30, left: 20, bottom: 100 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                          <XAxis
                            dataKey="month"
                            angle={-45}
                            textAnchor="end"
                            height={100}
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)', fontSize: 10 }}
                          />
                          <YAxis
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                          />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                          <Legend wrapperStyle={{ color: 'rgba(255, 255, 255, 0.8)' }} />
                          <Line
                            type="monotone"
                            dataKey="stress"
                            stroke="#764ba2"
                            strokeWidth={3}
                            dot={{ fill: '#764ba2', r: 4 }}
                            activeDot={{ r: 6 }}
                            name="Stress Ratio"
                            animationBegin={0}
                            animationDuration={1000}
                          />
                          <Line
                            type="monotone"
                            dataKey="enrolments"
                            stroke="#667eea"
                            strokeWidth={2}
                            dot={{ fill: '#667eea', r: 3 }}
                            name="Enrolments"
                          />
                          <Line
                            type="monotone"
                            dataKey="updates"
                            stroke="#f5576c"
                            strokeWidth={2}
                            dot={{ fill: '#f5576c', r: 3 }}
                            name="Updates"
                          />
                        </LineChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {/* Trend Analysis */}
            {filteredTrendData.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.4 }}
                className="grid gap-4 md:grid-cols-2"
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Worsening Districts</CardTitle>
                    <CardDescription className="text-muted-foreground">
                      Districts with increasing stress trends ({filteredTrendData.filter((t: any) => t.trend_category?.includes('Worsening') || t.predictive_category === 'Worsening').length} shown)
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2 max-h-[300px] overflow-y-auto">
                      {filteredTrendData
                        .filter((t: any) => t.trend_category?.includes('Worsening') || t.predictive_category === 'Worsening')
                        .sort((a, b) => Number(b.stress_change_pct || 0) - Number(a.stress_change_pct || 0))
                        .slice(0, 15)
                        .map((t, idx) => (
                          <div key={idx} className="flex justify-between items-center p-2 rounded-lg bg-red-500/10 border border-red-500/20">
                            <span className="text-sm text-white">{t.district}, {t.state}</span>
                            <span className="text-sm text-red-300 font-semibold">
                              +{Number(t.stress_change_pct || 0).toFixed(1)}%
                            </span>
                          </div>
                        ))}
                    </div>
                  </CardContent>
                </Card>

                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Improving Districts</CardTitle>
                    <CardDescription className="text-muted-foreground">
                      Districts with decreasing stress trends ({filteredTrendData.filter((t: any) => t.trend_category?.includes('Improving') || t.predictive_category === 'Improving').length} shown)
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2 max-h-[300px] overflow-y-auto">
                      {filteredTrendData
                        .filter((t: any) => t.trend_category?.includes('Improving') || t.predictive_category === 'Improving')
                        .sort((a, b) => Number(a.stress_change_pct || 0) - Number(b.stress_change_pct || 0))
                        .slice(0, 15)
                        .map((t, idx) => (
                          <div key={idx} className="flex justify-between items-center p-2 rounded-lg bg-green-500/10 border border-green-500/20">
                            <span className="text-sm text-white">{t.district}, {t.state}</span>
                            <span className="text-sm text-green-300 font-semibold">
                              {Number(t.stress_change_pct || 0).toFixed(1)}%
                            </span>
                          </div>
                        ))}
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}
          </TabsContent>

          <TabsContent value="insights" className="space-y-4">
            {/* Anomalies */}
            {anomalies.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Anomalies and Patterns Detected</CardTitle>
                    <CardDescription className="text-muted-foreground">Statistical anomalies requiring investigation</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid gap-4 md:grid-cols-2">
                      {anomalies.map((anomaly, idx) => (
                        <motion.div
                          key={idx}
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: 0.3 + idx * 0.1 }}
                          className="p-4 rounded-lg bg-yellow-500/10 border border-yellow-500/20"
                        >
                          <h4 className="font-semibold text-white mb-2 flex items-center gap-2">
                            <AlertCircle className="h-4 w-4 text-yellow-400" />
                            {anomaly.insight_type}
                          </h4>
                          <p className="text-sm text-white/80 mb-2">{anomaly.description}</p>
                          <div className="flex justify-between items-center">
                            <span className="text-xs text-yellow-300 font-semibold">Count: {formatNumber(Number(anomaly.count) || 0)}</span>
                            {anomaly.action && (
                              <span className="text-xs text-primary">{anomaly.action}</span>
                            )}
                          </div>
                        </motion.div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {/* Key Insights */}
            <div className="grid gap-4 md:grid-cols-2">
              <motion.div
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.3 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Key Insights</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="space-y-2 p-3 rounded-lg bg-purple-500/10 border border-purple-500/20">
                      <h4 className="font-semibold flex items-center gap-2 text-white">
                        <MapPin className="h-4 w-4 text-purple-400" />
                        Geographic Clustering
                      </h4>
                      <p className="text-sm text-white/80">
                        Stress zones show geographic clustering, suggesting state-level coordination may be more effective.
                      </p>
                    </div>
                    <div className="space-y-2 p-3 rounded-lg bg-blue-500/10 border border-blue-500/20">
                      <h4 className="font-semibold flex items-center gap-2 text-white">
                        <TrendingUp className="h-4 w-4 text-blue-400" />
                        Temporal Patterns
                      </h4>
                      <p className="text-sm text-white/80">
                        Analysis reveals day-of-week and monthly patterns enabling better resource planning and scheduling.
                      </p>
                    </div>
                    <div className="space-y-2 p-3 rounded-lg bg-green-500/10 border border-green-500/20">
                      <h4 className="font-semibold flex items-center gap-2 text-white">
                        <Zap className="h-4 w-4 text-green-400" />
                        Predictive Capability
                      </h4>
                      <p className="text-sm text-white/80">
                        Trend analysis identifies districts at risk, enabling proactive intervention before issues escalate.
                      </p>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>

              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.4 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Recommendations</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.5 }}
                      className="space-y-2 p-3 rounded-lg bg-red-500/10 border border-red-500/20"
                    >
                      <h4 className="font-semibold text-white">High Priority Districts</h4>
                      <p className="text-sm text-white/80">
                        {stats.highStress} districts require immediate attention with mobile units and biometric audits.
                      </p>
                    </motion.div>
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.6 }}
                      className="space-y-2 p-3 rounded-lg bg-blue-500/10 border border-blue-500/20"
                    >
                      <h4 className="font-semibold text-white">State-Level Coordination</h4>
                      <p className="text-sm text-white/80">
                        States with multiple high-stress districts should coordinate regional interventions.
                      </p>
                    </motion.div>
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.7 }}
                      className="space-y-2 p-3 rounded-lg bg-green-500/10 border border-green-500/20"
                    >
                      <h4 className="font-semibold text-white">Best Practice Sharing</h4>
                      <p className="text-sm text-white/80">
                        Low-stress districts can share best practices with high-stress districts.
                      </p>
                    </motion.div>
                  </CardContent>
                </Card>
              </motion.div>
            </div>

            {/* Predictive Indicators */}
            {predictiveData.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.5 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Predictive Indicators</CardTitle>
                    <CardDescription className="text-muted-foreground">Districts at risk of developing stress</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="grid gap-4 md:grid-cols-3">
                      <div className="p-4 rounded-lg bg-red-500/10 border border-red-500/20">
                        <h4 className="font-semibold text-white mb-2">Rapidly Worsening</h4>
                        <p className="text-3xl font-bold text-red-300">
                          {predictiveData.filter((p: any) => p.predictive_category === 'Rapidly Worsening').length}
                        </p>
                        <p className="text-xs text-white/60 mt-1">Districts</p>
                      </div>
                      <div className="p-4 rounded-lg bg-yellow-500/10 border border-yellow-500/20">
                        <h4 className="font-semibold text-white mb-2">At Risk</h4>
                        <p className="text-3xl font-bold text-yellow-300">
                          {predictiveData.filter((p: any) => p.at_risk === 'True' || p.at_risk === true).length}
                        </p>
                        <p className="text-xs text-white/60 mt-1">Districts</p>
                      </div>
                      <div className="p-4 rounded-lg bg-green-500/10 border border-green-500/20">
                        <h4 className="font-semibold text-white mb-2">Improving</h4>
                        <p className="text-3xl font-bold text-green-300">
                          {predictiveData.filter((p: any) => p.predictive_category === 'Improving').length}
                        </p>
                        <p className="text-xs text-white/60 mt-1">Districts</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}
          </TabsContent>

          <TabsContent value="policy" className="space-y-4">
            {policyRecommendations.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Policy Action Recommendations</CardTitle>
                    <CardDescription className="text-muted-foreground">Actionable recommendations by priority</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="rounded-md border border-white/20 overflow-hidden">
                      <div className="max-h-[500px] overflow-auto">
                        <table className="w-full">
                          <thead className="sticky top-0 bg-secondary/90 backdrop-blur-sm z-10">
                            <tr>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">State</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">District</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">Recommended Action</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">Priority</th>
                              <th className="px-4 py-3 text-left text-sm font-semibold text-white">Timeline</th>
                            </tr>
                          </thead>
                          <tbody>
                            {policyRecommendations
                              .sort((a, b) => {
                                const priorityOrder: any = { 'High': 3, 'Medium': 2, 'Low': 1 }
                                return (priorityOrder[b.priority] || 0) - (priorityOrder[a.priority] || 0)
                              })
                              .slice(0, 50)
                              .map((rec, idx) => (
                                <tr key={idx} className="border-b border-white/10 hover:bg-white/5">
                                  <td className="px-4 py-3 text-sm text-white/90">{rec.state}</td>
                                  <td className="px-4 py-3 text-sm text-white">{rec.district}</td>
                                  <td className="px-4 py-3 text-sm text-white/80">{rec.recommended_action}</td>
                                  <td className="px-4 py-3 text-sm">
                                    <span className={`px-2 py-1 rounded-full text-xs ${
                                      rec.priority === 'High' ? 'bg-red-500/20 text-red-300' :
                                      rec.priority === 'Medium' ? 'bg-yellow-500/20 text-yellow-300' :
                                      'bg-green-500/20 text-green-300'
                                    }`}>
                                      {rec.priority}
                                    </span>
                                  </td>
                                  <td className="px-4 py-3 text-sm text-white/70">{rec.timeline}</td>
                                </tr>
                              ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}

            {/* Persistence Analysis */}
            {filteredPersistenceData.length > 0 && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Stress Persistence Analysis</CardTitle>
                    <CardDescription className="text-muted-foreground">
                      Districts with persistent vs temporary stress ({filteredPersistenceData.length} shown)
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div style={{ width: '100%', height: '300px' }}>
                      <ResponsiveContainer>
                        <BarChart data={filteredPersistenceData
                          .sort((a, b) => Number(b.stress_persistence || 0) - Number(a.stress_persistence || 0))
                          .slice(0, 15)
                          .map(d => ({
                            name: d.district?.substring(0, 15) || 'Unknown',
                            persistence: Number(d.stress_persistence || 0) * 100
                          }))} margin={{ top: 20, right: 30, left: 20, bottom: 60 }}>
                          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                          <XAxis
                            dataKey="name"
                            angle={-45}
                            textAnchor="end"
                            height={80}
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)', fontSize: 9 }}
                          />
                          <YAxis
                            stroke="rgba(255, 255, 255, 0.7)"
                            tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                            label={{ value: 'Persistence %', angle: -90, position: 'insideLeft', style: { fill: 'rgba(255, 255, 255, 0.7)' } }}
                          />
                          <Tooltip
                            contentStyle={{
                              backgroundColor: 'rgba(30, 30, 46, 0.95)',
                              border: '1px solid rgba(255, 255, 255, 0.2)',
                              borderRadius: '8px',
                              color: '#fff'
                            }}
                          />
                          <Bar dataKey="persistence" fill="#f5576c" radius={[8, 8, 0, 0]} />
                        </BarChart>
                      </ResponsiveContainer>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}

function StatCard({ title, value, icon, gradient }: {
  title: string
  value: string
  icon: React.ReactNode
  gradient: string
}) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      whileHover={{ scale: 1.05, y: -5 }}
      whileTap={{ scale: 0.95 }}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
    >
      <Card className={`overflow-hidden border-0 shadow-2xl hover-glow animate-float glass border-white/10 relative group`}>
        <div className={`absolute inset-0 ${gradient} opacity-0 group-hover:opacity-20 transition-opacity duration-300`} />
        <div className="absolute inset-0 shimmer" />
        <CardContent className="p-4 relative z-10">
          <div className="flex items-center justify-between">
            <div className="flex-1">
              <p className="text-xs font-medium text-white/70 mb-1">{title}</p>
              <motion.p
                className="text-2xl font-bold tracking-tight text-white"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.2 }}
              >
                {value}
              </motion.p>
            </div>
            <motion.div
              className={`${gradient} p-3 rounded-xl shadow-lg text-white ring-2 ring-white/20 relative overflow-hidden`}
              whileHover={{ rotate: [0, -10, 10, -10, 0] }}
              transition={{ duration: 0.5 }}
            >
              <div className="absolute inset-0 bg-white/20 opacity-0 group-hover:opacity-100 transition-opacity" />
              <div className="relative z-10">{icon}</div>
            </motion.div>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}
