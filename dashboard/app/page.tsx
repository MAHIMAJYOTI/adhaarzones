'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { 
  BarChart3, TrendingUp, MapPin, AlertTriangle, 
  Users, Activity, Target, Zap,
  ArrowUp, ArrowDown, Minus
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
  ScatterChart,
  Scatter
} from 'recharts'
import { formatNumber } from '@/lib/utils'

interface DistrictData {
  state: string
  district: string
  district_stress_ratio: number
  stress_category: string
  [key: string]: any
}

interface StateData {
  state: string
  avg_stress: number
  high_stress_count: number
  [key: string]: any
}

const COLORS = ['#667eea', '#764ba2', '#f093fb', '#f5576c', '#4facfe', '#00f2fe']

export default function Dashboard() {
  const [districtData, setDistrictData] = useState<DistrictData[]>([])
  const [stateData, setStateData] = useState<StateData[]>([])
  const [selectedState, setSelectedState] = useState<string>('all')
  const [selectedStressLevel, setSelectedStressLevel] = useState<string>('all')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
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
          stateInfo.totalStress += parseFloat(d.district_stress_ratio) || 0
          stateInfo.count++
        })
        const states = Array.from(stateMap.values()).map(s => ({
          state: s.state,
          avg_stress: s.totalStress / s.count,
          high_stress_count: s.districts.filter((d: DistrictData) => d.stress_category === 'High Stress').length
        }))
        setStateData(states)
      }
    } catch (error) {
      console.error('Error loading data:', error)
    } finally {
      setLoading(false)
    }
  }

  const parseCSV = (text: string): any[] => {
    const lines = text.trim().split('\n')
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

  const stats = {
    totalDistricts: districtData.length,
    highStress: districtData.filter(d => d.stress_category === 'High Stress').length,
    avgStress: districtData.reduce((sum, d) => sum + (parseFloat(d.district_stress_ratio) || 0), 0) / districtData.length,
    atRisk: districtData.filter(d => d.stress_category === 'High Stress' || parseFloat(d.district_stress_ratio) > 100).length
  }

  const topDistricts = [...filteredDistricts]
    .sort((a, b) => parseFloat(b.district_stress_ratio) - parseFloat(a.district_stress_ratio))
    .slice(0, 10)

  const stressDistribution = [
    { name: 'Low', value: districtData.filter(d => d.stress_category === 'Low Stress').length, color: '#10b981' },
    { name: 'Moderate', value: districtData.filter(d => d.stress_category === 'Moderate Stress').length, color: '#f59e0b' },
    { name: 'High', value: districtData.filter(d => d.stress_category === 'High Stress').length, color: '#ef4444' }
  ]

  const stateComparison = stateData
    .sort((a, b) => parseFloat(b.avg_stress) - parseFloat(a.avg_stress))
    .slice(0, 15)
    .map(s => ({
      state: s.state.substring(0, 20),
      stress: parseFloat(s.avg_stress) || 0
    }))

  const states = [...new Set(districtData.map(d => d.state))].sort()

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-purple-50 to-pink-50 dark:from-slate-900 dark:via-purple-900 dark:to-pink-900">
      {/* Header */}
      <motion.header 
        initial={{ y: -20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60"
      >
        <div className="container flex h-16 items-center justify-between px-4">
          <div className="flex items-center space-x-2">
            <div className="gradient-primary p-2 rounded-lg">
              <BarChart3 className="h-6 w-6 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">
                UIDAI Stress Zone Dashboard
              </h1>
              <p className="text-xs text-muted-foreground">Real-time Analysis & Insights</p>
            </div>
          </div>
        </div>
      </motion.header>

      <div className="container mx-auto px-4 py-8 space-y-8">
        {/* Stats Grid */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid gap-4 md:grid-cols-2 lg:grid-cols-4"
        >
          <StatCard
            title="Total Districts"
            value={formatNumber(stats.totalDistricts)}
            icon={<Users className="h-5 w-5" />}
            gradient="gradient-primary"
            trend={<ArrowUp className="h-4 w-4 text-green-500" />}
          />
          <StatCard
            title="High Stress"
            value={formatNumber(stats.highStress)}
            icon={<AlertTriangle className="h-5 w-5" />}
            gradient="gradient-secondary"
            trend={<ArrowUp className="h-4 w-4 text-red-500" />}
          />
          <StatCard
            title="Avg Stress Ratio"
            value={stats.avgStress.toFixed(2)}
            icon={<Activity className="h-5 w-5" />}
            gradient="gradient-success"
            trend={<Minus className="h-4 w-4 text-yellow-500" />}
          />
          <StatCard
            title="At Risk"
            value={formatNumber(stats.atRisk)}
            icon={<Target className="h-5 w-5" />}
            gradient="from-orange-500 to-red-500"
            trend={<ArrowDown className="h-4 w-4 text-green-500" />}
          />
        </motion.div>

        {/* Filters */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
        >
          <Card className="glass">
            <CardHeader>
              <CardTitle>Filters</CardTitle>
              <CardDescription>Filter districts by state and stress level</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex gap-4">
                <Select value={selectedState} onValueChange={setSelectedState}>
                  <SelectTrigger className="w-[200px]">
                    <SelectValue placeholder="Select State" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All States</SelectItem>
                    {states.map(state => (
                      <SelectItem key={state} value={state}>{state}</SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <Select value={selectedStressLevel} onValueChange={setSelectedStressLevel}>
                  <SelectTrigger className="w-[200px]">
                    <SelectValue placeholder="Select Stress Level" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Levels</SelectItem>
                    <SelectItem value="high">High Stress</SelectItem>
                    <SelectItem value="moderate">Moderate Stress</SelectItem>
                    <SelectItem value="low">Low Stress</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Main Content Tabs */}
        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="districts">Districts</TabsTrigger>
            <TabsTrigger value="states">States</TabsTrigger>
            <TabsTrigger value="insights">Insights</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle>Stress Distribution</CardTitle>
                  <CardDescription>Distribution of districts by stress category</CardDescription>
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
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                      >
                        {stressDistribution.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>Top Stressed Districts</CardTitle>
                  <CardDescription>Top 10 districts by stress ratio</CardDescription>
                </CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={topDistricts.map(d => ({
                      name: d.district.substring(0, 15),
                      stress: parseFloat(d.district_stress_ratio) || 0
                    }))}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey="name" angle={-45} textAnchor="end" height={100} />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="stress" fill="#667eea" />
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>

            <Card>
              <CardHeader>
                <CardTitle>State Comparison</CardTitle>
                <CardDescription>Top 15 states by average stress ratio</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={400}>
                  <BarChart data={stateComparison} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis type="number" />
                    <YAxis dataKey="state" type="category" width={150} />
                    <Tooltip />
                    <Bar dataKey="stress" fill="#764ba2" />
                  </BarChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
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
                          .sort((a, b) => parseFloat(b.district_stress_ratio) - parseFloat(a.district_stress_ratio))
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
                              <td className="px-4 py-3 text-sm">{parseFloat(district.district_stress_ratio).toFixed(2)}</td>
                              <td className="px-4 py-3 text-sm">
                                <span className={`px-2 py-1 rounded-full text-xs ${
                                  district.stress_category === 'High Stress' ? 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200' :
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
            <Card>
              <CardHeader>
                <CardTitle>State-Level Analysis</CardTitle>
                <CardDescription>Comprehensive state-level stress metrics</CardDescription>
              </CardHeader>
              <CardContent>
                <ResponsiveContainer width="100%" height={500}>
                  <AreaChart data={stateComparison}>
                    <defs>
                      <linearGradient id="colorStress" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%" stopColor="#667eea" stopOpacity={0.8}/>
                        <stop offset="95%" stopColor="#764ba2" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="state" angle={-45} textAnchor="end" height={120} />
                    <YAxis />
                    <Tooltip />
                    <Area type="monotone" dataKey="stress" stroke="#667eea" fillOpacity={1} fill="url(#colorStress)" />
                  </AreaChart>
                </ResponsiveContainer>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="insights" className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <Card>
                <CardHeader>
                  <CardTitle>Key Insights</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <h4 className="font-semibold flex items-center gap-2">
                      <MapPin className="h-4 w-4 text-purple-500" />
                      Geographic Clustering
                    </h4>
                    <p className="text-sm text-muted-foreground">
                      Stress zones show geographic clustering, suggesting regional infrastructure or policy variations.
                    </p>
                  </div>
                  <div className="space-y-2">
                    <h4 className="font-semibold flex items-center gap-2">
                      <TrendingUp className="h-4 w-4 text-blue-500" />
                      Temporal Patterns
                    </h4>
                    <p className="text-sm text-muted-foreground">
                      Analysis reveals day-of-week and monthly patterns enabling better resource planning.
                    </p>
                  </div>
                  <div className="space-y-2">
                    <h4 className="font-semibold flex items-center gap-2">
                      <Zap className="h-4 w-4 text-yellow-500" />
                      Predictive Capability
                    </h4>
                    <p className="text-sm text-muted-foreground">
                      Trend analysis identifies districts at risk, enabling proactive intervention.
                    </p>
                  </div>
                </CardContent>
              </Card>
              <Card>
                <CardHeader>
                  <CardTitle>Recommendations</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <h4 className="font-semibold">High Priority Districts</h4>
                    <p className="text-sm text-muted-foreground">
                      {stats.highStress} districts require immediate attention with mobile units and biometric audits.
                    </p>
                  </div>
                  <div className="space-y-2">
                    <h4 className="font-semibold">State-Level Coordination</h4>
                    <p className="text-sm text-muted-foreground">
                      States with multiple high-stress districts should coordinate regional interventions.
                    </p>
                  </div>
                  <div className="space-y-2">
                    <h4 className="font-semibold">Best Practice Sharing</h4>
                    <p className="text-sm text-muted-foreground">
                      Low-stress districts can share best practices with high-stress districts.
                    </p>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}

function StatCard({ title, value, icon, gradient, trend }: {
  title: string
  value: string
  icon: React.ReactNode
  gradient: string
  trend: React.ReactNode
}) {
  return (
    <motion.div
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
    >
      <Card className="overflow-hidden border-0 shadow-lg">
        <CardContent className="p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-muted-foreground">{title}</p>
              <p className="text-3xl font-bold mt-2">{value}</p>
            </div>
            <div className={`${gradient} p-4 rounded-full text-white`}>
              {icon}
            </div>
          </div>
          <div className="flex items-center gap-1 mt-4 text-sm">
            {trend}
            <span className="text-muted-foreground">vs last period</span>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}

