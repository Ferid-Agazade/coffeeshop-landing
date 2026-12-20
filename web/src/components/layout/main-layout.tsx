import { motion, AnimatePresence } from 'framer-motion';
import { Navbar } from './navbar';
import { Sidebar } from './sidebar';
import { useState } from 'react';

interface MainLayoutProps {
  activePage: string;
  setActivePage: (page: string) => void;
  theme: string;
  toggleTheme: () => void;
  children: React.ReactNode;
}

export const MainLayout = ({ activePage, setActivePage, theme, toggleTheme, children }: MainLayoutProps) => {
  const [collapsed, setCollapsed] = useState(false);

  return (
    <div className="bg-bg-primary text-text-primary min-h-screen">
      <Navbar
        activePage={activePage}
        setActivePage={setActivePage}
        theme={theme}
        toggleTheme={toggleTheme}
      />

      <div className="flex flex-1">
        <Sidebar
          activePage={activePage}
          setActivePage={setActivePage}
          collapsed={collapsed}
          setCollapsed={setCollapsed}
        />
        <main className="flex-1 flex" style={{ marginLeft: collapsed ? '64px' : '256px', transition: 'margin-left 0.3s' }}>
          <div className="flex-1 p-6 md:p-8 overflow-auto">
            <AnimatePresence mode="wait">
              <motion.div
                key={activePage}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
              >
                {children}
              </motion.div>
            </AnimatePresence>
          </div>
        </main>
      </div>
    </div>
  );
};