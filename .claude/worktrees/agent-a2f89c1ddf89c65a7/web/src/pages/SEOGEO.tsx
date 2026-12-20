import { motion, AnimatePresence } from 'framer-motion';
import { useState, useCallback, useEffect } from 'react';
import { KPICard } from '../components/ui/kpi-card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Badge } from '../components/ui/badge';
import { Modal } from '../components/ui/modal';
import { ProgressRing } from '../components/ui/progress-ring';
import { Search, Check, X, AlertCircle, FileCode, Copy, Globe, Brain, Zap, Target, RotateCcw } from 'lucide-react';

const AUDIT_CHECKS = [
  { id: 1, name: "Title Tag", category: "Title/Meta", critical: true, description: "Check title length and keyword placement" },
  { id: 2, name: "Meta Description", category: "Title/Meta", critical: true, description: "Verify meta description exists and is optimal length" },
  { id: 3, name: "Schema.org JSON-LD", category: "Schema.org JSON-LD", critical: false, description: "Validate structured data markup" },
  { id: 4, name: "Open Graph Tags", category: "Schema.org JSON-LD", critical: false, description: "Check OG tags for social sharing" },
  { id: 5, name: "Twitter Cards", category: "Schema.org JSON-LD", critical: false, description: "Validate Twitter card implementation" },
  { id: 6, name: "Sitemap.xml", category: "Sitemap", critical: true, description: "Verify sitemap exists and is accessible" },
  { id: 7, name: "Robots.txt", category: "Sitemap", critical: true, description: "Check robots.txt configuration" },
  { id: 8, name: "ChatGPT Citation Readiness", category: "ChatGPT/Perplexity Citation", critical: false, description: "Content structure for AI citation" },
  { id: 9, name: "Perplexity Source Quality", category: "ChatGPT/Perplexity Citation", critical: false, description: "Authority signals for AI search" },
  { id: 10, name: "Core Web Vitals - LCP", category: "Core Web Vitals", critical: true, description: "Largest Contentful Paint < 2.5s" },
  { id: 11, name: "Core Web Vitals - FID", category: "Core Web Vitals", critical: true, description: "First Input Delay < 100ms" },
  { id: 12, name: "Core Web Vitals - CLS", category: "Core Web Vitals", critical: true, description: "Cumulative Layout Shift < 0.1" },
  { id: 13, name: "Mobile Usability", category: "Core Web Vitals", critical: true, description: "Mobile-friendly test" },
  { id: 14, name: "HTTPS & Security", category: "Technical", critical: true, description: "SSL certificate and security headers" },
  { id: 15, name: "Page Speed Index", category: "Technical", critical: false, description: "Speed index < 3.4s" },
  { id: 16, name: "Content Quality Score", category: "Content", critical: false, description: "E-E-A-T signals and depth" },
  { id: 17, name: "Internal Linking", category: "Content", critical: false, description: "Anchor text and link structure" },
];

const FIX_SNIPPETS: Record<number, string> = {
  3: `{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Your Article Title",
  "author": { "@type": "Person", "name": "Author Name" },
  "datePublished": "2026-12-01",
  "dateModified": "2026-12-01",
  "publisher": { "@type": "Organization", "name": "Your Brand" }
}`,
  6: `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://yoursite.com/</loc>
    <lastmod>2026-12-01</lastmod>
    <changefreq>daily</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>`,
  7: `User-agent: *
Allow: /
Disallow: /admin/
Disallow: /private/

Sitemap: https://yoursite.com/sitemap.xml`,
};

export const SEOGEO = () => {
  const [url, setUrl] = useState('https://example.com');
  const [auditStatus, setAuditStatus] = useState<'idle' | 'running' | 'completed'>('idle');
  const [currentCheck, setCurrentCheck] = useState(0);
  const [results, setResults] = useState<Record<number, { passed: boolean; details: string }>>({});
  const [score, setScore] = useState(0);
  const [showReport, setShowReport] = useState(false);
  const [selectedCheck, setSelectedCheck] = useState<number | null>(null);

  const runAudit = useCallback(async () => {
    if (!url.trim()) return;
    setAuditStatus('running');
    setCurrentCheck(0);
    setResults({});
    setScore(0);

    for (let i = 0; i < AUDIT_CHECKS.length; i++) {
      setCurrentCheck(i + 1);
      await new Promise(resolve => setTimeout(resolve, 300 + Math.random() * 500));

      // Simulate check result (80% pass rate)
      const passed = Math.random() > 0.2;
      const check = AUDIT_CHECKS[i];
      setResults(prev => ({
        ...prev,
        [check.id]: {
          passed,
          details: passed ? `${check.name} passed validation` : `${check.name} needs attention: ${check.description}`,
        }
      }));
    }

    const passedCount = Object.values(results).filter(r => r.passed).length;
    const finalScore = Math.round((passedCount / AUDIT_CHECKS.length) * 100);
    setScore(finalScore);
    setAuditStatus('completed');
    setShowReport(true);
  }, [url, results]);

  const getCategoryColor = (category: string) => {
    const colors: Record<string, string> = {
      'Title/Meta': '#00e5ff',
      'Schema.org JSON-LD': '#b36bff',
      'Sitemap': '#10f29a',
      'ChatGPT/Perplexity Citation': '#ffb800',
      'Core Web Vitals': '#ff4d6a',
      'Technical': '#00e5ff',
      'Content': '#10f29a',
    };
    return colors[category] || '#94a3b8';
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold font-display tracking-tight">SEO & GEO Auditor</h1>
          <p className="text-text-muted mt-1">17-agent deep scan for AI search visibility & technical SEO</p>
        </div>
      </div>

      <div className="glass-card p-6">
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-2">
            <Globe className="w-5 h-5 text-accent-cyan" />
            <h2 className="text-xl font-semibold">Enter URL to Audit</h2>
          </div>
          <Badge variant="info">17 Checks</Badge>
        </div>
        <div className="flex gap-4">
          <Input
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="https://your-website.com"
            className="flex-1"
            disabled={auditStatus === 'running'}
          />
          <Button onClick={runAudit} disabled={auditStatus === 'running' || !url.trim()} className="px-8">
            {auditStatus === 'running' ? (
              <>
                <RotateCcw className="w-5 h-5 mr-2 animate-spin" />
                Scanning...
              </>
            ) : (
              <>
                <Zap className="w-5 h-5 mr-2" />
                Run Deep Audit
              </>
            )}
          </Button>
        </div>

        {auditStatus === 'running' && (
          <div className="mt-6 space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm text-text-secondary">Progress</span>
              <span className="text-sm font-medium text-accent-cyan">{currentCheck} / {AUDIT_CHECKS.length}</span>
            </div>
            <div className="h-2 bg-bg-tertiary rounded-full overflow-hidden">
              <motion.div
                className="h-full bg-accent-cyan rounded-full"
                initial={{ width: 0 }}
                animate={{ width: `${(currentCheck / AUDIT_CHECKS.length) * 100}%` }}
                transition={{ duration: 0.3 }}
              />
            </div>
            <div className="flex items-center gap-2 text-sm text-text-muted">
              <Brain className="w-4 h-4" />
              <span>Running check {currentCheck}: {AUDIT_CHECKS[currentCheck - 1]?.name}</span>
            </div>
          </div>
        )}
      </div>

      {auditStatus === 'completed' && (
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="grid grid-cols-1 lg:grid-cols-3 gap-6"
        >
          <div className="lg:col-span-2 space-y-6">
            <div className="glass-card p-6">
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-2">
                  <Target className="w-5 h-5 text-accent-cyan" />
                  <h2 className="text-xl font-semibold">Audit Results</h2>
                </div>
                <div className="flex items-center gap-2">
                  <Badge variant={score >= 80 ? 'success' : score >= 60 ? 'warning' : 'error'}>
                    Score: {score}/100
                  </Badge>
                </div>
              </div>

              <div className="space-y-3">
                {AUDIT_CHECKS.map((check) => {
                  const result = results[check.id];
                  const isChecked = result !== undefined;
                  return (
                    <motion.div
                      key={check.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: check.id * 0.02 }}
                      className="p-4 rounded-lg bg-bg-tertiary/50 border border-border-subtle flex items-center justify-between gap-4"
                    >
                      <div className="flex items-center gap-4 flex-1 min-w-0">
                        <div className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0`} style={{ backgroundColor: `${getCategoryColor(check.category)}20` }}>
                          {isChecked ? (
                            result?.passed ? <Check className="w-5 h-5 text-success" /> : <X className="w-5 h-5 text-error" />
                          ) : (
                            <div className="w-2 h-2 rounded-full bg-text-muted animate-pulse" />
                          )}
                        </div>
                        <div className="min-w-0">
                          <div className="flex items-center gap-2">
                            <span className="font-medium text-text-primary truncate">{check.name}</span>
                            <Badge variant="neutral" className="text-xs">{check.category}</Badge>
                            {check.critical && <Badge variant="error" className="text-xs">Critical</Badge>}
                          </div>
                          <div className="text-sm text-text-muted mt-1">{check.description}</div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        {isChecked && result?.passed && (
                          <Badge variant="success" className="text-xs">Passed</Badge>
                        )}
                        {isChecked && !result?.passed && (
                          <Badge variant="error" className="text-xs">Failed</Badge>
                        )}
                        {!isChecked && auditStatus === 'running' && (
                          <Badge variant="warning" className="text-xs">Checking...</Badge>
                        )}
                        <button
                          onClick={() => setSelectedCheck(check.id)}
                          className="p-2 rounded hover:bg-bg-tertiary text-text-muted hover:text-text-primary"
                        >
                          <FileCode className="w-4 h-4" />
                        </button>
                      </div>
                    </motion.div>
                  );
                })}
              </div>
            </div>
          </div>

          <div className="space-y-6">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.1 }}
              className="glass-card p-6"
            >
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-2">
                  <Zap className="w-5 h-5 text-accent-cyan" />
                  <h2 className="text-xl font-semibold">Overall Score</h2>
                </div>
              </div>
              <div className="flex items-center justify-center gap-8">
                <ProgressRing progress={score} size={160} color={score >= 80 ? '#10f29a' : score >= 60 ? '#ffb800' : '#ff4d6a'} />
                <div>
                  <div className="text-5xl font-bold text-text-primary mono-text">{score}</div>
                  <div className="text-text-muted text-sm">out of 100</div>
                  <div className="mt-4 flex flex-wrap gap-2">
                    <Badge variant="success">Passed: {Object.values(results).filter(r => r.passed).length}</Badge>
                    <Badge variant="error">Failed: {Object.values(results).filter(r => !r.passed).length}</Badge>
                    <Badge variant="info">Total: {AUDIT_CHECKS.length}</Badge>
                  </div>
                </div>
              </div>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="glass-card p-6"
            >
              <div className="flex items-center gap-2 mb-4">
                <Brain className="w-5 h-5 text-accent-cyan" />
                <h3 className="font-semibold">AI Citation Readiness</h3>
              </div>
              <div className="space-y-3">
                {[
                  { label: 'Schema.org Markup', status: results[3]?.passed, detail: 'Valid JSON-LD detected' },
                  { label: 'Content Structure', status: results[16]?.passed, detail: 'E-E-A-T signals present' },
                  { label: 'Authority Signals', status: results[9]?.passed, detail: 'Citations & references' },
                  { label: 'Answer Optimization', status: results[8]?.passed, detail: 'FAQ & Q&A format' },
                ].map((item, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.1 }}
                    className="flex items-center justify-between p-3 rounded-lg bg-bg-tertiary/50"
                  >
                    <div className="flex items-center gap-3">
                      <div className={`w-2 h-2 rounded-full ${item.status ? 'bg-success' : 'bg-error'}`}></div>
                      <span className="text-sm text-text-primary">{item.label}</span>
                    </div>
                    <span className={`text-xs ${item.status ? 'text-success' : 'text-error'}`}>
                      {item.status ? 'Ready' : 'Needs Work'}
                    </span>
                  </motion.div>
                ))}
              </div>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="glass-card p-6"
            >
              <div className="flex items-center gap-2 mb-4">
                <Target className="w-5 h-5 text-accent-cyan" />
                <h3 className="font-semibold">Quick Actions</h3>
              </div>
              <div className="space-y-2">
                <Button variant="secondary" className="w-full justify-start gap-3" onClick={() => setUrl('')}>
                  <RotateCcw className="w-4 h-4" />
                  <span>New Audit</span>
                </Button>
                <Button variant="secondary" className="w-full justify-start gap-3">
                  <FileCode className="w-4 h-4" />
                  <span>Export Report</span>
                </Button>
                <Button variant="secondary" className="w-full justify-start gap-3">
                  <Brain className="w-4 h-4" />
                  <span>Fix All Issues</span>
                </Button>
              </div>
            </motion.div>
          </div>
        </motion.div>
      )}

      <Modal isOpen={!!selectedCheck} onClose={() => setSelectedCheck(null)} title={`Fix for Check #${selectedCheck}`}>
        {selectedCheck && (
          <div className="space-y-4">
            <div className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle">
              <div className="font-medium mb-2">Auto-fix Code Snippet</div>
              <pre className="text-sm text-text-secondary overflow-x-auto p-3 rounded bg-bg-secondary"><code>{FIX_SNIPPETS[selectedCheck] || '// No auto-fix available for this check. Manual review required.'}</code></pre>
            </div>
            <div className="flex justify-end gap-3">
              <Button variant="secondary" onClick={() => setSelectedCheck(null)}>Close</Button>
              <Button onClick={() => { navigator.clipboard.writeText(FIX_SNIPPETS[selectedCheck] || ''); }}>
                <Copy className="w-4 h-4 mr-2" />
                Copy Code
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};