import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { UploadCloud, AlertCircle, FileText } from 'lucide-react';
import { apiClient } from '../../api/client';
import { useNavigate } from 'react-router-dom';
import { cn } from '@/lib/utils';

const FileUploader = () => {
    const navigate = useNavigate();
    const [uploading, setUploading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const onDrop = useCallback(async (acceptedFiles: File[]) => {
        if (acceptedFiles.length === 0) return;

        const file = acceptedFiles[0];
        if (file.size > 50 * 1024 * 1024) {
            setError("File size exceeds 50MB limit.");
            return;
        }

        setUploading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            await apiClient.post('/documents/upload', formData, {
                headers: { 'Content-Type': 'multipart/form-data' },
            });
            navigate('/documents');
        } catch (err: unknown) {
            console.error("Upload failed", err);
            const errorMessage = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail || "Upload failed. Please try again.";
            setError(errorMessage);
        } finally {
            setUploading(false);
        }
    }, [navigate]);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        maxFiles: 1,
        accept: {
            'application/pdf': ['.pdf'],
            'image/jpeg': ['.jpg', '.jpeg'],
            'image/png': ['.png'],
            'image/tiff': ['.tiff', '.tif'],
            'text/plain': ['.txt']
        }
    });

    return (
        <div>
            <div
                {...getRootProps()}
                className={cn(
                    "border-2 border-dashed rounded-lg p-16 text-center cursor-pointer transition-all",
                    isDragActive
                        ? "border-orange-500 bg-orange-500/10"
                        : "border-slate-600 hover:border-orange-500 hover:bg-slate-700/50"
                )}
            >
                <input {...getInputProps()} />
                {uploading ? (
                    <div className="flex flex-col items-center">
                        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-500 mb-4"></div>
                        <p className="text-slate-300 font-medium">Uploading and starting processing...</p>
                    </div>
                ) : (
                    <div className="flex flex-col items-center">
                        <div className="w-16 h-16 rounded-full bg-orange-500/20 flex items-center justify-center mb-4">
                            <UploadCloud className="w-8 h-8 text-orange-400" />
                        </div>
                        <p className="text-xl font-semibold text-white mb-2">
                            {isDragActive ? "Drop the file here" : "Drag & drop a file here, or click to select"}
                        </p>
                        <p className="text-sm text-slate-400 mb-4">
                            PDF, JPG, PNG, TIFF, TXT up to 50MB
                        </p>
                        <div className="flex items-center gap-2 text-xs text-slate-500">
                            <FileText className="w-4 h-4" />
                            <span>Supported formats: .pdf, .jpg, .png, .tiff, .txt</span>
                        </div>
                    </div>
                )}
            </div>

            {error && (
                <div className="mt-4 p-4 bg-red-500/10 border border-red-500/30 rounded-lg flex items-start">
                    <AlertCircle className="w-5 h-5 text-red-400 mr-3 mt-0.5 flex-shrink-0" />
                    <span className="text-sm text-red-300">{error}</span>
                </div>
            )}
        </div>
    );
};

export default FileUploader;
