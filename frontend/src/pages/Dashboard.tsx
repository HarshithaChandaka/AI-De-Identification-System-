import { useEffect, useState } from 'react';
import { apiClient } from '../api/client';
import { Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { StatCard } from '../components/Dashboard/StatCard';
import { Card } from '@/components/ui/card';
import { useAuth } from '../contexts/AuthContext';

interface DashboardStats {
    total_documents: number;
    total_phi_detected: number;
    avg_confidence: number;
    pending_reviews: number;
    status_distribution: { name: string; value: number }[];
    entity_distribution: { name: string; value: number }[];
}

const COLORS = ['#fb923c', '#60a5fa', '#34d399', '#fbbf24', '#a78bfa', '#f472b6'];

const Dashboard = () => {
    const [stats, setStats] = useState<DashboardStats | null>(null);
    const [loading, setLoading] = useState(true);
    const { user } = useAuth();

    const fetchStats = async () => {
        try {
            const res = await apiClient.get('/dashboard/stats');
            setStats(res.data);
        } catch (error) {
            console.error("Failed to fetch stats", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchStats();
        const interval = setInterval(fetchStats, 30000);
        return () => clearInterval(interval);
    }, []);

    const getGreeting = () => {
        const hour = new Date().getHours();
        if (hour < 12) return "Good morning";
        if (hour < 18) return "Good afternoon";
        return "Good evening";
    };

    const getUserName = () => {
        if (user?.first_name && user?.last_name) {
            return `${user.first_name} ${user.last_name}`;
        }
        return user?.email?.split('@')[0] || 'User';
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center h-96">
                <div className="text-slate-400">Loading dashboard...</div>
            </div>
        );
    }

    if (!stats) {
        return (
            <div className="flex items-center justify-center h-96">
                <div className="text-slate-400">Failed to load stats.</div>
            </div>
        );
    }

    return (
        <div className="space-y-6 p-6">
            {/* Hero Section */}
            <Card className="bg-gradient-to-br from-slate-800 to-slate-900 border-slate-700/50 p-8">
                <h1 className="text-3xl font-bold text-white mb-2">
                    {getGreeting()}, {getUserName()} 👋
                </h1>
                <p className="text-slate-400 mb-6">Here's your de-identification activity for today</p>

                <div className="grid grid-cols-3 gap-8">
                    <div>
                        <p className="text-sm text-slate-400 mb-1">Documents today</p>
                        <p className="text-4xl font-bold text-orange-400">{stats.total_documents}</p>
                    </div>
                    <div>
                        <p className="text-sm text-slate-400 mb-1">PHI detected</p>
                        <p className="text-4xl font-bold text-orange-400">{stats.total_phi_detected}</p>
                    </div>
                    <div>
                        <p className="text-sm text-slate-400 mb-1">Avg confidence</p>
                        <p className="text-4xl font-bold text-orange-400">{Math.round(stats.avg_confidence)}%</p>
                    </div>
                </div>
            </Card>

            {/* Stats Cards Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
                <StatCard
                    icon="📄"
                    label="Total Documents"
                    value={stats.total_documents.toLocaleString()}
                    trend={{ value: 12, label: "from last month" }}
                />
                <StatCard
                    icon="🔍"
                    label="PHI Detected"
                    value={stats.total_phi_detected.toLocaleString()}
                    trend={{ value: 8, label: "from last month" }}
                />
                <StatCard
                    icon="⭐"
                    label="Avg Confidence"
                    value={`${Math.round(stats.avg_confidence)}%`}
                    trend={{ value: 2, label: "from last month" }}
                />
                <StatCard
                    icon="⏳"
                    label="Pending Review"
                    value={stats.pending_reviews}
                    badge={stats.pending_reviews > 5 ? { text: `${Math.min(stats.pending_reviews, 10)} urgent`, variant: "destructive" } : undefined}
                />
            </div>

            {/* Charts Section */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* PHI by Type */}
                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center justify-between mb-6">
                        <h2 className="text-xl font-bold text-white">PHI by Type</h2>
                        <span className="text-sm text-slate-400">Last 30 days</span>
                    </div>
                    {stats.entity_distribution.length > 0 ? (
                        <div className="space-y-4">
                            {stats.entity_distribution.map((item, index) => {
                                const total = stats.entity_distribution.reduce((sum, i) => sum + i.value, 0);
                                const percentage = Math.round((item.value / total) * 100);
                                return (
                                    <div key={item.name}>
                                        <div className="flex items-center justify-between mb-2">
                                            <span className="text-sm text-slate-300 capitalize">{item.name}</span>
                                            <span className="text-sm font-semibold text-white">{percentage}%</span>
                                        </div>
                                        <div className="w-full bg-slate-700 rounded-full h-2">
                                            <div
                                                className="h-2 rounded-full transition-all"
                                                style={{
                                                    width: `${percentage}%`,
                                                    backgroundColor: COLORS[index % COLORS.length]
                                                }}
                                            />
                                        </div>
                                    </div>
                                );
                            })}
                        </div>
                    ) : (
                        <div className="text-center text-slate-500 py-8">No PHI data available</div>
                    )}
                </Card>

                {/* Document Status Distribution */}
                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center justify-between mb-6">
                        <h2 className="text-xl font-bold text-white">Document Status</h2>
                    </div>
                    {stats.status_distribution.length > 0 ? (
                        <ResponsiveContainer width="100%" height={250}>
                            <PieChart>
                                <Pie
                                    data={stats.status_distribution}
                                    cx="50%"
                                    cy="50%"
                                    labelLine={false}
                                    label={({ name, percent }) => `${name}: ${(percent ? (percent * 100).toFixed(0) : 0)}%`}
                                    outerRadius={80}
                                    fill="#8884d8"
                                    dataKey="value"
                                >
                                    {stats.status_distribution.map((_, index) => (
                                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                    ))}
                                </Pie>
                                <Tooltip
                                    contentStyle={{
                                        backgroundColor: '#1e293b',
                                        border: '1px solid #334155',
                                        borderRadius: '8px',
                                        color: '#fff'
                                    }}
                                />
                            </PieChart>
                        </ResponsiveContainer>
                    ) : (
                        <div className="text-center text-slate-500 py-8">No status data available</div>
                    )}
                </Card>
            </div>


        </div>
    );
};

export default Dashboard;
