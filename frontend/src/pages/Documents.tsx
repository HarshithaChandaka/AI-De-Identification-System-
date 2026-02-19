import { useEffect, useState } from 'react';
import { Search, Upload as UploadIcon, Calendar } from 'lucide-react';
import { Link } from 'react-router-dom';
import { apiClient } from '../api/client';
import type { Document } from '../types';
import DocumentTable from '../components/DocumentList/DocumentTable';
import ReviewModal from '../components/ReviewQueue/ReviewModal';
import { useAuth } from '../contexts/AuthContext';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

const Documents = () => {
    const { user } = useAuth();
    const [documents, setDocuments] = useState<Document[]>([]);
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [statusFilter, setStatusFilter] = useState<string>('');

    const [selectedDoc, setSelectedDoc] = useState<Document | null>(null);
    const [isReviewOpen, setIsReviewOpen] = useState(false);

    const fetchDocuments = async () => {
        try {
            setLoading(true);
            const params: Record<string, string> = {};
            if (statusFilter) params.status = statusFilter;

            const response = await apiClient.get('/documents/', { params });
            setDocuments(response.data);
        } catch (error) {
            console.error("Failed to fetch documents", error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchDocuments();
        const interval = setInterval(() => {
            if (documents.some(d => d.status === 'processing')) {
                fetchDocuments();
            }
        }, 10000);
        return () => clearInterval(interval);
    }, [statusFilter]);

    const filteredDocs = documents.filter(doc =>
        doc.filename.toLowerCase().includes(searchTerm.toLowerCase())
    );

    const handleReview = (doc: Document) => {
        setSelectedDoc(doc);
        setIsReviewOpen(true);
    };

    const handleDelete = async (doc: Document) => {
        if (confirm(`Are you sure you want to delete ${doc.filename}?`)) {
            try {
                await apiClient.delete(`/documents/${doc.id}`);
                fetchDocuments();
            } catch (error) {
                alert("Failed to delete document");
            }
        }
    };

    const handleReviewClose = () => {
        setIsReviewOpen(false);
        setSelectedDoc(null);
    };

    const handleReviewUpdate = () => {
        fetchDocuments();
    };

    // Calculate stats
    const stats = {
        total: documents.length,
        completed: documents.filter(d => d.status === 'completed').length,
        processing: documents.filter(d => d.status === 'processing').length,
        needsReview: documents.filter(d => d.status === 'uploaded').length,
    };

    const filterTabs = [
        { label: 'All', value: '', count: stats.total },
        { label: 'Completed', value: 'completed', count: stats.completed },
        { label: 'Processing', value: 'processing', count: stats.processing },
        { label: 'Review', value: 'uploaded', count: stats.needsReview },
        { label: 'Failed', value: 'failed', count: documents.filter(d => d.status === 'failed').length },
    ];

    return (
        <div className="space-y-6 p-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-lg bg-slate-800 flex items-center justify-center">
                        <span className="text-2xl">📄</span>
                    </div>
                    <h1 className="text-3xl font-bold text-white">Documents</h1>
                </div>
                <Link to="/upload">
                    <Button className="bg-orange-500 hover:bg-orange-600 text-white">
                        <UploadIcon className="w-4 h-4 mr-2" />
                        Upload New
                    </Button>
                </Link>
            </div>

            {/* Stats Cards */}
            <div className="grid grid-cols-4 gap-4">
                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center gap-3">
                        <div className="text-4xl">📄</div>
                        <div>
                            <p className="text-sm text-slate-400">Total Documents</p>
                            <p className="text-3xl font-bold text-white">{stats.total.toLocaleString()}</p>
                        </div>
                    </div>
                </Card>

                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center gap-3">
                        <div className="text-4xl">✅</div>
                        <div>
                            <p className="text-sm text-slate-400">Completed</p>
                            <p className="text-3xl font-bold text-white">{stats.completed.toLocaleString()}</p>
                        </div>
                    </div>
                </Card>

                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center gap-3">
                        <div className="text-4xl">⏳</div>
                        <div>
                            <p className="text-sm text-slate-400">Processing</p>
                            <p className="text-3xl font-bold text-white">{stats.processing.toLocaleString()}</p>
                        </div>
                    </div>
                </Card>

                <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                    <div className="flex items-center gap-3">
                        <div className="text-4xl">⚠️</div>
                        <div>
                            <p className="text-sm text-slate-400">Needs Review</p>
                            <p className="text-3xl font-bold text-white">{stats.needsReview.toLocaleString()}</p>
                        </div>
                    </div>
                </Card>
            </div>

            {/* Search and Filters */}
            <Card className="bg-slate-800/50 border-slate-700/50 p-6">
                <div className="flex items-center gap-4 mb-6">
                    <div className="relative flex-1">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400" />
                        <input
                            type="text"
                            placeholder="Search files..."
                            className="w-full pl-10 pr-4 py-2 bg-slate-900 border border-slate-700 rounded-lg text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-orange-500 focus:border-transparent"
                            value={searchTerm}
                            onChange={(e) => setSearchTerm(e.target.value)}
                        />
                    </div>
                    <div className="flex items-center gap-2 text-slate-400">
                        <Calendar className="w-5 h-5" />
                        <select className="bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-white focus:outline-none focus:ring-2 focus:ring-orange-500">
                            <option>Last 30 days</option>
                            <option>Last 7 days</option>
                            <option>Last 24 hours</option>
                        </select>
                    </div>
                </div>

                {/* Filter Tabs */}
                <div className="flex items-center gap-2">
                    {filterTabs.map((tab) => (
                        <button
                            key={tab.value}
                            onClick={() => setStatusFilter(tab.value)}
                            className={cn(
                                "px-4 py-2 rounded-lg font-medium transition-all",
                                statusFilter === tab.value
                                    ? "bg-orange-500 text-white"
                                    : "bg-slate-700/50 text-slate-300 hover:bg-slate-700"
                            )}
                        >
                            {tab.label}
                        </button>
                    ))}
                </div>
            </Card>

            {/* Documents Table */}
            <Card className="bg-slate-800/50 border-slate-700/50 overflow-hidden">
                {loading ? (
                    <div className="text-center py-20 text-slate-400">Loading documents...</div>
                ) : (
                    <DocumentTable
                        documents={filteredDocs}
                        onReview={handleReview}
                        onDelete={handleDelete}
                        isAdmin={user?.role === 'Admin' || user?.role === 'Super Admin'}
                    />
                )}
            </Card>

            {/* Review Modal */}
            {isReviewOpen && (
                <ReviewModal
                    document={selectedDoc}
                    onClose={handleReviewClose}
                    onUpdate={handleReviewUpdate}
                />
            )}
        </div>
    );
};

export default Documents;
