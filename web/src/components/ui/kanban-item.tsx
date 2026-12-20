import { motion } from 'framer-motion';
import { Edit, Trash2, TrendingUp } from 'lucide-react';

interface KanbanItemProps {
  item: {
    id: string;
    title: string;
    description: string;
    columnId: string;
    tags: string[];
    progress: number;
    viralPotential: number;
  };
  columnColor: string;
  onEdit: (item: KanbanItemProps['item']) => void;
  onDelete: (itemId: string) => void;
  onDragStart: (e: React.MouseEvent<HTMLDivElement>) => void;
}

export const KanbanItem = ({ item, columnColor, onEdit, onDelete, onDragStart }: KanbanItemProps) => {
  return (
    <motion.div
      draggable
      onDragStart={onDragStart}
      className="p-4 rounded-lg glass-card cursor-grab active:cursor-grabbing"
      style={{
        background: 'rgba(255, 255, 255, 0.03)',
        border: '1px solid rgba(255, 255, 255, 0.1)',
        borderLeft: `3px solid ${columnColor}`,
      }}
      whileHover={{ y: -2, boxShadow: '0 8px 24px rgba(0,0,0,0.3)' }}
      whileDrag={{ scale: 1.02, rotate: 1, boxShadow: '0 12px 40px rgba(0,0,0,0.4)' }}
    >
      <div className="flex items-start justify-between gap-2">
        <div className="flex-1 min-w-0">
          <h4 className="font-medium text-text-primary mb-1 truncate">{item.title}</h4>
          <p className="text-sm text-text-muted line-clamp-2 mb-3">{item.description}</p>
          <div className="flex flex-wrap gap-1 mb-3">
            {item.tags.map((tag) => (
              <span key={tag} className="px-2 py-0.5 rounded text-xs bg-bg-tertiary border border-border-subtle text-text-muted">{tag}</span>
            ))}
          </div>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-1">
              <TrendingUp className="w-3 h-3 text-warning" />
              <span className="text-xs font-medium text-warning">{item.viralPotential}</span>
            </div>
            <div className="text-xs text-text-muted">{item.progress}% complete</div>
          </div>
        </div>
        <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
          <button onClick={() => onEdit(item)} className="p-1 rounded hover:bg-bg-tertiary text-text-muted hover:text-text-primary">
            <Edit className="w-4 h-4" />
          </button>
          <button onClick={() => onDelete(item.id)} className="p-1 rounded hover:bg-error/10 text-text-muted hover:text-error">
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      </div>
      <div className="mt-3 h-1.5 rounded-full bg-bg-tertiary overflow-hidden">
        <motion.div
          className="h-full rounded-full"
          style={{ backgroundColor: columnColor, width: `${item.progress}%` }}
          initial={{ width: 0 }}
          animate={{ width: `${item.progress}%` }}
          transition={{ duration: 0.5 }}
        />
      </div>
    </motion.div>
  );
};