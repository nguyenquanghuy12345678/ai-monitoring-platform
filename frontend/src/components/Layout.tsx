import { ReactNode } from 'react'
import { Link, useLocation } from 'react-router-dom'
import {
  Box,
  Drawer,
  AppBar,
  Toolbar,
  List,
  Typography,
  ListItem,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Container,
} from '@mui/material'
import {
  Dashboard,
  Warning,
  Timeline,
  Storage,
  SmartToy,
  Notifications,
  Settings,
} from '@mui/icons-material'

const drawerWidth = 240

const menuItems = [
  { text: 'Dashboard', icon: <Dashboard />, path: '/dashboard' },
  { text: 'Anomaly Detection', icon: <Warning />, path: '/anomalies' },
  { text: 'Predictions', icon: <Timeline />, path: '/predictions' },
  { text: 'Data Sources', icon: <Storage />, path: '/data-sources' },
  { text: 'AI Models', icon: <SmartToy />, path: '/models' },
  { text: 'Alerts', icon: <Notifications />, path: '/alerts' },
  { text: 'Settings', icon: <Settings />, path: '/settings' },
]

interface LayoutProps {
  children: ReactNode
}

export default function Layout({ children }: LayoutProps) {
  const location = useLocation()

  return (
    <Box sx={{ display: 'flex' }}>
      <AppBar
        position="fixed"
        sx={{
          zIndex: (theme) => theme.zIndex.drawer + 1,
          background: 'linear-gradient(90deg, #132f4c 0%, #0a1929 100%)',
        }}
      >
        <Toolbar>
          <SmartToy sx={{ mr: 2 }} />
          <Typography variant="h6" noWrap component="div">
            AI Monitoring Platform
          </Typography>
        </Toolbar>
      </AppBar>
      
      <Drawer
        variant="permanent"
        sx={{
          width: drawerWidth,
          flexShrink: 0,
          [`& .MuiDrawer-paper`]: {
            width: drawerWidth,
            boxSizing: 'border-box',
            background: '#132f4c',
          },
        }}
      >
        <Toolbar />
        <Box sx={{ overflow: 'auto', mt: 2 }}>
          <List>
            {menuItems.map((item) => (
              <ListItem key={item.text} disablePadding>
                <ListItemButton
                  component={Link}
                  to={item.path}
                  selected={location.pathname === item.path}
                  sx={{
                    '&.Mui-selected': {
                      backgroundColor: 'rgba(63, 81, 181, 0.2)',
                      borderRight: '3px solid #3f51b5',
                    },
                  }}
                >
                  <ListItemIcon sx={{ color: 'inherit' }}>
                    {item.icon}
                  </ListItemIcon>
                  <ListItemText primary={item.text} />
                </ListItemButton>
              </ListItem>
            ))}
          </List>
        </Box>
      </Drawer>
      
      <Box component="main" sx={{ flexGrow: 1, p: 3 }}>
        <Toolbar />
        <Container maxWidth={false}>
          {children}
        </Container>
      </Box>
    </Box>
  )
}
