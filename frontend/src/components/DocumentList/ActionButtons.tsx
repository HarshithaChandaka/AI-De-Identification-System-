import { Download, Eye, Trash2, MoreHorizontal } from 'lucide-react';
import { apiClient } from '../../api/client';
import type { Document } from '../../types';
import { Button } from '@/components/ui/button';

interface ActionButtonsProps {
    document: Document;
    onReview: (doc: Document) => void;
    onDelete: (doc: Document) => void;
    isAdmin: boolean;
}

const ActionButtons = ({ document, onReview, onDelete, isAdmin }: ActionButtonsProps) => {

    const handleDownload = async () => {
        try {
            const response = await apiClient.get(`/documents/${document.id}/download`);
            const { url } = response.data;
            window.open(url, '_blank');
        } catch (error) {
            console.error("Download failed", error);
            alert("Failed to get download link");
        }
    };

    return (
        <div className="flex items-center gap-2">
            {document.status === 'completed' && (
                <Button
                    onClick={handleDownload}
                    variant="ghost"
                    size="icon"
                    className="text-slate-400 hover:text-white hover:bg-slate-700"
                    title="Download Redacted"
                >
                    <Download className="w-4 h-4" />
                </Button>
            )}

            {isAdmin && document.needs_review && (
                <Button
                    onClick={() => onReview(document)}
                    variant="ghost"
                    size="icon"
                    className="text-slate-400 hover:text-orange-400 hover:bg-orange-500/10"
                    title="Review Detections"
                >
                    <Eye className="w-4 h-4" />
                </Button>
            )}

            {isAdmin && (
                <Button
                    onClick={() => onDelete(document)}
                    variant="ghost"
                    size="icon"
                    className="text-slate-400 hover:text-red-400 hover:bg-red-500/10"
                    title="Delete"
                >
                    <Trash2 className="w-4 h-4" />
                </Button>
            )}

            <Button
                variant="ghost"
                size="icon"
                className="text-slate-400 hover:text-white hover:bg-slate-700"
                title="More actions"
            >
                <MoreHorizontal className="w-4 h-4" />
            </Button>
        </div>
    );
};

export default ActionButtons;
