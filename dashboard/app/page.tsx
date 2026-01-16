'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import {
  BarChart3, TrendingUp, MapPin, AlertTriangle,
  Users, Activity, Target, Zap, Clock, Calendar,
  ArrowUp, ArrowDown, Minus, TrendingDown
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
  Area
} from 'recharts'
import { formatNumber } from '@/lib/utils'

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

const COLORS = ['#7F00FF', '#E100FF', '#00C6FF', '#0072FF', '#FF416C', '#38ef7d'] // Neon Palette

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
  const [selectedState, setSelectedState] = useState<string>('all')
  const [selectedStressLevel, setSelectedStressLevel] = useState<string>('all')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadAllData()
  }, [])

  const loadAllData = async () => {
    try {
      // Load district data
      const districtResponse = await fetch('/data/district_stress_statistics.csv')
      const districtText = await districtResponse.text()
      const districts = parseCSV(districtText)
      setDistrictData(districts)

      // Load state data
      try {
        const stateResponse = await fetch('/data/state_level_insights.csv')
        const stateText = await stateResponse.text()
        const states = parseCSV(stateText)
        setStateData(states)
      } catch (e) {
        // Generate state data from districts if file doesn't exist
        const stateMap = new Map()
        districts.forEach((d: DistrictData) => {
          if (!stateMap.has(d.state)) {
            stateMap.set(d.state, { state: d.state, districts: [], totalStress: 0, count: 0 })
          }
          const stateInfo = stateMap.get(d.state)
          stateInfo.districts.push(d)
          stateInfo.totalStress += Number(d.district_stress_ratio) || 0
          stateInfo.count++
        })
        const states = Array.from(stateMap.values()).map(s => ({
          state: s.state,
          avg_stress: s.totalStress / s.count,
          high_stress_count: s.districts.filter((d: DistrictData) => d.stress_category === 'High Stress').length
        }))
        setStateData(states)
      }

      // Load executive summary
      try {
        const execResponse = await fetch('/data/executive_summary.csv')
        const execText = await execResponse.text()
        const execData = parseCSV(execText)
        if (execData.length > 0) {
          setExecutiveSummary(execData[0])
        }
      } catch (e) {
        console.warn('Executive summary not available')
      }

      // Load anomalies
      try {
        const anomalyResponse = await fetch('/data/anomalies_and_patterns.csv')
        const anomalyText = await anomalyResponse.text()
        const anomalyData = parseCSV(anomalyText)
        setAnomalies(anomalyData)
      } catch (e) {
        console.warn('Anomalies data not available')
      }

      // Load day of week patterns
      try {
        const dowResponse = await fetch('/data/day_of_week_patterns.csv')
        const dowText = await dowResponse.text()
        const dowData = parseCSV(dowText)
        setDayOfWeekData(dowData)
      } catch (e) {
        console.warn('Day of week data not available')
      }

      // Load monthly patterns
      try {
        const monthlyResponse = await fetch('/data/monthly_patterns.csv')
        const monthlyText = await monthlyResponse.text()
        const monthlyData = parseCSV(monthlyText)
        setMonthlyData(monthlyData)
      } catch (e) {
        console.warn('Monthly data not available')
      }

      // Load best performing districts
      try {
        const bestResponse = await fetch('/data/best_performing_districts.csv')
        const bestText = await bestResponse.text()
        const bestData = parseCSV(bestText)
        setBestDistricts(bestData)
      } catch (e) {
        console.warn('Best districts data not available')
      }

      // Load worst performing districts
      try {
        const worstResponse = await fetch('/data/worst_performing_districts.csv')
        const worstText = await worstResponse.text()
        const worstData = parseCSV(worstText)
        setWorstDistricts(worstData)
      } catch (e) {
        console.warn('Worst districts data not available')
      }

      // Load risk assessment
      try {
        const riskResponse = await fetch('/data/district_risk_assessment.csv')
        const riskText = await riskResponse.text()
        const riskData = parseCSV(riskText)
        setRiskData(riskData)
      } catch (e) {
        console.warn('Risk data not available')
      }

    } catch (error) {
      console.error('Error loading data:', error)
    } finally {
      setLoading(false)
    }
  }

  const parseCSV = (text: string): any[] => {
    const lines = text.trim().split('\n')
    if (lines.length < 2) return []
    const headers = lines[0].split(',').map(h => h.trim())
    return lines.slice(1).map(line => {
      const values = line.split(',').map(v => v.trim())
      const obj: any = {}
      headers.forEach((header, i) => {
        obj[header] = values[i] || ''
      })
      return obj
    })
  }

  const filteredDistricts = districtData.filter(d => {
    const stateMatch = selectedState === 'all' || d.state === selectedState
    const stressMatch = selectedStressLevel === 'all' ||
      (selectedStressLevel === 'high' && d.stress_category === 'High Stress') ||
      (selectedStressLevel === 'moderate' && d.stress_category === 'Moderate Stress') ||
      (selectedStressLevel === 'low' && d.stress_category === 'Low Stress')
    return stateMatch && stressMatch
  })

  // Calculate stats from actual data - ensure all values are numbers
  const calculateAvgStress = () => {
    if (executiveSummary.avg_stress_ratio) {
      const val = parseFloat(executiveSummary.avg_stress_ratio.toString())
      return isNaN(val) ? 0 : val
    }
    if (districtData.length > 0) {
      const sum = districtData.reduce((sum, d) => sum + (Number(d.district_stress_ratio) || 0), 0)
      return sum / districtData.length
    }
    return 0
  }

  const stats = {
    totalDistricts: parseInt(executiveSummary.total_districts_analyzed?.toString() || '0') || districtData.length,
    highStress: parseInt(executiveSummary.high_stress_districts?.toString() || '0') || districtData.filter(d => d.stress_category === 'High Stress').length,
    moderateStress: parseInt(executiveSummary.moderate_stress_districts?.toString() || '0') || districtData.filter(d => d.stress_category === 'Moderate Stress').length,
    lowStress: parseInt(executiveSummary.low_stress_districts?.toString() || '0') || districtData.filter(d => d.stress_category === 'Low Stress').length,
    avgStress: calculateAvgStress(),
    atRisk: riskData.filter((r: any) => r.risk_level === 'High Risk' || r.predictive_category === 'Rapidly Worsening').length ||
      districtData.filter(d => d.stress_category === 'High Stress' || Number(d.district_stress_ratio) > 100).length
  }

  const topDistricts = [...filteredDistricts]
    .sort((a, b) => Number(b.district_stress_ratio) - Number(a.district_stress_ratio))
    .slice(0, 10)

  const stressDistribution = [
    {
      name: 'Low',
      value: stats.lowStress,
      color: '#10b981'
    },
    {
      name: 'Moderate',
      value: stats.moderateStress,
      color: '#f59e0b'
    },
    {
      name: 'High',
      value: stats.highStress,
      color: '#ef4444'
    }
  ]

  const stateComparison = stateData
    .filter(s => s.state && s.state !== '100000')
    .map(s => ({
      state: (s.state || '').substring(0, 20),
      stress: Number(s.state_stress_ratio || s.avg_stress || '0') || 0
    }))
    .sort((a, b) => b.stress - a.stress)
    .slice(0, 15)

  const states = Array.from(new Set(districtData.map(d => d.state).filter(Boolean))).sort()

  // Get actual insights from anomalies
  const keyInsights = anomalies.length > 0 ? anomalies.slice(0, 3).map(a => ({
    title: a.insight_type,
    description: a.description,
    action: a.action || ''
  })) : [
    {
      title: 'Geographic Clustering',
      description: 'Stress zones show geographic clustering, suggesting state-level coordination may be more effective.',
      action: 'Coordinate state-level interventions'
    },
    {
      title: 'Temporal Patterns',
      description: 'Analysis reveals day-of-week and monthly patterns enabling better resource planning and scheduling.',
      action: 'Optimize resource allocation by day/month'
    },
    {
      title: 'Predictive Capability',
      description: 'Trend analysis identifies districts at risk, enabling proactive intervention before issues escalate.',
      action: 'Implement early warning system'
    }
  ]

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
    <div className="min-h-screen gradient-bg text-foreground overflow-x-hidden transition-colors duration-500">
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
              <p className="text-xs text-muted-foreground">Real-time Analysis & Insights</p>
            </div>
          </motion.div>
        </div>
      </motion.header>

      <div className="container mx-auto px-4 py-8 space-y-8">
        {/* Stats Grid */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid gap-4 md:grid-cols-2 lg:grid-cols-5 animate-slide-up"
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
            title="Moderate Stress"
            value={formatNumber(stats.moderateStress)}
            icon={<Activity className="h-5 w-5" />}
            gradient="from-yellow-500 to-orange-500"
          />
          <StatCard
            title="Avg Stress Ratio"
            value={typeof stats.avgStress === 'number' ? stats.avgStress.toFixed(2) : '0.00'}
            icon={<Target className="h-5 w-5" />}
            gradient="gradient-success"
          />
          <StatCard
            title="At Risk"
            value={formatNumber(stats.atRisk)}
            icon={<Zap className="h-5 w-5" />}
            gradient="from-orange-500 to-red-500"
          />
        </motion.div>

        {/* Filters */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3, duration: 0.5 }}
        >
          <Card className="glass hover-glow border-white/20">
            <CardHeader>
              <CardTitle className="text-white">Filters</CardTitle>
              <CardDescription className="text-muted-foreground">Filter districts by state and stress level</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex gap-4">
                <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
                  <Select value={selectedState} onValueChange={setSelectedState}>
                    <SelectTrigger className="w-[200px] bg-secondary/50 border-white/20 text-white">
                      <SelectValue placeholder="Select State" />
                    </SelectTrigger>
                    <SelectContent className="bg-card border-white/20">
                      <SelectItem value="all">All States</SelectItem>
                      {states.map(state => (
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
          <TabsList className="grid w-full grid-cols-5 glass border-white/20 p-1">
            <TabsTrigger 
              value="overview"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all"
            >
              Overview
            </TabsTrigger>
            <TabsTrigger 
              value="districts"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all"
            >
              Districts
            </TabsTrigger>
            <TabsTrigger 
              value="states"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all"
            >
              States
            </TabsTrigger>
            <TabsTrigger 
              value="temporal"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all"
            >
              Temporal
            </TabsTrigger>
            <TabsTrigger 
              value="insights"
              className="data-[state=active]:bg-primary data-[state=active]:text-white transition-all"
            >
              Insights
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
                    <ResponsiveContainer width="100%" height={300}>
                      <PieChart>
                        <Pie
                          data={stressDistribution}
                          cx="50%"
                          cy="50%"
                          labelLine={false}
                          label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                          outerRadius={100}
                          fill="#8884d8"
                          dataKey="value"
                          animationBegin={0}
                          animationDuration={1000}
                        >
                          {stressDistribution.map((entry, index) => (
                            <Cell key={`cell-${index}`} fill={entry.color} stroke="#1a1a2e" strokeWidth={2} />
                          ))}
                        </Pie>
                        <Tooltip 
                          contentStyle={{ 
                            backgroundColor: 'rgba(30, 30, 46, 0.9)', 
                            border: '1px solid rgba(255, 255, 255, 0.2)',
                            borderRadius: '8px',
                            color: '#fff'
                          }} 
                        />
                      </PieChart>
                    </ResponsiveContainer>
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
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={topDistricts.map(d => ({
                        name: d.district.substring(0, 15),
                        stress: Number(d.district_stress_ratio) || 0
                      }))}>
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
                            backgroundColor: 'rgba(30, 30, 46, 0.9)', 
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
                        >
                          <defs>
                            <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                              <stop offset="0%" stopColor="#667eea" stopOpacity={1} />
                              <stop offset="100%" stopColor="#764ba2" stopOpacity={1} />
                            </linearGradient>
                          </defs>
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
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
                  <ResponsiveContainer width="100%" height={400}>
                    <BarChart data={stateComparison} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                      <XAxis 
                        type="number"
                        stroke="rgba(255, 255, 255, 0.7)"
                        tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                      />
                      <YAxis 
                        dataKey="state" 
                        type="category" 
                        width={150}
                        stroke="rgba(255, 255, 255, 0.7)"
                        tick={{ fill: 'rgba(255, 255, 255, 0.7)', fontSize: 11 }}
                      />
                      <Tooltip 
                        contentStyle={{ 
                          backgroundColor: 'rgba(30, 30, 46, 0.9)', 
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
                      >
                        <defs>
                          <linearGradient id="stateGradient" x1="0" y1="0" x2="1" y2="0">
                            <stop offset="0%" stopColor="#764ba2" stopOpacity={1} />
                            <stop offset="100%" stopColor="#667eea" stopOpacity={1} />
                          </linearGradient>
                        </defs>
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </motion.div>

            {/* Best vs Worst */}
            {(bestDistricts.length > 0 || worstDistricts.length > 0) && (
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.7 }}
                className="grid gap-4 md:grid-cols-2"
              >
                {bestDistricts.length > 0 && (
                  <Card className="glass hover-glow border-white/20">
                    <CardHeader>
                      <CardTitle className="text-white">Best Performing Districts</CardTitle>
                      <CardDescription className="text-muted-foreground">Districts with low stress and high enrolment</CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-2">
                        {bestDistricts.slice(0, 5).map((d, idx) => (
                          <motion.div
                            key={idx}
                            initial={{ opacity: 0, x: -10 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: 0.8 + idx * 0.1 }}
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
                {worstDistricts.length > 0 && (
                  <Card className="glass hover-glow border-white/20">
                    <CardHeader>
                      <CardTitle className="text-white">Worst Performing Districts</CardTitle>
                      <CardDescription className="text-muted-foreground">Districts with highest stress ratios</CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="space-y-2">
                        {worstDistricts.slice(0, 5).map((d, idx) => (
                          <motion.div
                            key={idx}
                            initial={{ opacity: 0, x: 10 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: 0.8 + idx * 0.1 }}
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
            )}
          </TabsContent>

          <TabsContent value="districts" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>District Stress Statistics</CardTitle>
                <CardDescription>Detailed view of all districts ({filteredDistricts.length} shown)</CardDescription>
              </CardHeader>
              <CardContent>
                <div className="rounded-md border">
                  <div className="max-h-[600px] overflow-auto">
                    <table className="w-full">
                      <thead className="sticky top-0 bg-muted">
                        <tr>
                          <th className="px-4 py-3 text-left text-sm font-semibold">State</th>
                          <th className="px-4 py-3 text-left text-sm font-semibold">District</th>
                          <th className="px-4 py-3 text-left text-sm font-semibold">Stress Ratio</th>
                          <th className="px-4 py-3 text-left text-sm font-semibold">Category</th>
                        </tr>
                      </thead>
                      <tbody>
                        {filteredDistricts
                          .sort((a, b) => Number(b.district_stress_ratio) - Number(a.district_stress_ratio))
                          .slice(0, 50)
                          .map((district, idx) => (
                            <motion.tr
                              key={`${district.state}-${district.district}-${idx}`}
                              initial={{ opacity: 0, x: -20 }}
                              animate={{ opacity: 1, x: 0 }}
                              transition={{ delay: idx * 0.01 }}
                              className="border-b hover:bg-muted/50"
                            >
                              <td className="px-4 py-3 text-sm">{district.state}</td>
                              <td className="px-4 py-3 text-sm font-medium">{district.district}</td>
                              <td className="px-4 py-3 text-sm">{Number(district.district_stress_ratio).toFixed(2)}</td>
                              <td className="px-4 py-3 text-sm">
                                <span className={`px-2 py-1 rounded-full text-xs ${district.stress_category === 'High Stress' ? 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200' :
                                  district.stress_category === 'Moderate Stress' ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900 dark:text-yellow-200' :
                                    'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200'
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
          </TabsContent>

          <TabsContent value="states" className="space-y-4">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
            >
              <Card className="glass hover-glow border-white/20">
                <CardHeader>
                  <CardTitle className="text-white">State-Level Analysis</CardTitle>
                  <CardDescription className="text-muted-foreground">Comprehensive state-level stress metrics</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={500}>
                    <AreaChart data={stateComparison}>
                      <defs>
                        <linearGradient id="colorStress" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#667eea" stopOpacity={0.8} />
                          <stop offset="95%" stopColor="#764ba2" stopOpacity={0} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                      <XAxis 
                        dataKey="state" 
                        angle={-45} 
                        textAnchor="end" 
                        height={120}
                        stroke="rgba(255, 255, 255, 0.7)"
                        tick={{ fill: 'rgba(255, 255, 255, 0.7)', fontSize: 10 }}
                      />
                      <YAxis 
                        stroke="rgba(255, 255, 255, 0.7)"
                        tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                      />
                      <Tooltip 
                        contentStyle={{ 
                          backgroundColor: 'rgba(30, 30, 46, 0.9)', 
                          border: '1px solid rgba(255, 255, 255, 0.2)',
                          borderRadius: '8px',
                          color: '#fff'
                        }} 
                      />
                      <Area 
                        type="monotone" 
                        dataKey="stress" 
                        stroke="#667eea" 
                        strokeWidth={2}
                        fillOpacity={1} 
                        fill="url(#colorStress)"
                        animationBegin={0}
                        animationDuration={1000}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </motion.div>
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
                    <ResponsiveContainer width="100%" height={300}>
                      <BarChart data={dayOfWeekData.map(d => ({
                        day: d.day_of_week,
                        enrolments: Number(d.total_enrolments || '0'),
                        updates: Number(d.total_updates || '0')
                      }))}>
                        <CartesianGrid strokeDasharray="3 3" stroke="rgba(255, 255, 255, 0.1)" />
                        <XAxis 
                          dataKey="day"
                          stroke="rgba(255, 255, 255, 0.7)"
                          tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                        />
                        <YAxis 
                          stroke="rgba(255, 255, 255, 0.7)"
                          tick={{ fill: 'rgba(255, 255, 255, 0.7)' }}
                        />
                        <Tooltip 
                          contentStyle={{ 
                            backgroundColor: 'rgba(30, 30, 46, 0.9)', 
                            border: '1px solid rgba(255, 255, 255, 0.2)',
                            borderRadius: '8px',
                            color: '#fff'
                          }} 
                        />
                        <Legend wrapperStyle={{ color: 'rgba(255, 255, 255, 0.8)' }} />
                        <Bar dataKey="enrolments" fill="#667eea" radius={[8, 8, 0, 0]} />
                        <Bar dataKey="updates" fill="#f5576c" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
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
                    <ResponsiveContainer width="100%" height={300}>
                      <LineChart data={monthlyData.map(d => ({
                        month: d.month_name,
                        stress: Number(d.monthly_stress_ratio || '0')
                      }))}>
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
                            backgroundColor: 'rgba(30, 30, 46, 0.9)', 
                            border: '1px solid rgba(255, 255, 255, 0.2)',
                            borderRadius: '8px',
                            color: '#fff'
                          }} 
                        />
                        <Line 
                          type="monotone" 
                          dataKey="stress" 
                          stroke="#764ba2" 
                          strokeWidth={3}
                          dot={{ fill: '#764ba2', r: 4 }}
                          activeDot={{ r: 6 }}
                          animationBegin={0}
                          animationDuration={1000}
                        />
                      </LineChart>
                    </ResponsiveContainer>
                  </CardContent>
                </Card>
              </motion.div>
            )}
          </TabsContent>

          <TabsContent value="insights" className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <motion.div
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Key Insights</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    {keyInsights.map((insight, idx) => (
                      <motion.div
                        key={idx}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.3 + idx * 0.1 }}
                        className="space-y-2 p-3 rounded-lg bg-white/5 border border-white/10 hover:bg-white/10 transition-colors"
                      >
                        <h4 className="font-semibold flex items-center gap-2 text-white">
                          <MapPin className="h-4 w-4 text-purple-400" />
                          {insight.title}
                        </h4>
                        <p className="text-sm text-muted-foreground">
                          {insight.description}
                        </p>
                        {insight.action && (
                          <p className="text-xs text-primary font-medium mt-2">
                            Action: {insight.action}
                          </p>
                        )}
                      </motion.div>
                    ))}
                  </CardContent>
                </Card>
              </motion.div>
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.3 }}
              >
                <Card className="glass hover-glow border-white/20">
                  <CardHeader>
                    <CardTitle className="text-white">Recommendations</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.4 }}
                      className="space-y-2 p-3 rounded-lg bg-red-500/10 border border-red-500/20"
                    >
                      <h4 className="font-semibold text-white">High Priority Districts</h4>
                      <p className="text-sm text-muted-foreground">
                        {stats.highStress} districts require immediate attention with mobile units and biometric audits.
                      </p>
                    </motion.div>
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.5 }}
                      className="space-y-2 p-3 rounded-lg bg-blue-500/10 border border-blue-500/20"
                    >
                      <h4 className="font-semibold text-white">State-Level Coordination</h4>
                      <p className="text-sm text-muted-foreground">
                        States with multiple high-stress districts should coordinate regional interventions.
                      </p>
                    </motion.div>
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: 0.6 }}
                      className="space-y-2 p-3 rounded-lg bg-green-500/10 border border-green-500/20"
                    >
                      <h4 className="font-semibold text-white">Best Practice Sharing</h4>
                      <p className="text-sm text-muted-foreground">
                        Low-stress districts can share best practices with high-stress districts.
                      </p>
                    </motion.div>
                  </CardContent>
                </Card>
              </motion.div>
            </div>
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
        <CardContent className="p-6 relative z-10">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-muted-foreground mb-2">{title}</p>
              <motion.p 
                className="text-3xl font-bold tracking-tight text-white"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.2 }}
              >
                {value}
              </motion.p>
            </div>
            <motion.div 
              className={`${gradient} p-4 rounded-xl shadow-lg text-white ring-2 ring-white/20 relative overflow-hidden`}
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
