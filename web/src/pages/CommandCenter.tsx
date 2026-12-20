import { motion } from 'framer-motion';
import { KPICard } from '../components/ui/kpi-card';
import { ActivityFeed } from '../components/ui/activity-feed';
import { ProgressRing } from '../components/ui/progress-ring';
import { Chart } from '../components/ui/chart';
import { SpotlightCard } from '../components/ui/spotlight-card';
import { Button } from '../components/ui/button';
import { Badge } from '../components/ui/badge';
import { TrendingUp, Users, Star, MessageCircle, Terminal, Check, AlertCircle, Circle, X, Zap, Brain, Target } from 'lucide-react';
import { useState } from 'react';

export const CommandCenter = () => {
  const [timeRange, setTimeRange] = useState<'24h' | '7d' | '30d'>('7d');

  const chartData = [
    { name: '00:00', tokens: 1200, speed: 85, agents: 3 },
    { name: '04:00', tokens: 800, speed: 92, agents: 2 },
    { name: '08:00', tokens: 2100, speed: 78, agents: 5 },
    { name: '12:00', tokens: 3200, speed: 88, agents: 7 },
    { name: '16:00', tokens: 2800, speed: 82, agents: 6 },
    { name: '20:00', tokens: 1900, speed: 90, agents: 4 },
  ];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold font-display tracking-tight">Command Center</h1>
          <p className="text-text-muted mt-1">Real-time overview of your AI agent fleet and performance metrics</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1 bg-bg-tertiary rounded-lg p-1 border border-border-subtle">
            {(['24h', '7d', '30d'] as const).map((range) => (
              <button
                key={range}
                onClick={() => setTimeRange(range)}
                className={`px-3 py-1.5 text-sm rounded-md transition-all duration-200 ${
                  timeRange === range
                    ? 'bg-accent-cyan/20 text-accent-cyan font-medium'
                    : 'text-text-secondary hover:text-text-primary'
                }`}
              >
                {range}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard
          label="Tokens Saved"
          value="2.3M"
          change="+18%"
          trend="up"
          icon={<TrendingUp className="w-6 h-6" />}
          color="#10f29a"
          delay={1}
        />
        <KPICard
          label="Active Sub-Agents"
          value="8"
          change="+2"
          trend="up"
          icon={<Users className="w-6 h-6" />}
          color="#b36bff"
          delay={2}
        />
        <KPICard
          label="SEO/GEO Score"
          value="87/100"
          change="+5"
          trend="up"
          icon={<Star className="w-6 h-6" />}
          color="#00e5ff"
          delay={3}
        />
        <KPICard
          label="Scenarios Generated"
          value="42"
          change="+7"
          trend="up"
          icon={<MessageCircle className="w-6 h-6" />}
          color="#ffb800"
          delay={4}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <SpotlightCard className="p-0">
            <div className="p-6 border-b border-border-subtle flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Zap className="w-5 h-5 text-accent-cyan" />
                <h2 className="text-xl font-semibold">Token Usage & Agent Speed</h2>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant="info">Live</Badge>
                <Badge variant="success">8 Active</Badge>
              </div>
            </div>
            <div className="p-6 h-80">
              <Chart
                data={chartData}
                xKey="name"
                yKeys={[
                  { key: 'tokens', color: '#00e5ff', name: 'Tokens Used' },
                  { key: 'speed', color: '#b36bff', name: 'Speed (tokens/s)' },
                  { key: 'agents', color: '#10f29a', name: 'Active Agents' },
                ]}
                type="area"
                height={300}
              />
            </div>
          </SpotlightCard>

          <SpotlightCard>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Terminal className="w-5 h-5 text-accent-cyan" />
                <h2 className="text-xl font-semibold">Activity Feed</h2>
              </div>
            </div>
            <ActivityFeed
              activities={[
                { id: "1", agent: "Claude-Code-1", action: "Compiling frontend build", status: "Completed", timestamp: "2 min ago", duration: "1m 42s", tokens: 1250 },
                { id: "2", agent: "Claude-Code-2", action: "Analyzing SEO metrics", status: "Running", timestamp: "4 min ago", duration: "-", tokens: 890 },
                { id: "3", agent: "Claude-Code-3", action: "Generating content plan", status: "Queued", timestamp: "8 min ago", duration: "-", tokens: 650 },
                { id: "4", agent: "Claude-Code-4", action: "Running MCP parser", status: "Completed", timestamp: "15 min ago", duration: "3m 15s", tokens: 2100 },
                { id: "5", agent: "Claude-Code-5", action: "Scanning YouTube trends", status: "Completed", timestamp: "22 min ago", duration: "5m 30s", tokens: 1850 },
                { id: "6", agent: "Claude-Code-6", action: "Updating agent configs", status: "Running", timestamp: "28 min ago", duration: "2m 10s", tokens: 970 },
              ]}
            />
          </SpotlightCard>
        </div>

        <div className="space-y-6">
          <SpotlightCard>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Brain className="w-5 h-5 text-accent-cyan" />
                <h2 className="text-xl font-semibold">Agent Fleet</h2>
              </div>
            </div>
            <div className="space-y-3">
              {[
                { name: "Claude-Code-1", status: "idle", lastActive: "10 min ago" },
                { name: "Claude-Code-2", status: "active", lastActive: "2 min ago" },
                { name: "Claude-Code-3", status: "active", lastActive: "4 min ago" },
                { name: "Claude-Code-4", status: "completed", lastActive: "15 min ago" },
                { name: "Claude-Code-5", status: "idle", lastActive: "22 min ago" },
                { name: "Claude-Code-6", status: "active", lastActive: "28 min ago" },
                { name: "Claude-Code-7", status: "idle", lastActive: "35 min ago" },
                { name: "Claude-Code-8", status: "idle", lastActive: "42 min ago" },
              ].map((agent, i) => (
                <motion.div
                  key={agent.name}
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: i * 0.05 }}
                  className={`p-4 rounded-lg glass-card ${agent.status === 'active' ? 'border-success/30' : 'border-border-subtle'}`}
                >
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className={`w-2 h-2 rounded-full ${
                        agent.status === 'active' ? 'bg-success animate-pulse' :
                        agent.status === 'completed' ? 'bg-info' :
                        'bg-gray-400'
                      }`}></div>
                      <div>
                        <div className="text-sm font-medium text-text-primary">{agent.name}</div>
                        <div className="text-xs text-text-muted capitalize">{agent.status}</div>
                      </div>
                    </div>
                    <div className="text-xs text-text-muted">{agent.lastActive}</div>
                  </div>
                </motion.div>
              ))}
            </div>
          </SpotlightCard>

          <SpotlightCard>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Target className="w-5 h-5 text-accent-cyan" />
                <h2 className="text-xl font-semibold">SEO/GEO Score</h2>
              </div>
            </div>
            <div className="flex items-center justify-center gap-8">
              <ProgressRing progress={87} size={140} color="#10f29a" />
              <div>
                <div className="text-4xl font-bold text-text-primary mono-text">87/100</div>
                <div className="text-text-muted text-sm mt-1">Overall Visibility</div>
                <div className="flex items-center gap-2 mt-4">
                  <div className="w-3 h-3 rounded-full bg-success"></div>
                  <span className="text-sm text-success">Citation Ready</span>
                </div>
                <div className="flex items-center gap-2 mt-2">
                  <div className="w-3 h-3 rounded-full bg-info"></div>
                  <span className="text-sm text-info">Schema Valid</span>
                </div>
                <div className="flex items-center gap-2 mt-2">
                  <div className="w-3 h-3 rounded-full bg-warning"></div>
                  <span className="text-sm text-warning">CWV Needs Work</span>
                </div>
              </div>
            </div>
          </SpotlightCard>

          <SpotlightCard>
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center gap-2">
                <Zap className="w-5 h-5 text-accent-cyan" />
                <h2 className="text-xl font-semibold">Quick Actions</h2>
              </div>
            </div>
            <div className="space-y-3">
              <Button variant="secondary" className="w-full justify-start gap-3">
                <Brain className="w-5 h-5" />
                <span>Run Full SEO Audit</span>
              </Button>
              <Button variant="secondary" className="w-full justify-start gap-3">
                <Target className="w-5 h-5" />
                <span>Generate Content Plan</span>
              </Button>
              <Button variant="secondary" className="w-full justify-start gap-3">
                <Users className="w-5 h-5" />
                <span>Deploy New Agent</span>
              </Button>
              <Button variant="secondary" className="w-full justify-start gap-3">
                <TrendingUp className="w-5 h-5" />
                <span>Optimize Token Usage</span>
              </Button>
            </div>
          </SpotlightCard>
        </div>
      </div>
    </div>
  );
};