import { motion } from 'framer-motion';

interface AgentCardProps {
  name: string;
  status: 'idle' | 'active' | 'completed' | 'error';
  lastActive: string;
}

export const AgentCard = ({ name, status, lastActive }: AgentCardProps) => {
  const statusColors = {
    idle: { bg: 'bg-gray-500/10', border: 'border-gray-500/20', text: 'text-gray-400' },
    active: { bg: 'bg-success/10', border: 'border-success/30', text: 'text-success' },
    completed: { bg: 'bg-info/10', border: 'border-info/30', text: 'text-info' },
    error: { bg: 'bg-error/10', border: 'border-error/30', text: 'text-error' },
  };

  const statusStyle = statusColors[status];

  return (
    <motion.div
      className={`p-4 rounded-lg shadow-[var(--shadow-card)] transition-all duration-300 glass-card ${statusStyle.border}`}
      whileHover={{ scale: 1.01 }}
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div
            className={`w-2 h-2 rounded-full ${
              status === 'active' ? 'bg-success animate-pulse' :
              status === 'completed' ? 'bg-info' :
              status === 'error' ? 'bg-error' :
              'bg-gray-400'
            }`}
          ></div>
          <div>
            <div className="text-sm font-medium text-text-primary">{name}</div>
            <div className={`text-xs ${statusStyle.text}`}>{status}</div>
          </div>
        </div>
        <div className={`text-xs ${statusStyle.text}`}>
          Last active: {lastActive}
        </div>
      </div>
    </motion.div>
  );
};