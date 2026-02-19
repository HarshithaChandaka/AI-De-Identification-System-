import { useEffect, useState } from 'react';
import { apiClient } from '../api/client';
import { format } from 'date-fns';
import { Download, Shield, Filter } from 'lucide-react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';

interface AuditLog {
    id: string;
    action: string;
    user_id: string;
    created_at: string;
    phi_summary?: Record<string, unknown>;
}

const AuditLogs = () => {
    const [logs, setLogs] = useState<AuditLog[]>([]);
    const [loading, setLoading] = useState(true);
    const [actionFilter, setActionFilter] = useState('');

    const fetchLogs = async () => {
        try {
            setLoading(true);
            const params: Record<string, string> = {};
            if (actionFilter) params.action = actionFilter;
            const res = await apiClient.get('/audit-logs/', { params });
            setLogs(res.data);
        } catch (error) {
            console.error("Failed to fetch audit logs", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchLogs();
    }, [actionFilter]);

    const handleExport = () => {
        const csvContent = "data:text/csv;charset=utf-8,"
            + "Timestamp,Action,User ID,Details\n"
            + logs.map(row => `${row.created_at},${row.action},${row.user_id},"${JSON.stringify(row.phi_summary || {}).replace(/"/g, '""')}"`).join("\n");

        const encodedUri = encodeURI(csvContent);
        const link = document.createElement("a");
        link.setAttribute("href", encodedUri);
        link.setAttribute("download", "audit_logs.csv");
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    };

    const getActionBadge = (action: string) => {
        const styles: Record<string, string> = {
            'DOCUMENT_PROCESSED': 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
            'DOCUMENT_DOWNLOAD': 'bg-blue-500/20 text-blue-400 border-blue-500/30',
            'USER_LOGIN': 'bg-purple-500/20 text-purple-400 border-purple-500/30',
        };
        return styles[action] || 'bg-slate-600/20 text-slate-300 border-slate-600/30';
    };

    return (
        <div className="space-y-6 p-6">
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-slate-800 flex items-center justify-center">
                        <Shield className="w-6 h-6 text-orange-400" />
                    </div>
                    <h1 className="text-3xl font-bold text-white">Audit Logs</h1>
                </div>
                <Button onClick={handleExport} className="bg-orange-500 hover:bg-orange-600 text-white">
                    <Download className="w-4 h-4 mr-2" />
                    Export CSV
                </Button>
            </div>

            <Card className="bg-slate-800/50 border-slate-700/50 p-4">
                <div className="flex items-center gap-2">
                    <Filter className="w-5 h-5 text-slate-400" />
                    <select
                        className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-orange-500"
                        value={actionFilter}
                        onChange={(e) => setActionFilter(e.target.value)}
                    >
                        <option value="">All Actions</option>
                        <option value="DOCUMENT_PROCESSED">Document Processed</option>
                        <option value="DOCUMENT_DOWNLOAD">Document Downloaded</option>
                        <option value="USER_LOGIN">User Login</option>
                    </select>
                </div>
            </Card>

            <Card className="bg-slate-800/50 border-slate-700/50 overflow-hidden">
                <div className="overflow-x-auto">
                    <table className="min-w-full">
                        <thead className="border-b border-slate-700">
                            <tr>
                                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">Timestamp</th>
                                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">Action</th>
                                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">User ID</th>
                                <th className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">Details</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-700/50">
                            {loading ? (
                                <tr><td colSpan={4} className="px-6 py-10 text-center text-slate-400">Loading...</td></tr>
                            ) : logs.map((log) => (
                                <tr key={log.id} className="hover:bg-slate-700/20 transition-colors">
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-300">
                                        {format(new Date(log.created_at), 'MMM d, yyyy HH:mm:ss')}
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap">
                                        <Badge className={getActionBadge(log.action)}>
                                            {log.action.replace(/_/g, ' ')}
                                        </Badge>
                                    </td>
                                    <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-400 font-mono text-xs">
                                        {log.user_id}
                                    </td>
                                    <td className="px-6 py-4 text-sm text-slate-400 truncate max-w-xs">
                                        {JSON.stringify(log.phi_summary)}
                                    </td>
                                </tr>
                            ))}
                            {!loading && logs.length === 0 && (
                                <tr><td colSpan={4} className="px-6 py-10 text-center text-slate-400">No logs found.</td></tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </Card>
        </div>
    );
};

export default AuditLogs;
