import React, { useEffect, useState } from 'react';
import { X, Check } from 'lucide-react';
import { apiClient } from '../../api/client';
import type { Document, PHIDetection } from '../../types';

interface ReviewModalProps {
    document: Document | null;
    onClose: () => void;
    onUpdate: () => void;
}

const ReviewModal: React.FC<ReviewModalProps> = ({ document, onClose, onUpdate }) => {
    const [detections, setDetections] = useState<PHIDetection[]>([]);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        if (document) {
            fetchDetections();
        }
    }, [document]);

    const fetchDetections = async () => {
        if (!document) return;
        setLoading(true);
        try {
            const res = await apiClient.get(`/documents/${document.id}/detections`);
            setDetections(res.data);
        } catch (error) {
            console.error("Failed to fetch detections");
        } finally {
            setLoading(false);
        }
    };

    const handleApproveAll = async () => {
        if (!document) return;
        try {
            const reviews = detections.map(d => ({
                detection_id: d.id,
                accepted: true
            }));
            await apiClient.post(`/documents/${document.id}/review`, reviews);
            onUpdate();
            onClose();
        } catch (error) {
            console.error("Failed to submit review");
        }
    };

    if (!document) return null;

    return (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full flex items-center justify-center z-50">
            <div className="relative bg-white rounded-lg shadow-xl w-full max-w-4xl max-h-[90vh] flex flex-col">
                {/* Header */}
                <div className="px-6 py-4 border-b border-gray-200 flex justify-between items-center">
                    <h3 className="text-lg font-medium text-gray-900">Review Detections: {document.filename}</h3>
                    <button onClick={onClose} className="text-gray-400 hover:text-gray-500">
                        <X className="w-6 h-6" />
                    </button>
                </div>

                {/* Content */}
                <div className="p-6 flex-1 overflow-y-auto">
                    {loading ? (
                        <div className="text-center py-10">Loading detections...</div>
                    ) : (
                        <div className="space-y-4">
                            <p className="text-sm text-gray-500 mb-4">
                                Review detected PHI entities below. Ensure all sensitive information is correctly identified.
                            </p>

                            <div className="border rounded-md overflow-hidden">
                                <table className="min-w-full divide-y divide-gray-200">
                                    <thead className="bg-gray-50">
                                        <tr>
                                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Entity Type</th>
                                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Detected Text</th>
                                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Confidence</th>
                                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                                        </tr>
                                    </thead>
                                    <tbody className="divide-y divide-gray-200">
                                        {detections.map((det) => (
                                            <tr key={det.id}>
                                                <td className="px-4 py-3 text-sm text-gray-900">{det.entity_type}</td>
                                                <td className="px-4 py-3 text-sm text-gray-900 font-mono bg-gray-50 rounded px-1">{det.original_text}</td>
                                                <td className="px-4 py-3 text-sm text-gray-500">{(det.confidence * 100).toFixed(1)}%</td>
                                                <td className="px-4 py-3 text-sm">
                                                    {det.reviewed ? (
                                                        <span className="text-green-600 flex items-center"><Check className="w-4 h-4 mr-1" /> Reviewed</span>
                                                    ) : (
                                                        <span className="text-yellow-600">Pending</span>
                                                    )}
                                                </td>
                                            </tr>
                                        ))}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    )}
                </div>

                {/* Footer */}
                <div className="px-6 py-4 border-t border-gray-200 bg-gray-50 flex justify-end">
                    <button
                        onClick={onClose}
                        className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 mr-3"
                    >
                        Cancel
                    </button>
                    <button
                        onClick={handleApproveAll}
                        className="px-4 py-2 bg-indigo-600 border border-transparent rounded-md text-sm font-medium text-white hover:bg-indigo-700"
                    >
                        Approve All & Finish
                    </button>
                </div>
            </div>
        </div>
    );
};

export default ReviewModal;
