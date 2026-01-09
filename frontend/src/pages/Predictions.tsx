import { useQuery } from '@tanstack/react-query'
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  CircularProgress,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from '@mui/material'
import { TrendingUp } from '@mui/icons-material'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import { format } from 'date-fns'
import api from '../services/api'

export default function Predictions() {
  const { data: predictions, isLoading } = useQuery({
    queryKey: ['predictions'],
    queryFn: () => api.predictions.list({ limit: 100 }),
  })

  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="80vh">
        <CircularProgress />
      </Box>
    )
  }

  // Group predictions by metric for charts
  const predictionData = Array.isArray(predictions)
    ? predictions.slice(0, 20).map((p: any) => ({
        time: p.forecast_timestamp ? format(new Date(p.forecast_timestamp), 'HH:mm') : '',
        value: p.predicted_value,
        lower: p.lower_bound,
        upper: p.upper_bound,
      }))
    : []

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">
          Predictions & Forecasting
        </Typography>
        <Button variant="contained" startIcon={<TrendingUp />}>
          Generate Forecast
        </Button>
      </Box>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                24-Hour Forecast
              </Typography>
              <ResponsiveContainer width="100%" height={400}>
                <LineChart data={predictionData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="time" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line type="monotone" dataKey="value" stroke="#3f51b5" strokeWidth={2} name="Predicted" />
                  <Line type="monotone" dataKey="lower" stroke="#90caf9" strokeDasharray="5 5" name="Lower Bound" />
                  <Line type="monotone" dataKey="upper" stroke="#90caf9" strokeDasharray="5 5" name="Upper Bound" />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Prediction History
              </Typography>
              <TableContainer>
                <Table>
                  <TableHead>
                    <TableRow>
                      <TableCell>Forecast Time</TableCell>
                      <TableCell>Metric</TableCell>
                      <TableCell>Predicted Value</TableCell>
                      <TableCell>Confidence</TableCell>
                      <TableCell>Actual Value</TableCell>
                      <TableCell>Error</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {Array.isArray(predictions) && predictions.length > 0 ? (
                      predictions.map((prediction: any) => (
                        <TableRow key={prediction.id} hover>
                          <TableCell>
                            {prediction.forecast_timestamp
                              ? format(new Date(prediction.forecast_timestamp), 'yyyy-MM-dd HH:mm')
                              : 'N/A'}
                          </TableCell>
                          <TableCell>{prediction.metric_name || 'Unknown'}</TableCell>
                          <TableCell>{prediction.predicted_value?.toFixed(2) || 'N/A'}</TableCell>
                          <TableCell>
                            {prediction.confidence_level
                              ? `${(prediction.confidence_level * 100).toFixed(0)}%`
                              : 'N/A'}
                          </TableCell>
                          <TableCell>{prediction.actual_value?.toFixed(2) || '-'}</TableCell>
                          <TableCell>{prediction.error?.toFixed(2) || '-'}</TableCell>
                        </TableRow>
                      ))
                    ) : (
                      <TableRow>
                        <TableCell colSpan={6} align="center">
                          <Typography color="text.secondary">
                            No predictions available
                          </Typography>
                        </TableCell>
                      </TableRow>
                    )}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}
