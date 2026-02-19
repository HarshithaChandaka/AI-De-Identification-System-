import { useState, useEffect } from 'react';
import { apiClient } from '../api/client';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Building2, Plus, Users, Clock, CheckCircle2, XCircle, Mail } from 'lucide-react';
import { InviteTenantModal } from '@/components/Tenants/InviteTenantModal';

interface Tenant {
    id: string;
    hospital_name: string;
    subdomain: string;
    created_at: string;
}

interface Invitation {
    id: string;
    email: string;
    role: string;
    status: string;
    token: string;
    expires_at: string;
    created_at: string;
}

const TenantManagement = () => {
    const [tenants, setTenants] = useState<Tenant[]>([]);
    const [invitations, setInvitations] = useState<Invitation[]>([]);
    const [loading, setLoading] = useState(true);
    const [showInviteModal, setShowInviteModal] = useState(false);

    useEffect(() => {
        fetchData();
    }, []);

    const fetchData = async () => {
        setLoading(true);

        // Fetch tenants
        try {
            const tenantsRes = await apiClient.get('/tenants/');
            console.log('Tenants response:', tenantsRes.data);
            setTenants(tenantsRes.data);
        } catch (error) {
            console.error('Failed to fetch tenants:', error);
        }

        // Fetch invitations
        try {
            const invitationsRes = await apiClient.get('/tenants/invitations');
            console.log('Invitations response:', invitationsRes.data);
            setInvitations(invitationsRes.data);
        } catch (error) {
            console.error('Failed to fetch invitations:', error);
        }

        setLoading(false);
    };

    const handleInviteSent = () => {
        setShowInviteModal(false);
        fetchData(); // Refresh data
    };

    const handleCopyLink = (token: string) => {
        const link = `${window.location.origin}/register?token=${token}`;
        navigator.clipboard.writeText(link);
        alert(`Registration link copied: ${link}`);
    };

    const handleCancelInvitation = async (invitationId: string) => {
        if (!confirm('Are you sure you want to cancel this invitation?')) return;

        try {
            await apiClient.delete(`/tenants/invitations/${invitationId}`);
            fetchData(); // Refresh data
        } catch (error) {
            console.error('Failed to cancel invitation:', error);
            alert('Failed to cancel invitation');
        }
    };

    const getStatusBadge = (status: string) => {
        const statusConfig = {
            PENDING: { className: 'bg-amber-500/20 text-amber-400 border-amber-500/30', icon: Clock },
            ACCEPTED: { className: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30', icon: CheckCircle2 },
            EXPIRED: { className: 'bg-slate-600/50 text-slate-300 border-slate-500/30', icon: XCircle },
            CANCELLED: { className: 'bg-red-500/20 text-red-400 border-red-500/30', icon: XCircle },
        };

        const config = statusConfig[status as keyof typeof statusConfig] || statusConfig.PENDING;
        const Icon = config.icon;

        return (
            <Badge className={config.className}>
                <Icon className="w-3 h-3 mr-1" />
                {status}
            </Badge>
        );
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleDateString('en-US', {
            year: 'numeric',
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    };

    const getTimeRemaining = (expiresAt: string) => {
        const now = new Date();
        const expiry = new Date(expiresAt);
        const diff = expiry.getTime() - now.getTime();

        if (diff <= 0) return 'Expired';

        const hours = Math.floor(diff / (1000 * 60 * 60));
        const days = Math.floor(hours / 24);

        if (days > 0) return `${days}d ${hours % 24}h remaining`;
        return `${hours}h remaining`;
    };

    const pendingInvitations = invitations.filter(inv => inv.status === 'PENDING');

    if (loading) {
        return (
            <div className="flex items-center justify-center h-64">
                <div className="text-slate-400">Loading...</div>
            </div>
        );
    }

    return (
        <div className="space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-bold text-white">Tenant Management</h1>
                    <p className="text-slate-400 mt-1">Manage hospital tenants and invitations</p>
                </div>
                <Button
                    onClick={() => setShowInviteModal(true)}
                    className="bg-orange-500 hover:bg-orange-600 text-white"
                >
                    <Plus className="w-4 h-4 mr-2" />
                    Invite Tenant
                </Button>
            </div>

            {/* Stats Cards */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center gap-4">
                        <div className="p-3 bg-orange-500/20 rounded-lg">
                            <Building2 className="w-6 h-6 text-orange-400" />
                        </div>
                        <div>
                            <p className="text-sm text-slate-400">Total Tenants</p>
                            <p className="text-2xl font-bold text-white">{tenants.length}</p>
                        </div>
                    </div>
                </Card>

                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center gap-4">
                        <div className="p-3 bg-amber-500/20 rounded-lg">
                            <Mail className="w-6 h-6 text-amber-400" />
                        </div>
                        <div>
                            <p className="text-sm text-slate-400">Pending Invitations</p>
                            <p className="text-2xl font-bold text-white">{pendingInvitations.length}</p>
                        </div>
                    </div>
                </Card>

                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center gap-4">
                        <div className="p-3 bg-emerald-500/20 rounded-lg">
                            <Users className="w-6 h-6 text-emerald-400" />
                        </div>
                        <div>
                            <p className="text-sm text-slate-400">Active Tenants</p>
                            <p className="text-2xl font-bold text-white">{tenants.length}</p>
                        </div>
                    </div>
                </Card>
            </div>

            {/* Pending Invitations */}
            {pendingInvitations.length > 0 && (
                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <h2 className="text-xl font-bold text-white mb-4">Pending Invitations</h2>
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-slate-700">
                                    <th className="text-left py-3 px-4 text-sm font-semibold text-slate-300">Email</th>
                                    <th className="text-left py-3 px-4 text-sm font-semibold text-slate-300">Role</th>
                                    <th className="text-left py-3 px-4 text-sm font-semibold text-slate-300">Sent</th>
                                    <th className="text-left py-3 px-4 text-sm font-semibold text-slate-300">Expires</th>
                                    <th className="text-left py-3 px-4 text-sm font-semibold text-slate-300">Status</th>
                                    <th className="text-right py-3 px-4 text-sm font-semibold text-slate-300">Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {pendingInvitations.map((invitation) => (
                                    <tr key={invitation.id} className="border-b border-slate-700/50 hover:bg-slate-700/30">
                                        <td className="py-3 px-4 text-sm text-slate-300">{invitation.email}</td>
                                        <td className="py-3 px-4 text-sm text-slate-300">{invitation.role}</td>
                                        <td className="py-3 px-4 text-sm text-slate-400">{formatDate(invitation.created_at)}</td>
                                        <td className="py-3 px-4 text-sm text-amber-400">{getTimeRemaining(invitation.expires_at)}</td>
                                        <td className="py-3 px-4">{getStatusBadge(invitation.status)}</td>
                                        <td className="py-3 px-4 text-right space-x-2">
                                            <Button
                                                variant="outline"
                                                size="sm"
                                                onClick={() => handleCopyLink(invitation.token)}
                                                className="text-blue-400 hover:text-blue-300 border-blue-500/30 hover:bg-blue-500/10"
                                            >
                                                Link
                                            </Button>
                                            <Button
                                                variant="ghost"
                                                size="sm"
                                                onClick={() => handleCancelInvitation(invitation.id)}
                                                className="text-red-400 hover:text-red-300 hover:bg-red-500/10"
                                            >
                                                Cancel
                                            </Button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </Card>
            )}

            {/* Tenants List */}
            <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                <h2 className="text-xl font-bold text-white mb-4">All Tenants</h2>
                <div className="overflow-x-auto">
                    <table className="w-full">
                        <thead>
                            <tr className="border-b border-slate-700">
                                <th className="text-left py-3 px-4 text-sm font-semibold text-slate-300">Hospital Name</th>
                                <th className="text-left py-3 px-4 text-sm font-semibold text-slate-300">Subdomain</th>
                                <th className="text-left py-3 px-4 text-sm font-semibold text-slate-300">Created</th>
                                <th className="text-right py-3 px-4 text-sm font-semibold text-slate-300">Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {tenants.map((tenant) => (
                                <tr key={tenant.id} className="border-b border-slate-700/50 hover:bg-slate-700/30">
                                    <td className="py-3 px-4">
                                        <div className="flex items-center gap-2">
                                            <Building2 className="w-4 h-4 text-orange-400" />
                                            <span className="text-sm font-medium text-white">{tenant.hospital_name}</span>
                                        </div>
                                    </td>
                                    <td className="py-3 px-4 text-sm text-slate-300">{tenant.subdomain}</td>
                                    <td className="py-3 px-4 text-sm text-slate-400">{formatDate(tenant.created_at)}</td>
                                    <td className="py-3 px-4 text-right">
                                        <Badge className="bg-emerald-500/20 text-emerald-400 border-emerald-500/30">
                                            Active
                                        </Badge>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </Card>

            {/* Invite Modal */}
            <InviteTenantModal
                open={showInviteModal}
                onClose={() => setShowInviteModal(false)}
                onSuccess={handleInviteSent}
            />
        </div>
    );
};

export default TenantManagement;
