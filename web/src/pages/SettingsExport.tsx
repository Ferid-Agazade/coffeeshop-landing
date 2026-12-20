import { motion, AnimatePresence } from 'framer-motion';
import { useState, useCallback } from 'react';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Modal } from '../components/ui/modal';
import { Input } from '../components/ui/input';
import { Sun, Moon, Monitor, Palette, Database, Download, Upload, RefreshCw, Settings, Trash2, Save, Code, FileText, Copy, Check, X, AlertTriangle, Info } from 'lucide-react';

const THEMES = [
  { id: 'cyber-cyan', name: 'Cyber Cyan', primary: '#00e5ff', secondary: '#b36bff', accent: '#10f29a', preview: 'from-cyan-500 via-violet-500 to-emerald-500' },
  { id: 'electric-violet', name: 'Electric Violet', primary: '#b36bff', secondary: '#00e5ff', accent: '#ffb800', preview: 'from-violet-500 via-cyan-500 to-amber-500' },
  { id: 'emerald-matrix', name: 'Emerald Matrix', primary: '#10f29a', secondary: '#00e5ff', accent: '#b36bff', preview: 'from-emerald-500 via-cyan-500 to-violet-500' },
];

const CLAUDE_MD_TEMPLATE = `# CLAUDE.md — Project Configuration

## Mission
Define your project mission and goals here.

## Work Conduit
- Email: your@email.com
- GitHub: your-github
- Telegram ID: 123456789

## Hard Rules
1. Rule one
2. Rule two
3. Rule three

## Structure
\`\`\`
project/
  src/
  tests/
  docs/
\`\`\`

## Quick Start
\`\`\`bash
npm install
npm run dev
\`\`\``;

export const SettingsExport = () => {
  const [theme, setTheme] = useState<'cyber-cyan' | 'electric-violet' | 'emerald-matrix'>('cyber-cyan');
  const [claudeMd, setClaudeMd] = useState(CLAUDE_MD_TEMPLATE);
  const [showClaudeMdEditor, setShowClaudeMdEditor] = useState(false);
  const [showResetConfirm, setShowResetConfirm] = useState(false);
  const [showImportModal, setShowImportModal] = useState(false);
  const [importFile, setImportFile] = useState<File | null>(null);
  const [importPreview, setImportPreview] = useState<string>('');
  const [lastBackup, setLastBackup] = useState<string>('Never');
  const [autoBackup, setAutoBackup] = useState(true);
  const [notifications, setNotifications] = useState(true);
  const [analytics, setAnalytics] = useState(false);
  const [compactMode, setCompactMode] = useState(false);
  const [toast, setToast] = useState<{ message: string; type: 'success' | 'error' | 'info' } | null>(null);

  const showToast = useCallback((message: string, type: 'success' | 'error' | 'info' = 'info') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3000);
  }, []);

  const exportData = useCallback((format: 'json' | 'md') => {
    const data = {
      version: 1,
      timestamp: new Date().toISOString(),
      theme,
      claudeMd,
      settings: {
        autoBackup,
        notifications,
        analytics,
        compactMode,
      },
      // In a real app, this would come from localStorage/context
      kanban: { columns: [], items: [] },
      insights: [],
      audits: [],
      mcpServers: [],
    };

    let content = '';
    let mimeType = '';
    let filename = '';

    if (format === 'json') {
      content = JSON.stringify(data, null, 2);
      mimeType = 'application/json';
      filename = `ai-studio-backup-${new Date().toISOString().split('T')[0]}.json`;
    } else {
      content = `# AI Studio Backup\n\n**Date:** ${new Date().toLocaleString()}\n**Theme:** ${theme}\n**Version:** 1\n\n---\n\n## CLAUDE.md\n\n\`\`\`markdown\n${claudeMd}\n\`\`\`\n\n---\n\n## Settings\n\n\`\`\`json\n${JSON.stringify(data.settings, null, 2)}\n\`\`\``;
      mimeType = 'text/markdown';
      filename = `ai-studio-backup-${new Date().toISOString().split('T')[0]}.md`;
    }

    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);

    showToast(`Exported as ${format.toUpperCase()}`, 'success');
    setLastBackup(new Date().toLocaleString());
  }, [theme, claudeMd, autoBackup, notifications, analytics, compactMode, showToast]);

  const handleImport = useCallback((file: File) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const content = e.target?.result as string;
        setImportPreview(content.slice(0, 2000) + (content.length > 2000 ? '\n... (truncated)' : ''));
        setImportFile(file);
        setShowImportModal(true);
      } catch {
        showToast('Failed to read file', 'error');
      }
    };
    reader.readAsText(file);
  }, [showToast]);

  const confirmImport = useCallback(() => {
    if (!importFile) return;
    const reader = new FileReader();
    reader.onload = (e) => {
      try {
        const content = e.target?.result as string;
        let data: any;

        if (importFile.name.endsWith('.json')) {
          data = JSON.parse(content);
        } else {
          // Parse markdown backup - simplified
          showToast('Markdown import not fully implemented. Use JSON for full restore.', 'info');
          return;
        }

        if (data.version && data.theme) {
          setTheme(data.theme);
          if (data.claudeMd) setClaudeMd(data.claudeMd);
          if (data.settings) {
            setAutoBackup(data.settings.autoBackup ?? true);
            setNotifications(data.settings.notifications ?? true);
            setAnalytics(data.settings.analytics ?? false);
            setCompactMode(data.settings.compactMode ?? false);
          }
          showToast('Configuration imported successfully!', 'success');
          setLastBackup(new Date().toLocaleString());
        } else {
          showToast('Invalid backup format', 'error');
        }
      } catch {
        showToast('Failed to parse backup file', 'error');
      }
      setShowImportModal(false);
      setImportFile(null);
      setImportPreview('');
    };
    reader.readAsText(importFile);
  }, [importFile, showToast]);

  const resetToDemo = useCallback(() => {
    setTheme('cyber-cyan');
    setClaudeMd(CLAUDE_MD_TEMPLATE);
    setAutoBackup(true);
    setNotifications(true);
    setAnalytics(false);
    setCompactMode(false);
    setLastBackup('Never');
    showToast('Reset to demo defaults', 'info');
    setShowResetConfirm(false);
  }, [showToast]);

  const copyClaudeMd = useCallback(() => {
    navigator.clipboard.writeText(claudeMd);
    showToast('Copied to clipboard', 'success');
  }, [claudeMd, showToast]);

  const downloadClaudeMd = useCallback(() => {
    const blob = new Blob([claudeMd], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'CLAUDE.md';
    a.click();
    URL.revokeObjectURL(url);
    showToast('Downloaded CLAUDE.md', 'success');
  }, [claudeMd, showToast]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold font-display tracking-tight">Settings & Export</h1>
          <p className="text-text-muted mt-1">Customize theme, manage CLAUDE.md, backup & restore data</p>
        </div>
      </div>

      {toast && (
        <motion.div
          initial={{ opacity: 0, y: -20, scale: 0.95 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: -20, scale: 0.95 }}
          className={`fixed top-4 right-4 z-[var(--z-toast)] glass-card p-4 rounded-lg border-l-4 flex items-center gap-3 min-w-[300px] max-w-md ${
            toast.type === 'success' ? 'border-l-success' : toast.type === 'error' ? 'border-l-error' : 'border-l-info'
          }`}
        >
          <div className="flex-1 text-sm font-medium">{toast.message}</div>
          <button onClick={() => setToast(null)} className="text-text-muted hover:text-text-primary">
            <X className="w-4 h-4" />
          </button>
        </motion.div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-card p-6"
        >
          <div className="flex items-center gap-2 mb-6">
            <Palette className="w-5 h-5 text-accent-cyan" />
            <h2 className="text-xl font-semibold">Theme</h2>
          </div>
          <p className="text-text-muted mb-6">Choose your color scheme. Changes apply instantly.</p>

          <div className="grid grid-cols-3 gap-4">
            {THEMES.map((t) => (
              <button
                key={t.id}
                onClick={() => setTheme(t.id)}
                className={`relative p-4 rounded-xl border-2 transition-all duration-300 ${
                  theme === t.id
                    ? 'border-accent-cyan bg-accent-cyan/10 shadow-[0_0_20px_rgba(0,229,255,0.2)]'
                    : 'border-border-subtle hover:border-accent-cyan/30'
                }`}
              >
                <div className={`h-16 rounded-lg bg-gradient-to-br ${t.preview} mb-3`} />
                <div className="font-medium text-text-primary">{t.name}</div>
                <div className="text-xs text-text-muted mt-1">Primary: {t.primary}</div>
                {theme === t.id && (
                  <div className="absolute top-2 right-2 w-5 h-5 rounded-full bg-accent-cyan flex items-center justify-center">
                    <Check className="w-3 h-3 text-bg-primary" />
                  </div>
                )}
              </button>
            ))}
          </div>

          <div className="mt-6 pt-6 border-t border-border-subtle">
            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium text-text-primary">Compact Mode</div>
                <div className="text-sm text-text-muted">Reduce padding and spacing</div>
              </div>
              <button
                onClick={() => setCompactMode(!compactMode)}
                className={`relative w-11 h-6 rounded-full transition-colors ${compactMode ? 'bg-accent-cyan' : 'bg-bg-tertiary border border-border-subtle'}`}
              >
                <motion.div
                  className="w-5 h-5 rounded-full bg-white shadow-lg"
                  animate={{ x: compactMode ? 28 : 2 }}
                  transition={{ type: 'spring', stiffness: 300, damping: 20 }}
                />
              </button>
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="glass-card p-6"
        >
          <div className="flex items-center gap-2 mb-6">
            <FileText className="w-5 h-5 text-accent-cyan" />
            <h2 className="text-xl font-semibold">CLAUDE.md Configuration</h2>
          </div>
          <p className="text-text-muted mb-6">Project instructions for autonomous agent management. Edit to customize behavior.</p>

          <div className="space-y-3">
            <Button variant="secondary" onClick={() => setShowClaudeMdEditor(true)} className="w-full justify-start gap-3">
              <Code className="w-4 h-4" />
              <span>Edit CLAUDE.md</span>
            </Button>
            <Button variant="secondary" onClick={downloadClaudeMd} className="w-full justify-start gap-3">
              <Download className="w-4 h-4" />
              <span>Download CLAUDE.md</span>
            </Button>
            <Button variant="secondary" onClick={copyClaudeMd} className="w-full justify-start gap-3">
              <Copy className="w-4 h-4" />
              <span>Copy to Clipboard</span>
            </Button>
          </div>

          <div className="mt-6 p-4 rounded-lg bg-bg-tertiary border border-border-subtle">
            <div className="font-medium text-text-primary mb-2">Current Preview</div>
            <pre className="text-xs text-text-secondary overflow-x-auto max-h-48"><code>{claudeMd.slice(0, 500)}...</code></pre>
          </div>
        </motion.div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="glass-card p-6"
        >
          <div className="flex items-center gap-2 mb-6">
            <Database className="w-5 h-5 text-accent-cyan" />
            <h2 className="text-xl font-semibold">Backup & Restore</h2>
          </div>
          <p className="text-text-muted mb-6">Export your complete configuration or restore from a backup file.</p>

          <div className="space-y-3 mb-6">
            <Button onClick={() => exportData('json')} className="w-full justify-start gap-3">
              <Download className="w-4 h-4" />
              <span>Export Full Backup (JSON)</span>
            </Button>
            <Button variant="secondary" onClick={() => exportData('md')} className="w-full justify-start gap-3">
              <Download className="w-4 h-4" />
              <span>Export Readable Report (Markdown)</span>
            </Button>
            <Button variant="secondary" onClick={() => {
              const input = document.createElement('input');
              input.type = 'file';
              input.accept = '.json,.md';
              input.onchange = (e) => {
                const file = (e.target as HTMLInputElement).files?.[0];
                if (file) handleImport(file);
              };
              input.click();
            }} className="w-full justify-start gap-3">
              <Upload className="w-4 h-4" />
              <span>Import Backup File</span>
            </Button>
          </div>

          <div className="pt-4 border-t border-border-subtle space-y-3">
            <div className="flex items-center justify-between text-sm">
              <span className="text-text-secondary">Last Backup</span>
              <span className="mono-text font-medium text-text-primary">{lastBackup}</span>
            </div>
            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium text-text-primary">Auto Backup</div>
                <div className="text-sm text-text-muted">Automatically backup on changes</div>
              </div>
              <button
                onClick={() => setAutoBackup(!autoBackup)}
                className={`relative w-11 h-6 rounded-full transition-colors ${autoBackup ? 'bg-accent-emerald' : 'bg-bg-tertiary border border-border-subtle'}`}
              >
                <motion.div
                  className="w-5 h-5 rounded-full bg-white shadow-lg"
                  animate={{ x: autoBackup ? 28 : 2 }}
                  transition={{ type: 'spring', stiffness: 300, damping: 20 }}
                />
              </button>
            </div>
          </div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="glass-card p-6"
        >
          <div className="flex items-center gap-2 mb-6">
            <Settings className="w-5 h-5 text-accent-cyan" />
            <h2 className="text-xl font-semibold">Preferences</h2>
          </div>

          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium text-text-primary">Notifications</div>
                <div className="text-sm text-text-muted">Toast notifications for actions</div>
              </div>
              <button
                onClick={() => setNotifications(!notifications)}
                className={`relative w-11 h-6 rounded-full transition-colors ${notifications ? 'bg-accent-cyan' : 'bg-bg-tertiary border border-border-subtle'}`}
              >
                <motion.div
                  className="w-5 h-5 rounded-full bg-white shadow-lg"
                  animate={{ x: notifications ? 28 : 2 }}
                  transition={{ type: 'spring', stiffness: 300, damping: 20 }}
                />
              </button>
            </div>

            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium text-text-primary">Analytics</div>
                <div className="text-sm text-text-muted">Anonymous usage statistics</div>
              </div>
              <button
                onClick={() => setAnalytics(!analytics)}
                className={`relative w-11 h-6 rounded-full transition-colors ${analytics ? 'bg-accent-cyan' : 'bg-bg-tertiary border border-border-subtle'}`}
              >
                <motion.div
                  className="w-5 h-5 rounded-full bg-white shadow-lg"
                  animate={{ x: analytics ? 28 : 2 }}
                  transition={{ type: 'spring', stiffness: 300, damping: 20 }}
                />
              </button>
            </div>

            <div className="flex items-center justify-between">
              <div>
                <div className="font-medium text-text-primary">Auto-save Drafts</div>
                <div className="text-sm text-text-muted">Persist unsaved changes locally</div>
              </div>
              <Badge variant="success" className="text-xs">Enabled</Badge>
            </div>
          </div>

          <div className="mt-6 pt-6 border-t border-border-subtle">
            <div className="flex items-center gap-2 mb-4 text-warning">
              <AlertTriangle className="w-5 h-5" />
              <h3 className="font-semibold">Danger Zone</h3>
            </div>
            <Button variant="secondary" onClick={() => setShowResetConfirm(true)} className="w-full justify-start gap-3 border-error/30 text-error hover:bg-error/10">
              <Trash2 className="w-4 h-4" />
              <span>Reset to Demo Defaults</span>
            </Button>
            <p className="text-xs text-text-muted mt-2">This will erase all custom settings and restore the original demo configuration.</p>
          </div>
        </motion.div>
      </div>

      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="glass-card p-6"
      >
        <div className="flex items-center gap-2 mb-6">
          <Info className="w-5 h-5 text-accent-cyan" />
          <h2 className="text-xl font-semibold">System Information</h2>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-sm">
          <div className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle">
            <div className="text-text-muted">Version</div>
            <div className="font-medium text-text-primary mono-text">1.0.0</div>
          </div>
          <div className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle">
            <div className="text-text-muted">Build Date</div>
            <div className="font-medium text-text-primary mono-text">2026-12-01</div>
          </div>
          <div className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle">
            <div className="text-text-muted">React</div>
            <div className="font-medium text-text-primary mono-text">19.0.0</div>
          </div>
          <div className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle">
            <div className="text-text-muted">Tailwind CSS</div>
            <div className="font-medium text-text-primary mono-text">4.0.0</div>
          </div>
        </div>
      </motion.div>

      <Modal isOpen={showClaudeMdEditor} onClose={() => setShowClaudeMdEditor(false)} title="Edit CLAUDE.md" size="xl">
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-sm text-text-muted">
            <Code className="w-4 h-4" />
            <span>Markdown syntax supported. Changes apply immediately to agent behavior.</span>
          </div>
          <textarea
            value={claudeMd}
            onChange={(e) => setClaudeMd(e.target.value)}
            className="input-field min-h-[400px] resize-none font-mono text-sm"
            spellCheck={false}
          />
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" onClick={() => setShowClaudeMdEditor(false)}>Cancel</Button>
            <Button onClick={() => { setShowClaudeMdEditor(false); showToast('CLAUDE.md saved', 'success'); }}>
              <Save className="w-4 h-4 mr-2" />
              Save Changes
            </Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={showImportModal} onClose={() => { setShowImportModal(false); setImportFile(null); setImportPreview(''); }} title="Confirm Import" size="lg">
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-warning">
            <AlertTriangle className="w-5 h-5" />
            <div className="font-medium">This will overwrite your current configuration.</div>
          </div>
          <div className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle max-h-60 overflow-auto text-sm text-text-secondary font-mono whitespace-pre-wrap">
            {importPreview}
          </div>
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" onClick={() => { setShowImportModal(false); setImportFile(null); setImportPreview(''); }}>Cancel</Button>
            <Button onClick={confirmImport} disabled={!importFile}>
              <Check className="w-4 h-4 mr-2" />
              Confirm Import
            </Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={showResetConfirm} onClose={() => setShowResetConfirm(false)} title="Reset to Demo Defaults">
        <div className="space-y-4">
          <div className="flex items-center gap-2 text-warning">
            <AlertTriangle className="w-5 h-5" />
            <div className="font-medium">This action cannot be undone.</div>
          </div>
          <p className="text-text-secondary">All custom settings, theme, CLAUDE.md, and preferences will be restored to the original demo configuration. Your kanban boards, insights, and audit history will NOT be affected (those are stored separately).</p>
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" onClick={() => setShowResetConfirm(false)}>Cancel</Button>
            <Button variant="secondary" onClick={resetToDemo} className="border-error text-error hover:bg-error/10">
              <Trash2 className="w-4 h-4 mr-2" />
              Reset Everything
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};