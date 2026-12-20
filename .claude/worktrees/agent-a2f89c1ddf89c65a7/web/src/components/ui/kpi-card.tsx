import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface KPICardProps {
  label: string;
  value: string | number;
  change: string;
  trend: 'up' | 'down' | 'neutral';
  icon: React.ReactNode;
  color: string;
  delay?: number;
}

export const KPICard = ({ label, value, change, trend, icon, color, delay = 0 }: KPICardProps) => {
  const trendIcon = trend === 'up' ? <TrendingUp className="w-4 h-4" /> : trend === 'down' ? <TrendingDown className="w-4 h-4" /> : <Minus className="w-4 h-4" />;
  const trendColor = trend === 'up' ? 'text-success' : trend === 'down' ? 'text-error' : 'text-text-muted';

  return (
    <motion.div
      className="glass-card glass-card-hover p-6 relative overflow-hidden"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: delay * 0.1 }}
      style={{
        background: 'rgba(255, 255, 255, 0.03)',
        border: '1px solid rgba(255, 255, 255, 0.1)',
      }}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <div className="text-text-muted text-sm mb-2">{label}</div>
          <div className="text-3xl font-bold text-text-primary mono-text">{value}</div>
          <div className="flex items-center gap-1 mt-2">
            <span className={`${trendColor} text-sm font-medium`}>{trendIcon}</span>
            <span className={`${trendColor} text-sm font-medium`}>{change}</span>
          </div>
        </div>
        <div className="flex-shrink-0 w-12 h-12 rounded-xl flex items-center justify-center" style={{ background: `${color}15`, border: `1px solid ${color}40` }}>
          {icon}
        </div>
      </div>
    </motion.div>
  );
};