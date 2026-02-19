import { Settings as SettingsIcon } from 'lucide-react';
import { Card } from '@/components/ui/card';

const Settings = () => {
    return (
        <div className="space-y-6 p-6">
            <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-slate-800 flex items-center justify-center">
                    <SettingsIcon className="w-6 h-6 text-orange-400" />
                </div>
                <h1 className="text-3xl font-bold text-white">Settings</h1>
            </div>
            <Card className="bg-slate-800/50 border-slate-700/50 p-8">
                <p className="text-slate-400">Tenant settings and user management implementation coming soon.</p>
            </Card>
        </div>
    );
};

export default Settings;
