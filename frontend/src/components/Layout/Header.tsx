import { useAuth } from '../../contexts/AuthContext';
import { useTenant } from '../../contexts/TenantContext';
import { LogOut, Bell } from 'lucide-react';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';

const Header = () => {
    const { user, logout } = useAuth();
    const { tenant } = useTenant();

    const getInitials = () => {
        if (user?.first_name && user?.last_name) {
            return `${user.first_name[0]}${user.last_name[0]}`.toUpperCase();
        }
        return user?.email?.[0].toUpperCase() || 'U';
    };

    return (
        <header className="h-16 bg-slate-900 border-b border-slate-800 flex items-center justify-between px-6">
            <div className="flex items-center">
                <h2 className="text-lg font-semibold text-slate-200">
                    {tenant?.hospital_name || 'Memorial Hospital'}
                </h2>
            </div>

            <div className="flex items-center gap-4">
                {/* Notifications */}
                <Button variant="ghost" size="icon" className="relative text-slate-400 hover:text-white hover:bg-slate-800">
                    <Bell className="w-5 h-5" />
                    <Badge className="absolute -top-1 -right-1 w-5 h-5 p-0 flex items-center justify-center bg-orange-500 text-white text-xs border-0">
                        3
                    </Badge>
                </Button>

                {/* User Info */}
                <div className="flex items-center gap-3">
                    <div className="text-right">
                        <p className="text-sm font-medium text-white">
                            {user?.first_name} {user?.last_name || user?.email}
                        </p>
                        <p className="text-xs text-slate-400 capitalize">{user?.role}</p>
                    </div>

                    <Avatar className="w-10 h-10 border-2 border-orange-500/30">
                        <AvatarFallback className="bg-gradient-to-br from-orange-400 to-orange-600 text-white font-semibold">
                            {getInitials()}
                        </AvatarFallback>
                    </Avatar>
                </div>

                {/* Logout */}
                <Button
                    onClick={logout}
                    variant="ghost"
                    size="icon"
                    className="text-slate-400 hover:text-red-400 hover:bg-slate-800"
                    title="Logout"
                >
                    <LogOut className="w-5 h-5" />
                </Button>
            </div>
        </header>
    );
};

export default Header;
