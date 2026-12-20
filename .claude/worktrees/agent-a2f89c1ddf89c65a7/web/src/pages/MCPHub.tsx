import { motion, AnimatePresence } from 'framer-motion';
import { useState, useCallback, useMemo } from 'react';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { Modal } from '../components/ui/modal';
import { ProgressRing } from '../components/ui/progress-ring';
import { Input } from '../components/ui/input';
import { Server, Cpu, Database, Globe, Zap, Shield, FileCode, Terminal, Cloud, Brain, Settings, Plus, Minus, Check, X, Eye, Edit, Trash2, Download, Upload, RefreshCw } from 'lucide-react';

const MCP_SERVERS = [
  { id: '1', name: 'Filesystem MCP', description: 'Local file operations: read, write, list, search', category: 'Core', enabled: true, tokenCost: 500, icon: 'FileCode' },
  { id: '2', name: 'GitHub MCP', description: 'Repository management, issues, PRs, actions', category: 'Development', enabled: true, tokenCost: 800, icon: 'Globe' },
  { id: '3', name: 'PostgreSQL MCP', description: 'Database queries, migrations, schema inspection', category: 'Database', enabled: false, tokenCost: 1200, icon: 'Database' },
  { id: '4', name: 'Browser MCP', description: 'Web scraping, automation, screenshots', category: 'Web', enabled: true, tokenCost: 2000, icon: 'Globe' },
  { id: '5', name: 'Memory MCP', description: 'Persistent knowledge graph, entity relations', category: 'Core', enabled: true, tokenCost: 300, icon: 'Brain' },
  { id: '6', name: 'Terminal MCP', description: 'Command execution, process management', category: 'Core', enabled: false, tokenCost: 1000, icon: 'Terminal' },
  { id: '7', name: 'AWS MCP', description: 'Cloud resource management, Lambda, S3, EC2', category: 'Cloud', enabled: false, tokenCost: 1500, icon: 'Cloud' },
  { id: '8', name: 'Redis MCP', description: 'Cache operations, pub/sub, rate limiting', category: 'Database', enabled: true, tokenCost: 400, icon: 'Database' },
  { id: '9', name: 'Slack MCP', description: 'Channel messages, user management, workflows', category: 'Communication', enabled: false, tokenCost: 600, icon: 'Zap' },
  { id: '10', name: 'Notion MCP', description: 'Page CRUD, database queries, search', category: 'Productivity', enabled: true, tokenCost: 900, icon: 'FileCode' },
  { id: '11', name: 'Docker MCP', description: 'Container lifecycle, compose, logs', category: 'DevOps', enabled: false, tokenCost: 1100, icon: 'Server' },
  { id: '12', name: 'GraphQL MCP', description: 'Schema introspection, query execution', category: 'Development', enabled: true, tokenCost: 700, icon: 'Cpu' },
];

const AGENT_FLEET = [
  { id: 'agent-1', name: 'SEO Auditor', status: 'idle', description: '17-check deep audit pipeline', tokensUsed: 0, maxTokens: 32000 },
  { id: 'agent-2', name: 'Content Writer', status: 'active', description: 'Viral hook & article generation', tokensUsed: 12400, maxTokens: 32000 },
  { id: 'agent-3', name: 'Code Generator', status: 'completed', description: 'React/TypeScript scaffolding', tokensUsed: 28500, maxTokens: 64000 },
  { id: 'agent-4', name: 'Data Analyst', status: 'idle', description: 'Trend extraction & visualization', tokensUsed: 0, maxTokens: 32000 },
  { id: 'agent-5', name: 'Research Agent', status: 'paused', description: 'Web search & synthesis', tokensUsed: 5600, maxTokens: 32000 },
  { id: 'agent-6', name: 'Video Editor', status: 'idle', description: 'Short-form clipping & captions', tokensUsed: 0, maxTokens: 64000 },
];

const ICON_MAP: Record<string, React.ReactNode> = {
  FileCode: <FileCode className="w-5 h-5" />,
  Globe: <Globe className="w-5 h-5" />,
  Database: <Database className="w-5 h-5" />,
  Brain: <Brain className="w-5 h-5" />,
  Terminal: <Terminal className="w-5 h-5" />,
  Cloud: <Cloud className="w-5 h-5" />,
  Zap: <Zap className="w-5 h-5" />,
  Server: <Server className="w-5 h-5" />,
  Cpu: <Cpu className="w-5 h-5" />,
  Shield: <Shield className="w-5 h-5" />,
};

const CATEGORY_COLORS: Record<string, string> = {
  'Core': '#00e5ff',
  'Development': '#b36bff',
  'Database': '#10f29a',
  'Web': '#ffb800',
  'Cloud': '#ff4d6a',
  'Communication': '#00e5ff',
  'Productivity': '#10f29a',
  'DevOps': '#b36bff',
};

export const MCPHub = () => {
  const [servers, setServers] = useState(MCP_SERVERS);
  const [showAddModal, setShowAddModal] = useState(false);
  const [editingServer, setEditingServer] = useState<typeof MCP_SERVERS[0] | null>(null);
  const [newServer, setNewServer] = useState({ name: '', description: '', category: 'Core', tokenCost: 500, icon: 'FileCode' });
  const [contextBudget, setContextBudget] = useState(128000);
  const [reservedTokens, setReservedTokens] = useState(32000);

  const toggleServer = useCallback((id: string) => {
    setServers(prev => prev.map(s => s.id === id ? { ...s, enabled: !s.enabled } : s));
  }, []);

  const deleteServer = useCallback((id: string) => {
    setServers(prev => prev.filter(s => s.id !== id));
  }, []);

  const addServer = useCallback(() => {
    if (!newServer.name.trim()) return;
    const server = {
      id: Date.now().toString(),
      ...newServer,
      enabled: false,
    };
    setServers(prev => [...prev, server]);
    setNewServer({ name: '', description: '', category: 'Core', tokenCost: 500, icon: 'FileCode' });
    setShowAddModal(false);
  }, [newServer]);

  const updateServer = useCallback(() => {
    if (!editingServer) return;
    setServers(prev => prev.map(s => s.id === editingServer.id ? editingServer : s));
    setEditingServer(null);
  }, [editingServer]);

  const totalEnabledCost = useMemo(() =>
    servers.filter(s => s.enabled).reduce((sum, s) => sum + s.tokenCost, 0), [servers]);

  const availableTokens = contextBudget - reservedTokens - totalEnabledCost;
  const usagePercent = ((totalEnabledCost + reservedTokens) / contextBudget) * 100;

  const getStatusConfig = (status: string) => {
    const configs: Record<string, { color: string; bg: string; icon: React.ReactNode; label: string }> = {
      active: { color: '#10f29a', bg: 'bg-success/10', icon: <Check className="w-3 h-3" />, label: 'Active' },
      idle: { color: '#00e5ff', bg: 'bg-info/10', icon: <Cpu className="w-3 h-3" />, label: 'Idle' },
      completed: { color: '#b36bff', bg: 'bg-accent-violet/10', icon: <Check className="w-3 h-3" />, label: 'Completed' },
      paused: { color: '#ffb800', bg: 'bg-warning/10', icon: <RefreshCw className="w-3 h-3 animate-spin" />, label: 'Paused' },
      error: { color: '#ff4d6a', bg: 'bg-error/10', icon: <X className="w-3 h-3" />, label: 'Error' },
    };
    return configs[status] || configs.idle;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold font-display tracking-tight">MCP & Agent Hub</h1>
          <p className="text-text-muted mt-1">Manage MCP servers, agent fleet & context budgets</p>
        </div>
        <Button onClick={() => setShowAddModal(true)}>
          <Plus className="w-4 h-4 mr-2" />
          <span>Add MCP Server</span>
        </Button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-card p-6"
          >
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-2">
                <Server className="w-5 h-5 text-accent-cyan" />
                <h2 className="text-xl font-semibold">MCP Servers</h2>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant="info">{servers.filter(s => s.enabled).length} Enabled</Badge>
                <Badge variant="neutral">{servers.length} Total</Badge>
              </div>
            </div>

            <div className="space-y-3">
              {servers.map((server, index) => (
                <motion.div
                  key={server.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: index * 0.05 }}
                  className="p-4 rounded-lg bg-bg-tertiary/50 border border-border-subtle flex items-center justify-between gap-4 group"
                >
                  <div className="flex items-center gap-4 flex-1 min-w-0">
                    <div className={`w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0`} style={{ backgroundColor: `${CATEGORY_COLORS[server.category] || '#94a3b8'}20` }}>
                      {ICON_MAP[server.icon] && <span style={{ color: CATEGORY_COLORS[server.category] || '#94a3b8' }}>{ICON_MAP[server.icon]}</span>}
                    </div>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="font-medium text-text-primary truncate">{server.name}</span>
                        <Badge variant="neutral" className="text-xs">{server.category}</Badge>
                        <Badge variant={server.enabled ? 'success' : 'neutral'} className="text-xs">
                          {server.enabled ? 'Enabled' : 'Disabled'}
                        </Badge>
                      </div>
                      <div className="text-sm text-text-muted mt-1 truncate">{server.description}</div>
                      <div className="text-xs text-text-muted mt-1">Token cost: <span className="mono-text font-medium" style={{ color: CATEGORY_COLORS[server.category] }}>{server.tokenCost.toLocaleString()}</span>/call</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => { setEditingServer(server); }}
                      className="p-2 rounded hover:bg-bg-tertiary text-text-muted hover:text-text-primary"
                    >
                      <Edit className="w-4 h-4" />
                    </button>
                    <button
                      onClick={() => toggleServer(server.id)}
                      className={`relative w-11 h-6 rounded-full transition-colors ${server.enabled ? 'bg-accent-cyan' : 'bg-bg-tertiary border border-border-subtle'}`}
                    >
                      <motion.div
                        className="w-5 h-5 rounded-full bg-white shadow-lg"
                        animate={{ x: server.enabled ? 28 : 2 }}
                        transition={{ type: 'spring', stiffness: 300, damping: 20 }}
                      />
                    </button>
                    <button
                      onClick={() => deleteServer(server.id)}
                      className="p-2 rounded hover:bg-error/10 text-text-muted hover:text-error opacity-0 group-hover:opacity-100 transition-opacity"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </motion.div>
              ))}
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="glass-card p-6"
          >
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-2">
                <Brain className="w-5 h-5 text-accent-cyan" />
                <h2 className="text-xl font-semibold">Agent Fleet</h2>
              </div>
              <Badge variant="info">{AGENT_FLEET.filter(a => a.status === 'active').length} Active</Badge>
            </div>

            <div className="space-y-3">
              {AGENT_FLEET.map((agent, index) => {
                const statusConfig = getStatusConfig(agent.status);
                const progress = (agent.tokensUsed / agent.maxTokens) * 100;
                return (
                  <motion.div
                    key={agent.id}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                    className="p-4 rounded-lg bg-bg-tertiary/50 border border-border-subtle"
                  >
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center gap-3">
                        <div className={`w-10 h-10 rounded-lg flex items-center justify-center ${statusConfig.bg}`} style={{ color: statusConfig.color }}>
                          {statusConfig.icon}
                        </div>
                        <div>
                          <div className="font-medium text-text-primary">{agent.name}</div>
                          <div className="text-sm text-text-muted">{agent.description}</div>
                        </div>
                      </div>
                      <Badge variant={agent.status === 'active' ? 'success' : agent.status === 'completed' ? 'info' : agent.status === 'paused' ? 'warning' : agent.status === 'error' ? 'error' : 'neutral'} className="text-xs">
                        {statusConfig.label}
                      </Badge>
                    </div>

                    <div className="space-y-2">
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-text-secondary">Context Usage</span>
                        <span className="mono-text font-medium text-text-primary">{agent.tokensUsed.toLocaleString()} / {agent.maxTokens.toLocaleString()}</span>
                      </div>
                      <div className="h-2 bg-bg-secondary rounded-full overflow-hidden">
                        <motion.div
                          className="h-full rounded-full"
                          style={{ backgroundColor: statusConfig.color, width: `${progress}%` }}
                          initial={{ width: 0 }}
                          animate={{ width: `${progress}%` }}
                          transition={{ duration: 0.5 }}
                        />
                      </div>
                      <div className="flex items-center justify-between text-xs text-text-muted">
                        <span>{Math.round(progress)}% used</span>
                        <span>{(agent.maxTokens - agent.tokensUsed).toLocaleString()} tokens remaining</span>
                      </div>
                    </div>
                  </motion.div>
                );
              })}
            </div>
          </motion.div>
        </div>

        <div className="space-y-6">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="glass-card p-6"
          >
            <div className="flex items-center gap-2 mb-6">
              <Cpu className="w-5 h-5 text-accent-cyan" />
              <h2 className="text-xl font-semibold">Context Budget</h2>
            </div>

            <div className="flex items-center justify-center gap-8 mb-6">
              <ProgressRing
                progress={Math.min(usagePercent, 100)}
                size={140}
                color={usagePercent > 90 ? '#ff4d6a' : usagePercent > 70 ? '#ffb800' : '#00e5ff'}
                strokeWidth={8}
              />
              <div className="text-center">
                <div className="text-4xl font-bold text-text-primary mono-text">{Math.min(usagePercent, 100).toFixed(1)}%</div>
                <div className="text-text-muted text-sm">Budget Used</div>
                <div className="mt-4 text-sm text-text-secondary">
                  {availableTokens >= 0 ? (
                    <>
                      <span className="text-success">{availableTokens.toLocaleString()}</span> tokens available
                    </>
                  ) : (
                    <>
                      <span className="text-error">{Math.abs(availableTokens).toLocaleString()}</span> tokens over budget
                    </>
                  )}
                </div>
              </div>
            </div>

            <div className="space-y-4">
              <div>
                <div className="flex items-center justify-between text-sm mb-2">
                  <span className="text-text-secondary">Total Context Window</span>
                  <span className="mono-text font-medium text-text-primary">{contextBudget.toLocaleString()} tokens</span>
                </div>
                <input
                  type="range"
                  min="32000"
                  max="200000"
                  step="8000"
                  value={contextBudget}
                  onChange={(e) => setContextBudget(parseInt(e.target.value))}
                  className="w-full accent-accent-cyan"
                />
              </div>

              <div>
                <div className="flex items-center justify-between text-sm mb-2">
                  <span className="text-text-secondary">Reserved for System</span>
                  <span className="mono-text font-medium text-text-primary">{reservedTokens.toLocaleString()} tokens</span>
                </div>
                <input
                  type="range"
                  min="8000"
                  max="64000"
                  step="4000"
                  value={reservedTokens}
                  onChange={(e) => setReservedTokens(parseInt(e.target.value))}
                  className="w-full accent-accent-violet"
                />
              </div>

              <div className="pt-4 border-t border-border-subtle space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-text-secondary">Enabled MCP Servers</span>
                  <span className="mono-text font-medium" style={{ color: availableTokens >= 0 ? '#10f29a' : '#ff4d6a' }}>{totalEnabledCost.toLocaleString()} tokens</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-secondary">System Reserved</span>
                  <span className="mono-text font-medium text-text-primary">{reservedTokens.toLocaleString()} tokens</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-text-secondary">Total Allocated</span>
                  <span className="mono-text font-medium text-text-primary">{(totalEnabledCost + reservedTokens).toLocaleString()} tokens</span>
                </div>
                <div className="h-px bg-border-subtle my-2" />
                <div className="flex justify-between font-medium">
                  <span className="text-text-primary">Available for Agents</span>
                  <span className="mono-text" style={{ color: availableTokens >= 0 ? '#10f29a' : '#ff4d6a' }}>{availableTokens >= 0 ? availableTokens.toLocaleString() : `-${Math.abs(availableTokens).toLocaleString()}`} tokens</span>
                </div>
              </div>

              <Button variant={availableTokens >= 0 ? 'primary' : 'secondary'} className="w-full" disabled={availableTokens < 0}>
                {availableTokens >= 0 ? 'Budget OK - Ready to Deploy' : 'Over Budget - Disable Servers'}
              </Button>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass-card p-6"
          >
            <div className="flex items-center gap-2 mb-4">
              <Settings className="w-5 h-5 text-accent-cyan" />
              <h3 className="font-semibold">Quick Actions</h3>
            </div>
            <div className="space-y-2">
              <Button variant="secondary" className="w-full justify-start gap-3">
                <RefreshCw className="w-4 h-4" />
                <span>Refresh All Servers</span>
              </Button>
              <Button variant="secondary" className="w-full justify-start gap-3">
                <Download className="w-4 h-4" />
                <span>Export Config</span>
              </Button>
              <Button variant="secondary" className="w-full justify-start gap-3">
                <Upload className="w-4 h-4" />
                <span>Import Config</span>
              </Button>
              <Button variant="secondary" className="w-full justify-start gap-3">
                <Shield className="w-4 h-4" />
                <span>Validate Permissions</span>
              </Button>
            </div>
          </motion.div>
        </div>
      </div>

      <Modal isOpen={showAddModal} onClose={() => { setShowAddModal(false); setNewServer({ name: '', description: '', category: 'Core', tokenCost: 500, icon: 'FileCode' }); }} title="Add MCP Server">
        <div className="space-y-4">
          <Input
            placeholder="Server Name (e.g., Custom API MCP)"
            value={newServer.name}
            onChange={(e) => setNewServer({...newServer, name: e.target.value})}
            autoFocus
          />
          <textarea
            className="input-field min-h-[80px] resize-none"
            placeholder="Description"
            value={newServer.description}
            onChange={(e) => setNewServer({...newServer, description: e.target.value})}
          />
          <div className="grid grid-cols-2 gap-4">
            <select
              value={newServer.category}
              onChange={(e) => setNewServer({...newServer, category: e.target.value})}
              className="input-field"
            >
              {['Core', 'Development', 'Database', 'Web', 'Cloud', 'Communication', 'Productivity', 'DevOps'].map(c => (
                <option key={c} value={c}>{c}</option>
              ))}
            </select>
            <select
              value={newServer.icon}
              onChange={(e) => setNewServer({...newServer, icon: e.target.value})}
              className="input-field"
            >
              {['FileCode', 'Globe', 'Database', 'Brain', 'Terminal', 'Cloud', 'Zap', 'Server', 'Cpu', 'Shield'].map(i => (
                <option key={i} value={i}>{i}</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-text-secondary mb-2">Token Cost per Call</label>
            <input
              type="number"
              min="100"
              max="5000"
              step="100"
              value={newServer.tokenCost}
              onChange={(e) => setNewServer({...newServer, tokenCost: parseInt(e.target.value)})}
              className="input-field"
            />
          </div>
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="secondary" onClick={() => { setShowAddModal(false); setNewServer({ name: '', description: '', category: 'Core', tokenCost: 500, icon: 'FileCode' }); }}>Cancel</Button>
            <Button onClick={addServer} disabled={!newServer.name.trim()}>Add Server</Button>
          </div>
        </div>
      </Modal>

      <Modal isOpen={!!editingServer} onClose={() => setEditingServer(null)} title={`Edit: ${editingServer?.name}`}>
        {editingServer && (
          <div className="space-y-4">
            <Input
              placeholder="Server Name"
              value={editingServer.name}
              onChange={(e) => setEditingServer({...editingServer, name: e.target.value})}
              autoFocus
            />
            <textarea
              className="input-field min-h-[80px] resize-none"
              placeholder="Description"
              value={editingServer.description}
              onChange={(e) => setEditingServer({...editingServer, description: e.target.value})}
            />
            <div className="grid grid-cols-2 gap-4">
              <select
                value={editingServer.category}
                onChange={(e) => setEditingServer({...editingServer, category: e.target.value})}
                className="input-field"
              >
                {['Core', 'Development', 'Database', 'Web', 'Cloud', 'Communication', 'Productivity', 'DevOps'].map(c => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
              <select
                value={editingServer.icon}
                onChange={(e) => setEditingServer({...editingServer, icon: e.target.value})}
                className="input-field"
              >
                {['FileCode', 'Globe', 'Database', 'Brain', 'Terminal', 'Cloud', 'Zap', 'Server', 'Cpu', 'Shield'].map(i => (
                  <option key={i} value={i}>{i}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-text-secondary mb-2">Token Cost per Call</label>
              <input
                type="number"
                min="100"
                max="5000"
                step="100"
                value={editingServer.tokenCost}
                onChange={(e) => setEditingServer({...editingServer, tokenCost: parseInt(e.target.value)})}
                className="input-field"
              />
            </div>
            <div className="flex justify-end gap-3 pt-4">
              <Button variant="secondary" onClick={() => setEditingServer(null)}>Cancel</Button>
              <Button onClick={updateServer} disabled={!editingServer.name.trim()}>Save Changes</Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};