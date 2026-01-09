import {
  Box,
  Typography,
  Card,
  CardContent,
  Grid,
  TextField,
  Button,
  Divider,
  Switch,
  FormControlLabel,
} from '@mui/material'
import { Save } from '@mui/icons-material'

export default function Settings() {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Settings
      </Typography>

      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                System Configuration
              </Typography>
              <Divider sx={{ mb: 2 }} />

              <Box display="flex" flexDirection="column" gap={2}>
                <TextField
                  label="Anomaly Detection Threshold"
                  type="number"
                  defaultValue={0.7}
                  fullWidth
                  inputProps={{ step: 0.1, min: 0, max: 1 }}
                />

                <TextField
                  label="Prediction Horizon (hours)"
                  type="number"
                  defaultValue={24}
                  fullWidth
                />

                <TextField
                  label="Data Retention Period (days)"
                  type="number"
                  defaultValue={90}
                  fullWidth
                />

                <FormControlLabel
                  control={<Switch defaultChecked />}
                  label="Enable Real-time Monitoring"
                />

                <FormControlLabel
                  control={<Switch defaultChecked />}
                  label="Auto-train Models"
                />

                <Button variant="contained" startIcon={<Save />}>
                  Save Changes
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} md={6}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Alert Notifications
              </Typography>
              <Divider sx={{ mb: 2 }} />

              <Box display="flex" flexDirection="column" gap={2}>
                <TextField
                  label="Email (SMTP Server)"
                  defaultValue="smtp.gmail.com"
                  fullWidth
                />

                <TextField
                  label="Email From"
                  defaultValue="alerts@ai-monitoring.com"
                  fullWidth
                />

                <TextField
                  label="Slack Webhook URL"
                  placeholder="https://hooks.slack.com/services/..."
                  fullWidth
                />

                <TextField
                  label="Slack Channel"
                  defaultValue="#monitoring-alerts"
                  fullWidth
                />

                <FormControlLabel
                  control={<Switch defaultChecked />}
                  label="Enable Email Alerts"
                />

                <FormControlLabel
                  control={<Switch defaultChecked />}
                  label="Enable Slack Alerts"
                />

                <Button variant="contained" startIcon={<Save />}>
                  Save Changes
                </Button>
              </Box>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Database Configuration
              </Typography>
              <Divider sx={{ mb: 2 }} />

              <Grid container spacing={2}>
                <Grid item xs={12} md={6}>
                  <TextField
                    label="Database Host"
                    defaultValue="localhost"
                    fullWidth
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    label="Database Port"
                    defaultValue="5432"
                    fullWidth
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    label="Database Name"
                    defaultValue="ai_monitoring"
                    fullWidth
                  />
                </Grid>
                <Grid item xs={12} md={6}>
                  <TextField
                    label="Database User"
                    defaultValue="postgres"
                    fullWidth
                  />
                </Grid>
                <Grid item xs={12}>
                  <Button variant="contained" startIcon={<Save />}>
                    Save Configuration
                  </Button>
                </Grid>
              </Grid>
            </CardContent>
          </Card>
        </Grid>
      </Grid>
    </Box>
  )
}
