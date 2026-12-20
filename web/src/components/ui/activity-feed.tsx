import { motion, AnimatePresence } from 'framer-motion';
import { Check, AlertCircle, Circle, Terminal } from 'lucide-react';
import type { ActivityItem } from '../../types/index';

interface ActivityFeedProps {
  activities: ActivityItem[];
}

export const ActivityFeed = ({ activities }: ActivityFeedProps) => {
  return (
    <div className="bg-bg-secondary border border-border-subtle rounded-lg overflow-hidden">
      <div className="flex items-center justify-between p-3 border-b border-border-subtle">
        <div className="flex items-center gap-2 text-sm font-medium">
          <Terminal className="w-4 h-4" />
          <span>Activity Feed</span>
        </div>
      </div>
      <AnimatePresence>
        {activities.map((activity) => (
          <motion.div
            key={activity.id}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            className="flex items-center justify-between p-3 border-b border-border-subtle last:border-b-0"
          >
            <div className="flex items-center gap-3">
              <div className={`flex items-center justify-center w-8 h-8 rounded-full ${
                activity.status === 'Running' ? 'bg-yellow-500/10 border border-yellow-500/20' :
                activity.status === 'Completed' ? 'bg-green-500/10 border border-green-500/20' :
                activity.status === 'Queued' ? 'bg-blue-500/10 border border-blue-500/20' :
                'bg-gray-500/10 border border-gray-500/20'
              }`}>
                {activity.status === 'Running' ? <Circle className="w-4 h-4" /> :
                 activity.status === 'Completed' ? <Check className="w-4 h-4" /> :
                 activity.status === 'Queued' ? <AlertCircle className="w-4 h-4" /> :
                 <Circle className="w-4 h-4" />}
              </div>
              <div>
                <div className="text-sm font-medium">{activity.agent}</div>
                <div className="text-xs text-text-muted">{activity.action}</div>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <div className="text-xs text-text-muted">{activity.timestamp}</div>
              <div className={`badge ${
                activity.status === 'Running' ? 'badge-warning' :
                activity.status === 'Completed' ? 'badge-success' :
                activity.status === 'Queued' ? 'badge-info' :
                'badge-neutral'
              }`}>
                {activity.status}
              </div>
            </div>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
};