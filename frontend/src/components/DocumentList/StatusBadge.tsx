import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

interface StatusBadgeProps {
    status: string;
}

const StatusBadge = ({ status }: StatusBadgeProps) => {
    const styles = {
        uploaded: 'bg-slate-600/20 text-slate-300 border-slate-600/30',
        processing: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
        completed: 'bg-emerald-500/20 text-emerald-400 border-emerald-500/30',
        failed: 'bg-red-500/20 text-red-400 border-red-500/30',
    };

    const labels = {
        uploaded: 'Needs Review',
        processing: 'Processing',
        completed: 'Completed',
        failed: 'Failed',
    };

    const statusKey = status.toLowerCase() as keyof typeof styles;

    return (
        <Badge className={cn(
            "capitalize",
            styles[statusKey] || styles.uploaded
        )}>
            {labels[statusKey] || status}
        </Badge>
    );
};

export default StatusBadge;
