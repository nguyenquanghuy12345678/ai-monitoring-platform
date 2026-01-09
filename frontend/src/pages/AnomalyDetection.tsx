import { useQuery } from '@tanstack/react-query'
import {
  Box,
  Typography,
  Card,
  CardContent,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Chip,
  CircularProgress,
  Button,
} from '@mui/material'
import { Warning, CheckCircle } from '@mui/icons-material'
import { format } from 'date-fns'
import api from '../services/api'

export default function AnomalyDetection() {
  const { data: anomalies, isLoading } = useQuery({
    queryKey: ['anomalies'],
    queryFn: () => api.anomalies.list({ limit: 100 }),
  })

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'error'
      case 'high':
        return 'warning'
      case 'medium':
        return 'info'
      default:
        return 'default'
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'resolved':
        return 'success'
      case 'investigating':
        return 'warning'
      case 'false_positive':
        return 'default'
      default:
        return 'error'
    }
  }

  if (isLoading) {
    return (
      <Box display="flex" justifyContent="center" alignItems="center" minHeight="80vh">
        <CircularProgress />
      </Box>
    )
  }

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Typography variant="h4">
          Anomaly Detection
        </Typography>
        <Button variant="contained" startIcon={<Warning />}>
          Detect Anomalies
        </Button>
      </Box>

      <Card>
        <CardContent>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Timestamp</TableCell>
                  <TableCell>Metric</TableCell>
                  <TableCell>Value</TableCell>
                  <TableCell>Anomaly Score</TableCell>
                  <TableCell>Severity</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {Array.isArray(anomalies) && anomalies.length > 0 ? (
                  anomalies.map((anomaly: any) => (
                    <TableRow key={anomaly.id} hover>
                      <TableCell>
                        {anomaly.timestamp ? format(new Date(anomaly.timestamp), 'yyyy-MM-dd HH:mm:ss') : 'N/A'}
                      </TableCell>
                      <TableCell>{anomaly.metric_name || 'Unknown'}</TableCell>
                      <TableCell>{anomaly.value?.toFixed(2) || 'N/A'}</TableCell>
                      <TableCell>{anomaly.anomaly_score?.toFixed(3) || 'N/A'}</TableCell>
                      <TableCell>
                        <Chip
                          label={anomaly.severity || 'unknown'}
                          color={getSeverityColor(anomaly.severity)}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={anomaly.status || 'new'}
                          color={getStatusColor(anomaly.status)}
                          size="small"
                          icon={anomaly.status === 'resolved' ? <CheckCircle /> : <Warning />}
                        />
                      </TableCell>
                      <TableCell>
                        <Button size="small" variant="outlined">
                          Investigate
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))
                ) : (
                  <TableRow>
                    <TableCell colSpan={7} align="center">
                      <Typography color="text.secondary">
                        No anomalies detected
                      </Typography>
                    </TableCell>
                  </TableRow>
                )}
              </TableBody>
            </Table>
          </TableContainer>
        </CardContent>
      </Card>
    </Box>
  )
}
