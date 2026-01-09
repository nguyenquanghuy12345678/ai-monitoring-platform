import { useQuery } from '@tanstack/react-query'
import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  CircularProgress,
  Button,
  Chip,
  IconButton,
} from '@mui/material'
import { Add, Edit, Delete, CheckCircle, Error } from '@mui/icons-material'
import api from '../services/api'

export default function DataSources() {
  const { data: dataSources, isLoading } = useQuery({
    queryKey: ['dataSources'],
    queryFn: () => api.dataSources.list(),
  })

  const getStatusIcon = (status: string) => {
    return status === 'active' ? <CheckCircle color="success" /> : <Error color="error" />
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
          Data Sources
        </Typography>
        <Button variant="contained" startIcon={<Add />}>
          Add Data Source
        </Button>
      </Box>

      <Grid container spacing={3}>
        {Array.isArray(dataSources) && dataSources.length > 0 ? (
          dataSources.map((source: any) => (
            <Grid item xs={12} md={6} lg={4} key={source.id}>
              <Card>
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="center" mb={2}>
                    <Typography variant="h6">
                      {source.source_name}
                    </Typography>
                    <Box>
                      <IconButton size="small">
                        <Edit />
                      </IconButton>
                      <IconButton size="small">
                        <Delete />
                      </IconButton>
                    </Box>
                  </Box>

                  <Box display="flex" gap={1} mb={2}>
                    <Chip label={source.source_type} size="small" color="primary" />
                    <Chip
                      label={source.status}
                      size="small"
                      color={source.status === 'active' ? 'success' : 'error'}
                      icon={getStatusIcon(source.status)}
                    />
                  </Box>

                  <Typography variant="body2" color="text.secondary" gutterBottom>
                    Sync Interval: {source.sync_interval_seconds}s
                  </Typography>

                  <Typography variant="body2" color="text.secondary">
                    Last Sync: {source.last_sync || 'Never'}
                  </Typography>

                  <Button
                    variant="outlined"
                    size="small"
                    fullWidth
                    sx={{ mt: 2 }}
                  >
                    View Metrics
                  </Button>
                </CardContent>
              </Card>
            </Grid>
          ))
        ) : (
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography align="center" color="text.secondary">
                  No data sources configured. Click "Add Data Source" to get started.
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}
      </Grid>
    </Box>
  )
}
