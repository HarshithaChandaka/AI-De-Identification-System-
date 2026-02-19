import { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { apiClient } from '../api/client';
import { useAuth } from '../contexts/AuthContext';
import { Card } from '@/components/ui/card';
import { Building2, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';

interface InvitationData {
    valid: boolean;
    email: string;
    role: string;
    message: string;
}

const PublicRegister = () => {
    const [searchParams] = useSearchParams();
    const navigate = useNavigate();
    const { login } = useAuth();
    const token = searchParams.get('token');

    const [validating, setValidating] = useState(true);
    const [invitationData, setInvitationData] = useState<InvitationData | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');
    const [success, setSuccess] = useState(false);

    const [formData, setFormData] = useState({
        hospitalName: '',
        subdomain: '',
        adminPassword: '',
        confirmPassword: '',
        adminFirstName: '',
        adminLastName: '',
        complianceEmail: ''
    });

    useEffect(() => {
        if (!token) {
            setError('Invalid invitation link');
            setValidating(false);
            return;
        }

        validateToken();
    }, [token]);

    const validateToken = async () => {
        try {
            const response = await apiClient.get(`/public/invitations/${token}`);
            const data = response.data;

            if (!data.valid) {
                setError(data.message || 'Invalid or expired invitation');
            } else {
                setInvitationData(data);
            }
        } catch (err: any) {
            setError('Failed to validate invitation');
        } finally {
            setValidating(false);
        }
    };

    const generateSubdomain = (hospitalName: string) => {
        return hospitalName
            .toLowerCase()
            .replace(/[^a-z0-9\s-]/g, '')
            .replace(/\s+/g, '-')
            .replace(/-+/g, '-')
            .substring(0, 50);
    };

    const handleHospitalNameChange = (name: string) => {
        setFormData(prev => ({
            ...prev,
            hospitalName: name,
            subdomain: generateSubdomain(name)
        }));
    };

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        setError('');

        if (formData.adminPassword !== formData.confirmPassword) {
            setError('Passwords do not match');
            return;
        }

        if (formData.adminPassword.length < 8) {
            setError('Password must be at least 8 characters long');
            return;
        }

        setLoading(true);

        try {
            const response = await apiClient.post('/public/register', {
                token,
                hospital_name: formData.hospitalName,
                subdomain: formData.subdomain,
                admin_password: formData.adminPassword,
                admin_first_name: formData.adminFirstName,
                admin_last_name: formData.adminLastName,
                ...(formData.complianceEmail && { compliance_email: formData.complianceEmail })
            });

            const { token: authToken, user } = response.data;
            login(authToken.access_token, user);

            setSuccess(true);
            setTimeout(() => {
                navigate('/');
            }, 1500);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Registration failed');
        } finally {
            setLoading(false);
        }
    };

    if (validating) {
        return (
            <div className="min-h-screen bg-slate-950 flex items-center justify-center p-4">
                <div className="text-center">
                    <Loader2 className="w-12 h-12 text-orange-400 animate-spin mx-auto mb-4" />
                    <p className="text-slate-400">Validating invitation...</p>
                </div>
            </div>
        );
    }

    if (error && !invitationData) {
        return (
            <div className="min-h-screen bg-slate-950 flex items-center justify-center p-4">
                <Card className="bg-slate-800 border-slate-700 p-8 max-w-md w-full text-center">
                    <AlertCircle className="w-16 h-16 text-red-400 mx-auto mb-4" />
                    <h2 className="text-2xl font-bold text-white mb-2">Invalid Invitation</h2>
                    <p className="text-slate-400 mb-6">{error}</p>
                    <button
                        onClick={() => navigate('/login')}
                        className="px-6 py-2 bg-orange-500 hover:bg-orange-600 text-white rounded-lg font-medium transition-colors"
                    >
                        Go to Login
                    </button>
                </Card>
            </div>
        );
    }

    if (success) {
        return (
            <div className="min-h-screen bg-slate-950 flex items-center justify-center p-4">
                <Card className="bg-slate-800 border-slate-700 p-8 max-w-md w-full text-center">
                    <CheckCircle2 className="w-16 h-16 text-emerald-400 mx-auto mb-4" />
                    <h2 className="text-2xl font-bold text-white mb-2">Registration Successful!</h2>
                    <p className="text-slate-400 mb-6">
                        Your hospital tenant has been created. Redirecting to dashboard...
                    </p>
                </Card>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-slate-950 flex items-center justify-center p-4">
            <Card className="bg-slate-800 border-slate-700 p-8 max-w-2xl w-full">
                {/* Header */}
                <div className="text-center mb-8">
                    <div className="inline-flex items-center justify-center w-16 h-16 bg-orange-500/20 rounded-full mb-4">
                        <Building2 className="w-8 h-8 text-orange-400" />
                    </div>
                    <h1 className="text-3xl font-bold text-white mb-2">Complete Your Registration</h1>
                    <p className="text-slate-400">
                        Set up your hospital tenant on MediDeID Platform
                    </p>
                </div>

                {/* Invitation Info */}
                <div className="bg-slate-900 border border-slate-700 rounded-lg p-4 mb-6">
                    <p className="text-sm text-slate-400">
                        <strong className="text-white">Email:</strong> {invitationData?.email}
                    </p>
                    <p className="text-sm text-slate-400 mt-1">
                        <strong className="text-white">Role:</strong> {invitationData?.role}
                    </p>
                </div>

                {/* Form */}
                <form onSubmit={handleSubmit} className="space-y-6">
                    {error && (
                        <div className="bg-red-500/10 border border-red-500/30 text-red-400 px-4 py-3 rounded-lg text-sm">
                            {error}
                        </div>
                    )}

                    {/* Hospital Information */}
                    <div className="space-y-4">
                        <h3 className="text-lg font-semibold text-white">Hospital Information</h3>

                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">
                                Hospital Name <span className="text-red-400">*</span>
                            </label>
                            <input
                                type="text"
                                value={formData.hospitalName}
                                onChange={(e) => handleHospitalNameChange(e.target.value)}
                                required
                                placeholder="General Hospital"
                                className="w-full px-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                            />
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">
                                Subdomain <span className="text-red-400">*</span>
                            </label>
                            <div className="flex items-center gap-2">
                                <input
                                    type="text"
                                    value={formData.subdomain}
                                    onChange={(e) => setFormData(prev => ({ ...prev, subdomain: e.target.value }))}
                                    required
                                    placeholder="general-hospital"
                                    className="flex-1 px-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                                />
                                <span className="text-slate-400">.medideid.com</span>
                            </div>
                            <p className="text-xs text-slate-500 mt-1">
                                This will be your unique identifier
                            </p>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">
                                Compliance Email (Optional)
                            </label>
                            <input
                                type="email"
                                value={formData.complianceEmail}
                                onChange={(e) => setFormData(prev => ({ ...prev, complianceEmail: e.target.value }))}
                                placeholder="compliance@hospital.com"
                                className="w-full px-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                            />
                        </div>
                    </div>

                    {/* Admin Information */}
                    <div className="space-y-4">
                        <h3 className="text-lg font-semibold text-white">Admin Account</h3>

                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <label className="block text-sm font-medium text-slate-300 mb-2">
                                    First Name
                                </label>
                                <input
                                    type="text"
                                    value={formData.adminFirstName}
                                    onChange={(e) => setFormData(prev => ({ ...prev, adminFirstName: e.target.value }))}
                                    placeholder="John"
                                    className="w-full px-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-slate-300 mb-2">
                                    Last Name
                                </label>
                                <input
                                    type="text"
                                    value={formData.adminLastName}
                                    onChange={(e) => setFormData(prev => ({ ...prev, adminLastName: e.target.value }))}
                                    placeholder="Doe"
                                    className="w-full px-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">
                                Password <span className="text-red-400">*</span>
                            </label>
                            <input
                                type="password"
                                value={formData.adminPassword}
                                onChange={(e) => setFormData(prev => ({ ...prev, adminPassword: e.target.value }))}
                                required
                                placeholder="••••••••"
                                className="w-full px-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                            />
                            <p className="text-xs text-slate-500 mt-1">
                                Minimum 8 characters
                            </p>
                        </div>

                        <div>
                            <label className="block text-sm font-medium text-slate-300 mb-2">
                                Confirm Password <span className="text-red-400">*</span>
                            </label>
                            <input
                                type="password"
                                value={formData.confirmPassword}
                                onChange={(e) => setFormData(prev => ({ ...prev, confirmPassword: e.target.value }))}
                                required
                                placeholder="••••••••"
                                className="w-full px-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                            />
                        </div>
                    </div>

                    {/* Submit Button */}
                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full px-6 py-3 bg-orange-500 hover:bg-orange-600 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
                    >
                        {loading ? (
                            <>
                                <Loader2 className="w-5 h-5 animate-spin" />
                                Creating Tenant...
                            </>
                        ) : (
                            'Complete Registration'
                        )}
                    </button>
                </form>
            </Card>
        </div>
    );
};

export default PublicRegister;
