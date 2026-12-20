import { motion } from 'framer-motion';
import { LayoutDashboard, Factory, Activity, FileText, Database, Settings, ChevronLeft, ChevronRight } from 'lucide-react';

interface SidebarProps {
  activePage: string;
  setActivePage: (page: string) => void;
  collapsed: boolean;
  setCollapsed: (collapsed: boolean) => void;
}

const navItems = [
  { id: 'command-center', label: 'Command Center', icon: LayoutDashboard },
  { id: 'content-factory', label: 'Content Factory', icon: Factory },
  { id: 'seo-geo', label: 'SEO & GEO', icon: Activity },
  { id: 'idea-extractor', label: 'Idea Extractor', icon: FileText },
  { id: 'mcp-hub', label: 'MCP Hub', icon: Database },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export const Sidebar = ({ activePage, setActivePage, collapsed, setCollapsed }: SidebarProps) => {
  return (
    <motion.aside
      className={`bg-bg-secondary border-r border-border-subtle transition-all duration-300 flex flex-col ${collapsed ? 'w-16' : 'w-64'}`}
      animate={{ width: collapsed ? 64 : 256 }}
    >
      <div className="flex items-center justify-between h-16 px-4 border-b border-border-subtle">
        {!collapsed && (
          <span className="text-xl font-bold font-display tracking-tight">AI Studio</span>
        )}
        <motion.button
          onClick={() => setCollapsed(!collapsed)}
          whileHover={{ scale: 1.1 }}
          whileTap={{ scale: 0.9 }}
          className="p-2 rounded-lg text-text-secondary hover:text-text-primary hover:bg-bg-tertiary"
        >
          {collapsed ? <ChevronRight className="w-5 h-5" /> : <ChevronLeft className="w-5 h-5" />}
        </motion.button>
      </div>

      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
          const ActiveIcon = item.icon;
          const isActive = activePage === item.id;
          return (
            <motion.button
              key={item.id}
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => setActivePage(item.id)}
              className={`flex items-center gap-3 px-3 py-3 rounded-lg transition-all duration-200 w-full text-left ${
                isActive
                  ? 'bg-accent-cyan/10 border border-accent-cyan/30 text-accent-cyan'
                  : 'text-text-secondary hover:text-text-primary hover:bg-bg-tertiary'
              }`}
            >
              <ActiveIcon className="w-5 h-5 flex-shrink-0" />
              {!collapsed && <span className="text-sm font-medium">{item.label}</span>}
            </motion.button>
          );
        })}
      </nav>

      <div className="p-4 border-t border-border-subtle">
        {!collapsed && (
          <div className="p-4 rounded-lg bg-bg-card border border-border-subtle">
            <p className="text-xs text-text-muted mb-2">Agent Status</p>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 rounded-full bg-success animate-pulse"></div>
              <span className="text-xs text-text-secondary">8 Active</span>
            </div>
          </div>
        )}
      </div>
    </motion.aside>
  );
};