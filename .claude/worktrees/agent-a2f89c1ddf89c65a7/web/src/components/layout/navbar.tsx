import { motion } from 'framer-motion';
import { useState } from 'react';
import { Menu, Moon, Sun, LayoutDashboard, Factory, Activity, FileText, Database, Settings, Link2 } from 'lucide-react';

interface NavbarProps {
  activePage: string;
  setActivePage: (page: string) => void;
  theme: string;
  toggleTheme: () => void;
}

const navItems = [
  { id: 'command-center', label: 'Command Center', icon: LayoutDashboard },
  { id: 'content-factory', label: 'Content Factory', icon: Factory },
  { id: 'seo-geo', label: 'SEO & GEO', icon: Activity },
  { id: 'idea-extractor', label: 'Idea Extractor', icon: FileText },
  { id: 'mcp-hub', label: 'MCP Hub', icon: Database },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export const Navbar = ({ activePage, setActivePage, theme, toggleTheme }: NavbarProps) => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <nav className="glass-nav z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-3 cursor-pointer select-none">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-br from-accent-cyan/20 to-accent-violet/20 border border-accent-cyan/30 flex items-center justify-center shadow-[0_0_20px_rgba(0,229,255,0.3)]">
              <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 2L2 7l10 5 10-5-10-5z"></path><path d="M2 17l10 5 10-5"></path><path d="M2 12l10 5 10-5"></path></svg>
            </div>
            <span className="text-xl font-bold font-display tracking-tight">AIStudio</span>
          </div>

          <div className="hidden md:flex items-center gap-1">
            {navItems.map((item) => {
              const ActiveIcon = item.icon;
              const isActive = activePage === item.id;
              return (
                <motion.button
                  key={item.id}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => setActivePage(item.id)}
                  className={`flex items-center gap-2 px-4 py-2 rounded-lg transition-all duration-200 ${
                    isActive
                      ? 'bg-accent-cyan/10 border border-accent-cyan/30 text-accent-cyan'
                      : 'text-text-secondary hover:text-text-primary hover:bg-bg-tertiary'
                  }`}
                >
                  <ActiveIcon className="w-5 h-5" />
                  <span className="text-sm font-medium">{item.label}</span>
                </motion.button>
              );
            })}
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={toggleTheme}
              className={`p-2 rounded-lg text-text-secondary hover:text-text-primary hover:bg-bg-tertiary transition-all duration-200`}
            >
              {theme === 'cyber-cyan' ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </button>
            <button className="flex items-center gap-2 px-4 py-2 rounded-lg bg-accent-cyan/10 border border-accent-cyan/30 text-accent-cyan font-medium hover:bg-accent-cyan/20 transition-all duration-200 hidden sm:block">
              <span>Connect</span>
              <Link2 className="w-4 h-4" />
            </button>
          </div>

          <button className="md:hidden p-2 text-text-secondary hover:text-text-primary" onClick={() => setMobileMenuOpen(!mobileMenuOpen)}>
            <Menu className="w-6 h-6" />
          </button>
        </div>
      </div>

      {mobileMenuOpen && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -10 }}
          className="md:hidden border-t border-border-subtle bg-bg-card backdrop-blur-glass"
        >
          <div className="px-4 py-4 space-y-2">
            {navItems.map((item) => {
              const ActiveIcon = item.icon;
              return (
                <motion.button
                  key={item.id}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => { setActivePage(item.id); setMobileMenuOpen(false); }}
                  className={`flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200 ${
                    activePage === item.id
                      ? 'bg-accent-cyan/10 border border-accent-cyan/30 text-accent-cyan'
                      : 'text-text-secondary hover:text-text-primary'
                  }`}
                >
                  <ActiveIcon className="w-5 h-5" />
                  {item.label}
                </motion.button>
              );
            })}
          </div>
        </motion.div>
      )}
    </nav>
  );
};