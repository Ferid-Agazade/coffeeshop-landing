import { useState, useCallback } from 'react';
import { KanbanColumn } from './kanban-column';
import { Plus, Download, FileText } from 'lucide-react';
import { Button } from './button';
import { Modal } from './modal';
import { Input } from './input';

const DEFAULT_COLUMNS = [
  { id: 'ideas', title: 'Ideas', color: '#10f29a' },
  { id: 'scripting', title: 'Scripting', color: '#b36bff' },
  { id: 'editing', title: 'Editing', color: '#ffb800' },
  { id: 'review', title: 'Review', color: '#00e5ff' },
  { id: 'published', title: 'Published', color: '#10f29a' },
];

const INITIAL_ITEMS = [
  { id: '1', title: 'AI Video Revolution Hook', description: 'Explore how AI is transforming video content creation', columnId: 'ideas', tags: ['#AI', '#Video', '#Trends'], progress: 30, viralPotential: 95 },
  { id: '2', title: 'SEO Automation Workflow', description: 'Build system that auto-optimizes content for search', columnId: 'ideas', tags: ['#SEO', '#Automation', '#Workflow'], progress: 15, viralPotential: 78 },
  { id: '3', title: 'YouTube Hook Generator', description: 'Interactive 20-formula hook generator for viral starts', columnId: 'scripting', tags: ['#YouTube', '#Hooks', '#Content'], progress: 85, viralPotential: 92 },
  { id: '4', title: 'Content Plan December', description: 'Full month content plan with daily topics', columnId: 'editing', tags: ['#Planning', '#December', '#Schedule'], progress: 60, viralPotential: 88 },
  { id: '5', title: 'TikTok Parser Integration', description: 'Extract insights from TikTok videos', columnId: 'editing', tags: ['#TikTok', '#Parser', '#Extraction'], progress: 40, viralPotential: 82 },
  { id: '6', title: 'SEO Audit Dashboard', description: '17-agent audit system with full reporting', columnId: 'review', tags: ['#SEO', '#Audit', '#Reporting'], progress: 90, viralPotential: 100 },
  { id: '7', title: 'MCP Agent Hub v2', description: 'New MCP servers with context budget tracking', columnId: 'published', tags: ['#MCP', '#Agents', '#Context'], progress: 100, viralPotential: 90 },
  { id: '8', title: 'React Frontend Refactor', description: 'V19 + Tailwind + Framer Motion implementation', columnId: 'published', tags: ['#React', '#Framer', '#Motion'], progress: 100, viralPotential: 85 },
];

export const KanbanBoard = () => {
  const [columns] = useState(DEFAULT_COLUMNS);
  const [items, setItems] = useState(INITIAL_ITEMS);
  const [showModal, setShowModal] = useState(false);
  const [editingItem, setEditingItem] = useState<typeof items[0] | null>(null);
  const [newItem, setNewItem] = useState({ title: '', description: '', columnId: 'ideas', tags: '', progress: 0, viralPotential: 50 });
  const [filterTag, setFilterTag] = useState('');

  const addItem = useCallback(() => {
    if (!newItem.title.trim()) return;
    const item = {
      id: Date.now().toString(),
      ...newItem,
      tags: newItem.tags.split(',').map(t => t.trim()).filter(Boolean),
      progress: 0,
      viralPotential: newItem.viralPotential,
    };
    setItems(prev => [...prev, item]);
    setNewItem({ title: '', description: '', columnId: 'ideas', tags: '', progress: 0, viralPotential: 50 });
    setShowModal(false);
  }, [newItem]);

  const updateItem = useCallback((id: string, updates: Partial<typeof items[0]>) => {
    setItems(prev => prev.map(item => item.id === id ? { ...item, ...updates } : item));
    setEditingItem(null);
  }, []);

  const moveItem = useCallback((itemId: string, targetColumnId: string) => {
    setItems(prev => prev.map(item => item.id === itemId ? { ...item, columnId: targetColumnId } : item));
  }, []);

  const deleteItem = useCallback((id: string) => {
    setItems(prev => prev.filter(item => item.id !== id));
  }, []);

  const exportData = useCallback((format: 'json' | 'csv' | 'md') => {
    let content = '';
    let mimeType = '';
    let filename = `content-plan.${format}`;

    if (format === 'json') {
      content = JSON.stringify({ columns, items }, null, 2);
      mimeType = 'application/json';
    } else if (format === 'csv') {
      const headers = 'ID,Title,Description,Status,Tags,Progress,Viral Potential\n';
      const rows = items.map(item => `${item.id},"${item.title}","${item.description}",${item.columnId},"${item.tags.join(';')}",${item.progress},${item.viralPotential}`).join('\n');
      content = headers + rows;
      mimeType = 'text/csv';
    } else if (format === 'md') {
      content = '# Content Plan\n\n';
      columns.forEach(col => {
        const colItems = items.filter(i => i.columnId === col.id);
        content += `## ${col.title}\n\n`;
        colItems.forEach(item => {
          content += `### ${item.title}\n${item.description}\n**Tags:** ${item.tags.join(', ')}\n**Progress:** ${item.progress}%\n**Viral Potential:** ${item.viralPotential}/100\n\n---\n\n`;
        });
      });
      mimeType = 'text/markdown';
      filename = 'content-plan.md';
    }

    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }, [columns, items]);

  const filteredItems = filterTag
    ? items.filter(item => item.tags.some(t => t.toLowerCase().includes(filterTag.toLowerCase())))
    : items;

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <FileText className="w-5 h-5 text-accent-cyan" />
            <h2 className="text-xl font-semibold">Content Pipeline</h2>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <Input
            placeholder="Filter by tag..."
            value={filterTag}
            onChange={(e) => setFilterTag(e.target.value)}
            className="w-64"
          />
          <Button variant="secondary" onClick={() => exportData('json')}>
            <Download className="w-4 h-4 mr-2" />
            <span>Export JSON</span>
          </Button>
          <Button variant="secondary" onClick={() => exportData('csv')}>
            <Download className="w-4 h-4 mr-2" />
            <span>CSV</span>
          </Button>
          <Button variant="secondary" onClick={() => exportData('md')}>
            <Download className="w-4 h-4 mr-2" />
            <span>Markdown</span>
          </Button>
          <Button onClick={() => { setEditingItem(null); setShowModal(true); }}>
            <Plus className="w-4 h-4 mr-2" />
            <span>Add Card</span>
          </Button>
        </div>
      </div>

      <div className="flex-1 overflow-x-auto">
        <div className="flex gap-4 min-w-max pb-4">
          {columns.map((column) => (
            <KanbanColumn
              key={column.id}
              column={column}
              items={filteredItems.filter(item => item.columnId === column.id)}
              onMoveItem={moveItem}
              onEditItem={setEditingItem}
              onDeleteItem={deleteItem}
            />
          ))}
        </div>
      </div>

      <Modal isOpen={showModal} onClose={() => setShowModal(false)} title={editingItem ? 'Edit Card' : 'Add New Card'}>
        <div className="space-y-4">
          <Input
            placeholder="Title"
            value={editingItem ? editingItem.title : newItem.title}
            onChange={(e) => editingItem ? setEditingItem({...editingItem, title: e.target.value}) : setNewItem({...newItem, title: e.target.value})}
            autoFocus
          />
          <textarea
            className="input-field min-h-[100px] resize-none"
            placeholder="Description"
            value={editingItem ? editingItem.description : newItem.description}
            onChange={(e) => editingItem ? setEditingItem({...editingItem, description: e.target.value}) : setNewItem({...newItem, description: e.target.value})}
          />
          <Input
            placeholder="Tags (comma separated)"
            value={editingItem ? editingItem.tags.join(', ') : newItem.tags}
            onChange={(e) => editingItem ? setEditingItem({...editingItem, tags: (e.target.value || "").split(",").map(t => t.trim()).filter(Boolean)}) : setNewItem({...newItem, tags: (e.target.value || "").split(",").map(t => t.trim()).filter(Boolean)})}
          />
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-text-secondary mb-1">Progress</label>
              <input
                type="range"
                min="0"
                max="100"
                value={editingItem ? editingItem.progress : newItem.progress}
                onChange={(e) => editingItem ? setEditingItem({...editingItem, progress: parseInt(e.target.value)}) : setNewItem({...newItem, progress: parseInt(e.target.value)})}
                className="w-full"
              />
              <span className="text-sm text-text-muted">{editingItem ? editingItem.progress : newItem.progress}%</span>
            </div>
            <div>
              <label className="block text-sm font-medium text-text-secondary mb-1">Viral Potential</label>
              <input
                type="range"
                min="0"
                max="100"
                value={editingItem ? editingItem.viralPotential : newItem.viralPotential}
                onChange={(e) => editingItem ? setEditingItem({...editingItem, viralPotential: parseInt(e.target.value)}) : setNewItem({...newItem, viralPotential: parseInt(e.target.value)})}
                className="w-full"
              />
              <span className="text-sm text-text-muted">{editingItem ? editingItem.viralPotential : newItem.viralPotential}/100</span>
            </div>
          </div>
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" onClick={() => setShowModal(false)}>Cancel</Button>
            <Button onClick={editingItem ? () => updateItem(editingItem.id, editingItem) : addItem}>
              {editingItem ? 'Save Changes' : 'Add Card'}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};