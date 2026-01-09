import { useQuery } from '@tanstack/react-query'
import {
  Grid,
  Card,
  CardContent,
  Typography,
  Box,
  CircularProgress,
} from '@mui/material'
import {
  Warning,
  TrendingUp,
  Storage,
  SmartToy,
} from '@mui/icons-material'
import { LineChart, Line, AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import api from '../services/api'

export default function Dashboard() {
  const { data: anomalies, isLoading: loadingAnomalies } = useQuery({
    queryKey: ['anomalies'],
    queryFn: () => api.anomalies.list({ limit: 50 }),
  })

  const { data: predictions, isLoading: loadingPredictions } = useQuery({
    queryKey: ['predictions'],
    queryFn: () => api.predictions.list({ limit: 50 }),
  })

  const { data: dataSources, isLoading: loadingDataSources } = useQuery({
    queryKey: ['dataSources'],
    queryFn: () => api.dataSources.list(),
  })

  const { data: models, isLoading: loadingModels } = useQuery({
    queryKey: ['models'],
    queryFn: () => api.models.list(),
  })

  // Mock data for charts
  const anomalyTrendData = [
    { time: '00:00', count: 4 },
    { time: '04:00', count: 3 },
    { time: '08:00', count: 7 },
    { time: '12:00', count: 12 },
    { time: '16:00', count: 8 },
    { time: '20:00', count: 5 },
  ]

  const predictionData = [
    { time: '00:00', actual: 45, predicted: 43 },
    { time: '04:00', actual: 52, predicted: 50 },
    { time: '08:00', actual: 68, predicted: 70 },
    { time: '12:00', actual: 85, predicted: 82 },
    { time: '16:00', actual: 72, predicted: 75 },
    { time: '20:00', actual: 58, predicted: 60 },
  ]

  const StatCard = ({ title, value, icon, color }: any) => (
    <Card>
      <CardContent>
        <Box display="flex" justifyContent="space-between" alignItems="center">
          <Box>
            <Typography color="text.secondary" gutterBottom>
              {title}
            </Typography>
            <Typography variant="h4">
              {value}
            </Typography>
          </Box>
          <Box
            sx={{
              backgroundColor: `${color}20`,
              borderRadius: '50%',
              p: 2,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            {icon}
          </Box>
        </Box>
      </CardContent>
    </Card>
  )

  if (loadingAnomalies || loadingPredictions || loadingDataSources || loadingModels) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="80vh">
        <CircularProgress />
      </Box>
    )
  }

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Dashboard Overview
      </Typography>

      <Grid container spacing={3} sx={{ mb: 3 }}>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Active Anomalies"
            value={Array.isArray(anomalies) ? anomalies.length : 0}
            icon={<Warning sx={{ color: '#f50057', fontSize: 40 }} />}
            color="#f50057"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Predictions"
            value={Array.isArray(predictions) ? predictions.length : 0}
            icon={<TrendingUp sx={{ color: '#3f51b5', fontSize: 40 }} />}
            color="#3f51b5"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="Data Sources"
            value={Array.isArray(dataSources) ? dataSources.length : 0}
            icon={<Storage sx={{ color: '#00bcd4', fontSize: 40 }} />}
            color="#00bcd4"
          />
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <StatCard
            title="AI Models"
            value={Array.isArray(models) ? models.length : 0}
            icon={<SmartToy sx={{ color: '#4caf50', fontSize: 40 }} />}
            color="#4caf50"
          />
        </Grid>
      </Grid>

      <Grid container spacing={3}>
        <Grid item xs={12} lg={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Anomaly Detection Trend
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <AreaChart data={anomalyTrendData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="time" />
                  <YAxis />
                  <Tooltip />
                  <Area type="monotone" dataKey="count" stroke="#f50057" fill="#f50057" fillOpacity={0.6} />
                </AreaChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} lg={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Predictions vs Actual
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={predictionData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="time" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="actual" stroke="#3f51b5" strokeWidth={2} />
                  <Line type="monotone" dataKey="predicted" stroke="#f50057" strokeWidth={2} strokeDasharray="5 5" />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}
