import { motion, AnimatePresence } from 'framer-motion';
import { KanbanItem } from './kanban-item';
import { Plus } from 'lucide-react';
import { Badge } from './badge';

interface KanbanColumnProps {
  column: { id: string; title: string; color: string };
  items: { id: string; title: string; description: string; columnId: string; tags: string[]; progress: number; viralPotential: number }[];
  onMoveItem: (itemId: string, targetColumnId: string) => void;
  onEditItem: (item: { id: string; title: string; description: string; columnId: string; tags: string[]; progress: number; viralPotential: number }) => void;
  onDeleteItem: (itemId: string) => void;
}

export const KanbanColumn = ({ column, items, onMoveItem, onEditItem, onDeleteItem }: KanbanColumnProps) => {
  return (
    <motion.div
      initial={{ opacity: 0, x: 20 }}
      animate={{ opacity: 1, x: 0 }}
      className="w-80 flex-shrink-0"
      style={{ minHeight: '500px' }}
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full" style={{ backgroundColor: column.color }}></div>
          <h3 className="font-semibold text-text-primary">{column.title}</h3>
          <Badge variant="neutral" className="text-xs">{items.length}</Badge>
        </div>
      </div>

      <div
        className="space-y-3 min-h-[400px] rounded-lg p-2"
        style={{ background: 'rgba(255,255,255,0.02)', border: '1px dashed rgba(255,255,255,0.05)' }}
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          const itemId = e.dataTransfer.getData('text/plain');
          if (itemId) onMoveItem(itemId, column.id);
        }}
      >
        <AnimatePresence>
          {items.map((item) => (
            <KanbanItem
              key={item.id}
              item={item}
              columnColor={column.color}
              onEdit={onEditItem}
              onDelete={onDeleteItem}
              onDragStart={(e) => e.dataTransfer.setData('text/plain', item.id)}
            />
          ))}
        </AnimatePresence>

        <div className="border-2 border-dashed border-border-subtle/50 rounded-lg p-4 text-center text-text-muted hover:border-accent-cyan/30 transition-colors">
          <Plus className="w-5 h-5 mx-auto mb-2 opacity-50" />
          Drop items here
        </div>
      </div>
    </motion.div>
  );
};