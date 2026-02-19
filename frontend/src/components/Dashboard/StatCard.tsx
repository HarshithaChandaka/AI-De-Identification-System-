import { Card } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"

interface StatCardProps {
    icon: string
    label: string
    value: string | number
    trend?: {
        value: number
        label: string
    }
    badge?: {
        text: string
        variant?: "default" | "secondary" | "destructive" | "outline"
    }
    className?: string
}

export function StatCard({ icon, label, value, trend, badge, className }: StatCardProps) {
    const isPositiveTrend = trend && trend.value > 0

    return (
        <Card className={cn("p-6 bg-slate-800/50 border-slate-700/50", className)}>
            <div className="flex items-start justify-between">
                <div className="flex items-center gap-3">
                    <div className="text-4xl">{icon}</div>
                    <div>
                        <p className="text-sm text-slate-400">{label}</p>
                        <p className="text-3xl font-bold text-white mt-1">{value}</p>
                    </div>
                </div>
                {badge && (
                    <Badge variant={badge.variant || "secondary"} className="bg-orange-500/20 text-orange-400 border-orange-500/30">
                        {badge.text}
                    </Badge>
                )}
            </div>
            {trend && (
                <div className={cn(
                    "mt-3 text-sm flex items-center gap-1",
                    isPositiveTrend ? "text-emerald-400" : "text-red-400"
                )}>
                    <span>{isPositiveTrend ? "↑" : "↓"}</span>
                    <span>{Math.abs(trend.value)}%</span>
                    <span className="text-slate-500">{trend.label}</span>
                </div>
            )}
        </Card>
    )
}
