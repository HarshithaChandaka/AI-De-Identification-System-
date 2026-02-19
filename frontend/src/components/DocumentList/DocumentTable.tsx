import type { Document } from '../../types';
import StatusBadge from './StatusBadge';
import ActionButtons from './ActionButtons';
import { format } from 'date-fns';
import { FileText, Image as ImageIcon } from 'lucide-react';
import { Progress } from '@/components/ui/progress';

interface DocumentTableProps {
    documents: Document[];
    onReview: (doc: Document) => void;
    onDelete: (doc: Document) => void;
    isAdmin: boolean;
}

const DocumentTable = ({ documents, onReview, onDelete, isAdmin }: DocumentTableProps) => {
    const getFileIcon = (filename: string) => {
        const ext = filename.split('.').pop()?.toLowerCase();
        if (ext === 'pdf') {
            return (
                <div className="w-10 h-12 bg-red-500/20 rounded flex items-center justify-center border border-red-500/30">
                    <FileText className="w-6 h-6 text-red-400" />
                </div>
            );
        }
        if (['jpg', 'jpeg', 'png', 'gif'].includes(ext || '')) {
            return (
                <div className="w-10 h-12 bg-blue-500/20 rounded flex items-center justify-center border border-blue-500/30">
                    <ImageIcon className="w-6 h-6 text-blue-400" />
                </div>
            );
        }
        return (
            <div className="w-10 h-12 bg-slate-600/20 rounded flex items-center justify-center border border-slate-600/30">
                <FileText className="w-6 h-6 text-slate-400" />
            </div>
        );
    };

    const getFileSize = (bytes?: number) => {
        if (!bytes) return '-';
        if (bytes < 1024) return `${bytes} B`;
        if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
        return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
    };

    const getConfidenceColor = (confidence: number) => {
        if (confidence >= 0.9) return 'bg-emerald-500';
        if (confidence >= 0.7) return 'bg-yellow-500';
        return 'bg-orange-500';
    };

    return (
        <div className="overflow-x-auto">
            <table className="min-w-full">
                <thead className="border-b border-slate-700">
                    <tr>
                        <th scope="col" className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                            Filename
                        </th>
                        <th scope="col" className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                            Status
                        </th>
                        <th scope="col" className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                            Uploaded At
                        </th>
                        <th scope="col" className="px-6 py-4 text-left text-xs font-medium text-slate-400 uppercase tracking-wider">
                            Confidence
                        </th>
                        <th scope="col" className="px-6 py-4 text-right text-xs font-medium text-slate-400 uppercase tracking-wider">
                            Actions
                        </th>
                    </tr>
                </thead>
                <tbody className="divide-y divide-slate-700/50">
                    {documents.map((doc) => (
                        <tr key={doc.id} className="hover:bg-slate-700/20 transition-colors">
                            <td className="px-6 py-4">
                                <div className="flex items-center gap-3">
                                    {getFileIcon(doc.filename)}
                                    <div>
                                        <p className="text-sm font-medium text-white">{doc.filename}</p>
                                        <p className="text-xs text-slate-400">
                                            {getFileSize(doc.file_size)} • {doc.page_count || 1} {doc.page_count === 1 ? 'page' : 'pages'}
                                        </p>
                                    </div>
                                </div>
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap">
                                <StatusBadge status={doc.status} />
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-300">
                                {format(new Date(doc.created_at), 'MMM d, yyyy')}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap">
                                {doc.confidence_avg ? (
                                    <div className="flex items-center gap-3">
                                        <div className="flex-1 max-w-[120px]">
                                            <div className="w-full bg-slate-700 rounded-full h-2">
                                                <div
                                                    className={`h-2 rounded-full transition-all ${getConfidenceColor(doc.confidence_avg)}`}
                                                    style={{ width: `${doc.confidence_avg * 100}%` }}
                                                />
                                            </div>
                                        </div>
                                        <span className="text-sm font-semibold text-white min-w-[45px]">
                                            {(doc.confidence_avg * 100).toFixed(0)}%
                                        </span>
                                    </div>
                                ) : (
                                    <span className="text-sm text-slate-500">-</span>
                                )}
                            </td>
                            <td className="px-6 py-4 whitespace-nowrap text-right">
                                <ActionButtons
                                    document={doc}
                                    onReview={onReview}
                                    onDelete={onDelete}
                                    isAdmin={isAdmin}
                                />
                            </td>
                        </tr>
                    ))}
                    {documents.length === 0 && (
                        <tr>
                            <td colSpan={5} className="px-6 py-20 text-center">
                                <div className="flex flex-col items-center gap-3">
                                    <div className="w-16 h-16 rounded-full bg-slate-800 flex items-center justify-center">
                                        <FileText className="w-8 h-8 text-slate-600" />
                                    </div>
                                    <p className="text-slate-400">No documents found. Upload one to get started.</p>
                                </div>
                            </td>
                        </tr>
                    )}
                </tbody>
            </table>
        </div>
    );
};

export default DocumentTable;
