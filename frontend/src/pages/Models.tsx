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
  LinearProgress,
} from '@mui/material'
import { SmartToy, PlayArrow, Edit } from '@mui/icons-material'
import { format } from 'date-fns'
import api from '../services/api'

export default function Models() {
  const { data: models, isLoading } = useQuery({
    queryKey: ['models'],
    queryFn: () => api.models.list(),
  })

  const getCategoryColor = (category: string) => {
    return category === 'anomaly_detection' ? 'error' : 'primary'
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
          AI Models
        </Typography>
        <Button variant="contained" startIcon={<SmartToy />}>
          Train New Model
        </Button>
      </Box>

      <Grid container spacing={3}>
        {Array.isArray(models) && models.length > 0 ? (
          models.map((model: any) => (
            <Grid item xs={12} md={6} lg={4} key={model.id}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    {model.model_name}
                  </Typography>

                  <Box display="flex" gap={1} mb={2}>
                    <Chip
                      label={model.model_type}
                      size="small"
                      color="default"
                    />
                    <Chip
                      label={model.model_category}
                      size="small"
                      color={getCategoryColor(model.model_category)}
                    />
                    <Chip
                      label={`v${model.version}`}
                      size="small"
                      variant="outlined"
                    />
                  </Box>

                  <Box mb={2}>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Status: {model.is_active ? 'Active' : 'Inactive'}
                    </Typography>
                    <Typography variant="body2" color="text.secondary" gutterBottom>
                      Trained: {model.trained_at ? format(new Date(model.trained_at), 'yyyy-MM-dd') : 'N/A'}
                    </Typography>
                  </Box>

                  <Box mb={2}>
                    <Typography variant="caption" color="text.secondary">
                      Performance
                    </Typography>
                    <LinearProgress variant="determinate" value={85} sx={{ mt: 1 }} />
                  </Box>

                  <Box display="flex" gap={1}>
                    <Button
                      variant="outlined"
                      size="small"
                      startIcon={<PlayArrow />}
                      fullWidth
                    >
                      Evaluate
                    </Button>
                    <Button
                      variant="outlined"
                      size="small"
                      startIcon={<Edit />}
                      fullWidth
                    >
                      Configure
                    </Button>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          ))
        ) : (
          <Grid item xs={12}>
            <Card>
              <CardContent>
                <Typography align="center" color="text.secondary">
                  No AI models available. Train your first model to get started.
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        )}
      </Grid>
    </Box>
  )
}
