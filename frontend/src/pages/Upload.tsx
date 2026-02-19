import FileUploader from '../components/Upload/FileUploader';
import { Card } from '@/components/ui/card';
import { Upload as UploadIcon } from 'lucide-react';

const Upload = () => {
    return (
        <div className="p-6 space-y-6">
            <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-slate-800 flex items-center justify-center">
                    <UploadIcon className="w-6 h-6 text-orange-400" />
                </div>
                <div>
                    <h1 className="text-3xl font-bold text-white">Upload Document</h1>
                    <p className="text-sm text-slate-400">
                        Upload files to automatically detect and redact PHI.
                    </p>
                </div>
            </div>

            <Card className="bg-slate-800/50 border-slate-700/50 p-8">
                <FileUploader />
            </Card>
        </div>
    );
};

export default Upload;
