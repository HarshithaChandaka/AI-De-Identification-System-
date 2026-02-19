import { NavLink } from 'react-router-dom';
import { LayoutDashboard, FileText, Upload, Settings, Users, Shield, Building2 } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { cn } from '@/lib/utils';

const Sidebar = () => {
    const { user } = useAuth();
    const isAdmin = user?.role === 'Admin' || user?.role === 'Super Admin';
    const isSuperAdmin = user?.role === 'Super Admin';

    const navItems = [
        { to: '/', icon: LayoutDashboard, label: 'Dashboard' },
        { to: '/documents', icon: FileText, label: 'Documents' },
        { to: '/upload', icon: Upload, label: 'Upload New' },
    ];

    if (isSuperAdmin) {
        navItems.push({ to: '/tenants', icon: Building2, label: 'Tenant Management' });
    }

    if (isAdmin) {
        navItems.push({ to: '/audit-logs', icon: Shield, label: 'Audit Logs' });
        navItems.push({ to: '/users', icon: Users, label: 'User Management' });
        navItems.push({ to: '/settings', icon: Settings, label: 'Settings' });
    }

    return (
        <div className="flex flex-col w-64 bg-slate-900 border-r border-slate-800 min-h-screen">
            <div className="flex items-center gap-3 px-6 h-16 border-b border-slate-800">
                <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-orange-400 to-orange-600 flex items-center justify-center">
                    <span className="text-xl">🏥</span>
                </div>
                <span className="font-bold text-lg text-white">MediDeID</span>
            </div>
            <nav className="flex-1 px-4 py-6 space-y-1">
                {navItems.map((item) => (
                    <NavLink
                        key={item.to}
                        to={item.to}
                        className={({ isActive }) =>
                            cn(
                                "flex items-center px-4 py-3 rounded-lg transition-all group",
                                isActive
                                    ? "bg-orange-500/10 text-orange-400 border border-orange-500/20"
                                    : "text-slate-400 hover:bg-slate-800 hover:text-white"
                            )
                        }
                    >
                        <item.icon className="w-5 h-5 mr-3" />
                        <span className="font-medium">{item.label}</span>
                    </NavLink>
                ))}
            </nav>
            <div className="p-4 border-t border-slate-800">
                <div className="text-xs text-slate-500">
                    v1.0.0 • Medical De-ID
                </div>
            </div>
        </div>
    );
};

export default Sidebar;
