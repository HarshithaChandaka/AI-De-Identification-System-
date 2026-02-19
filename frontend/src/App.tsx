
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { TenantProvider } from './contexts/TenantContext';
import MainLayout from './components/Layout/MainLayout';
import ProtectedRoute from './components/ProtectedRoute';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import Documents from './pages/Documents';
import Upload from './pages/Upload';
import AuditLogs from './pages/AuditLogs';
import Settings from './pages/Settings';
import TenantManagement from './pages/TenantManagement';
import PublicRegister from './pages/PublicRegister';



function App() {
  return (
    <AuthProvider>
      <TenantProvider>
        <Router>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<PublicRegister />} />

            <Route element={<ProtectedRoute />}>
              <Route element={<MainLayout />}>
                <Route path="/" element={<Dashboard />} />
                <Route path="/documents" element={<Documents />} />
                <Route path="/upload" element={<Upload />} />
                <Route path="/audit-logs" element={<AuditLogs />} />

                {/* Super Admin Routes */}
                <Route path="/tenants" element={<TenantManagement />} />

                {/* Admin Routes */}
                <Route path="/users" element={<Settings />} /> {/* Reusing Settings for now */}
                <Route path="/settings" element={<Settings />} />
              </Route>
            </Route>

            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Router>
      </TenantProvider>
    </AuthProvider>
  );
}

export default App;
