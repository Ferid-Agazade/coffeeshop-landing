export type ThemeMode = "cyber-cyan" | "electric-violet" | "emerald-matrix";

export type TaskStatus = "Running" | "Completed" | "Queued" | "Paused";

export type AgentStatus = "idle" | "active" | "completed" | "error";

export type KPI = {
  id: string;
  label: string;
  value: string | number;
  change: string;
  trend: "up" | "down" | "neutral";
  icon: string;
  color: string;
};

export type ActivityItem = {
  id: string;
  agent: string;
  action: string;
  status: TaskStatus;
  timestamp: string;
  duration?: string;
  tokens?: number;
};

export type KanbanColumn = {
  id: string;
  title: string;
  color: string;
  itemIds: string[];
};

export type KanbanItem = {
  id: string;
  title: string;
  description: string;
  status: string;
  tags: string[];
  dueDate?: string;
  progress: number;
  viralPotential?: number;
  createdAt: string;
  updatedAt: string;
};

export type AuditCheck = {
  id: number;
  name: string;
  category: string;
  passed: boolean;
  critical: boolean;
  details: string;
  fixCode?: string;
};

export type AuditResult = {
  id: string;
  url: string;
  score: number;
  status: "pending" | "running" | "completed" | "error";
  checks: AuditCheck[];
  createdAt: string;
};

export type InsightItem = {
  id: string;
  title: string;
  source: string;
  tags: string[];
  viralPotential: number;
  summary: string;
  content: string;
  createdAt: string;
  inContentPlan: boolean;
};

export type MCPServer = {
  id: string;
  name: string;
  description: string;
  category: string;
  enabled: boolean;
  tokenCost: number;
  icon: string;
};

export type AppData = {
  theme: ThemeMode;
  kanban: { columns: KanbanColumn[]; items: KanbanItem[] };
  insights: InsightItem[];
  audits: AuditResult[];
  mcpServers: MCPServer[];
  settings: Record<string, unknown>;
  version: number;
};

export const DEMO_DATA_VERSION = 1;