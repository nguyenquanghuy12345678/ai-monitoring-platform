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
  IconButton,
} from '@mui/material'
import { CheckCircle, Close } from '@mui/icons-material'
import { format } from 'date-fns'
import api from '../services/api'

export default function Alerts() {
  const { data: alerts, isLoading } = useQuery({
    queryKey: ['alerts'],
    queryFn: () => api.alerts.list({ limit: 100 }),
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

  const handleAcknowledge = (alertId: string) => {
    api.alerts.acknowledge(alertId)
  }

  const handleResolve = (alertId: string) => {
    api.alerts.resolve(alertId)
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
          Alerts
        </Typography>
        <Button variant="contained">
          Configure Rules
        </Button>
      </Box>

      <Card>
        <CardContent>
          <TableContainer>
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Triggered At</TableCell>
                  <TableCell>Title</TableCell>
                  <TableCell>Message</TableCell>
                  <TableCell>Severity</TableCell>
                  <TableCell>Status</TableCell>
                  <TableCell>Actions</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {Array.isArray(alerts) && alerts.length > 0 ? (
                  alerts.map((alert: any) => (
                    <TableRow key={alert.id} hover>
                      <TableCell>
                        {alert.triggered_at
                          ? format(new Date(alert.triggered_at), 'yyyy-MM-dd HH:mm:ss')
                          : 'N/A'}
                      </TableCell>
                      <TableCell>{alert.title || 'Unknown'}</TableCell>
                      <TableCell>{alert.message || 'No message'}</TableCell>
                      <TableCell>
                        <Chip
                          label={alert.severity || 'unknown'}
                          color={getSeverityColor(alert.severity)}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          label={alert.status || 'new'}
                          color={alert.status === 'resolved' ? 'success' : 'warning'}
                          size="small"
                        />
                      </TableCell>
                      <TableCell>
                        <IconButton
                          size="small"
                          color="primary"
                          onClick={() => handleAcknowledge(alert.id)}
                          disabled={alert.status === 'acknowledged' || alert.status === 'resolved'}
                        >
                          <CheckCircle />
                        </IconButton>
                        <IconButton
                          size="small"
                          color="success"
                          onClick={() => handleResolve(alert.id)}
                          disabled={alert.status === 'resolved'}
                        >
                          <Close />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  ))
                ) : (
                  <TableRow>
                    <TableCell colSpan={6} align="center">
                      <Typography color="text.secondary">
                        No alerts found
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
