import { motion, AnimatePresence } from 'framer-motion';
import { useState, useCallback, useMemo } from 'react';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Badge } from '../components/ui/badge';
import { Modal } from '../components/ui/modal';
import { Search, Filter, Tag, Sparkles, Brain, ArrowRight, Copy, Plus, Eye, Trash2, Download, Upload, FileText, Youtube, Wifi, Globe } from 'lucide-react';

const VIRAL_INSIGHTS = [
  { id: '1', title: 'AI Agents Replace Junior Devs', source: 'Twitter @swyx', tags: ['#AI', '#Coding', '#Future'], viralPotential: 98, summary: 'Thread on how AI agents are automating entire dev workflows', content: 'Full thread: AI agents can now write, test, and deploy code. Companies reporting 10x productivity gains. The junior dev role is evolving into "AI orchestrator".', createdAt: '2026-11-28', inContentPlan: false },
  { id: '2', title: 'The 3-Second Hook Rule', source: 'YouTube @mrbeast', tags: ['#YouTube', '#Retention', '#Growth'], viralPotential: 95, summary: 'MrBeast reveals the exact formula for viral retention', content: 'First 3 seconds determine 80% of retention. Show the result first, then the journey. No intros, no logos, immediate value.', createdAt: '2026-11-27', inContentPlan: true },
  { id: '3', title: 'TikTok Shop Affiliate Goldmine', source: 'TikTok Creator Marketplace', tags: ['#TikTok', '#Affiliate', '#Ecommerce'], viralPotential: 92, summary: 'Creators making $50k+/month with zero inventory', content: 'New affiliate program pays 10-30% commission. Best categories: beauty, tech gadgets, home organization. Algorithm pushes shop content heavily.', createdAt: '2026-11-26', inContentPlan: false },
  { id: '4', title: 'Notion Templates Passive Income', source: 'Reddit r/passive_income', tags: ['#Notion', '#Templates', '#SideHustle'], viralPotential: 89, summary: 'Top sellers earning $10k/mo selling notion systems', content: 'Template marketplaces growing 300% YoY. Most profitable: ADHD planners, content calendars, project management systems. Low competition, high margins.', createdAt: '2026-11-25', inContentPlan: false },
  { id: '5', title: 'Short-form Repurposing Workflow', source: 'LinkedIn @garyvee', tags: ['#Repurposing', '#Workflow', '#Scale'], viralPotential: 94, summary: 'One long-form → 30 shorts across 5 platforms', content: 'System: Record 1hr → AI cuts → auto-caption → schedule → analyze. Tools: OpusClip, Descript, Buffer. 10x content output.', createdAt: '2026-11-24', inContentPlan: true },
  { id: '6', title: 'Local SEO for Service Businesses', source: 'Search Engine Journal', tags: ['#SEO', '#Local', '#Business'], viralPotential: 87, summary: 'Google Business Profile optimization checklist', content: '87% of local searches convert within 24hrs. Key factors: reviews, photos, posts, Q&A, services list. Most businesses ignore 80% of features.', createdAt: '2026-11-23', inContentPlan: false },
  { id: '7', title: 'AI Video Avatars for Faceless Channels', source: 'YouTube @mattwolfe', tags: ['#AI', '#Video', '#Faceless'], viralPotential: 91, summary: 'HeyGen + ElevenLabs = $0 production cost channels', content: 'Faceless channels hitting 1M+ subs. Workflow: ChatGPT script → HeyGen avatar → ElevenLabs voice → CapCut edit. 2hrs/video vs 20hrs traditional.', createdAt: '2026-11-22', inContentPlan: false },
  { id: '8', title: 'Newsletter Sponsorship Pricing Guide', source: 'Newsletter Operator Slack', tags: ['#Newsletter', '#Monetization', '#Sponsorship'], viralPotential: 85, summary: 'CPM benchmarks: $25-50 for B2B, $15-30 for B2C', content: 'Pricing formula: (subscribers × open rate × CPM) / 1000. Negotiate package deals. Track UTM for renewals. 3-5 sponsors max per issue.', createdAt: '2026-11-21', inContentPlan: false },
  { id: '9', title: 'Discord Community Monetization', source: 'Discord Developer Blog', tags: ['#Discord', '#Community', '#Monetization'], viralPotential: 88, summary: 'Server subscriptions + server shop = new revenue', content: 'Creators earning $5k-50k/mo via server subs. Perks: exclusive channels, direct access, early content, digital products. 30% platform fee.', createdAt: '2026-11-20', inContentPlan: false },
  { id: '10', title: 'Podcast Guest Booking Automation', source: 'Product Hunt Launch', tags: ['#Podcast', '#Automation', '#Outreach'], viralPotential: 83, summary: 'AI finds & books guests matching your niche', content: 'Tools: PodMatch, MatchMaker.fm, custom GPT. Automates: research, outreach, scheduling, prep docs. 80% time savings vs manual.', createdAt: '2026-11-19', inContentPlan: false },
  { id: '11', title: 'Email Course Lead Magnets', source: 'ConvertKit Blog', tags: ['#Email', '#LeadMagnet', '#Course'], viralPotential: 86, summary: '5-day email courses convert 3x better than PDFs', content: 'Structure: Day 1 problem, Day 2-4 solutions, Day 5 pitch. Auto-delivered. Segment by completion. Upsell to paid course. 40% completion rates.', createdAt: '2026-11-18', inContentPlan: false },
  { id: '12', title: 'YouTube Shorts Algorithm 2026', source: 'YouTube Creator Insider', tags: ['#YouTube', '#Shorts', '#Algorithm'], viralPotential: 96, summary: 'New metrics: swiped away vs watched, replays, shares', content: 'Algorithm now prioritizes: watch time % > likes > comments > shares. Hook in 0.5s. Loop-friendly endings. Post 3-5x daily. 60s sweet spot.', createdAt: '2026-11-17', inContentPlan: true },
];

const SOURCES = ['All', 'Twitter', 'YouTube', 'TikTok', 'Reddit', 'LinkedIn', 'Blogs', 'News'];
const TAG_FILTERS = ['#AI', '#Video', '#SEO', '#Growth', '#Monetization', '#Automation', '#Content', '#Business'];

export const IdeaExtractor = () => {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSource, setSelectedSource] = useState('All');
  const [selectedTags, setSelectedTags] = useState<string[]>([]);
  const [minViralScore, setMinViralScore] = useState(0);
  const [sortBy, setSortBy] = useState<'viral' | 'date' | 'source'>('viral');
  const [showParserModal, setShowParserModal] = useState(false);
  const [parserUrl, setParserUrl] = useState('');
  const [parserResults, setParserResults] = useState<string[]>([]);
  const [showInsightModal, setShowInsightModal] = useState(false);
  const [selectedInsight, setSelectedInsight] = useState<typeof VIRAL_INSIGHTS[0] | null>(null);
  const [contentPlanItems, setContentPlanItems] = useState<string[]>([]);

  const filteredInsights = useMemo(() => {
    return VIRAL_INSIGHTS.filter(insight => {
      const matchesSearch = !searchQuery ||
        insight.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
        insight.summary.toLowerCase().includes(searchQuery.toLowerCase()) ||
        insight.tags.some(t => t.toLowerCase().includes(searchQuery.toLowerCase()));

      const matchesSource = selectedSource === 'All' || insight.source.includes(selectedSource);

      const matchesTags = selectedTags.length === 0 ||
        selectedTags.some(tag => insight.tags.includes(tag));

      const matchesViral = insight.viralPotential >= minViralScore;

      return matchesSearch && matchesSource && matchesTags && matchesViral;
    }).sort((a, b) => {
      if (sortBy === 'viral') return b.viralPotential - a.viralPotential;
      if (sortBy === 'date') return new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime();
      return a.source.localeCompare(b.source);
    });
  }, [searchQuery, selectedSource, selectedTags, minViralScore, sortBy]);

  const parseUrl = useCallback(async () => {
    if (!parserUrl.trim()) return;
    // Simulate URL parsing
    setParserResults([
      `Extracted from ${parserUrl}:`,
      '• Title: ' + parserUrl.split('/').pop()?.replace(/-/g, ' ') || 'Content Title',
      '• Key topics: AI, Automation, Content Strategy',
      '• Viral signals: High engagement, trending hashtags',
      '• Suggested hooks: 5 variants generated',
      '• Content gaps identified: 3 opportunities',
    ]);
  }, [parserUrl]);

  const addToContentPlan = useCallback((insight: typeof VIRAL_INSIGHTS[0]) => {
    setContentPlanItems(prev => [...prev, insight.title]);
    setShowInsightModal(false);
  }, []);

  const exportInsights = useCallback((format: 'json' | 'csv' | 'md') => {
    let content = '';
    let mimeType = '';
    let filename = `insights.${format}`;

    if (format === 'json') {
      content = JSON.stringify(filteredInsights, null, 2);
      mimeType = 'application/json';
    } else if (format === 'csv') {
      const headers = 'Title,Source,Tags,Viral Potential,Summary,Date\n';
      const rows = filteredInsights.map(i => `"${i.title}","${i.source}","${i.tags.join(';')}",${i.viralPotential},"${i.summary}","${i.createdAt}"`).join('\n');
      content = headers + rows;
      mimeType = 'text/csv';
    } else if (format === 'md') {
      content = '# Viral Insights Report\n\n';
      filteredInsights.forEach(i => {
        content += `## ${i.title}\n**Source:** ${i.source}  \n**Viral Potential:** ${i.viralPotential}/100  \n**Tags:** ${i.tags.join(', ')}  \n**Summary:** ${i.summary}  \n**Content:** ${i.content}  \n---\n\n`;
      });
      mimeType = 'text/markdown';
      filename = 'insights.md';
    }

    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }, [filteredInsights]);

  const getViralColor = (score: number) => {
    if (score >= 95) return 'text-accent-rose';
    if (score >= 90) return 'text-accent-amber';
    if (score >= 85) return 'text-accent-emerald';
    return 'text-accent-cyan';
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold font-display tracking-tight">Idea Extractor</h1>
          <p className="text-text-muted mt-1">Parse, filter & score viral content from any source</p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="secondary" onClick={() => exportInsights('json')}>
            <Download className="w-4 h-4 mr-2" />
            <span>Export JSON</span>
          </Button>
          <Button variant="secondary" onClick={() => exportInsights('csv')}>
            <Download className="w-4 h-4 mr-2" />
            <span>CSV</span>
          </Button>
          <Button variant="secondary" onClick={() => exportInsights('md')}>
            <Download className="w-4 h-4 mr-2" />
            <span>Markdown</span>
          </Button>
          <Button onClick={() => setShowParserModal(true)}>
            <Plus className="w-4 h-4 mr-2" />
            <span>Parse URL</span>
          </Button>
        </div>
      </div>

      <div className="glass-card p-6">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-text-secondary mb-2">Search & Filter Insights</label>
            <div className="flex gap-4 flex-wrap">
              <div className="relative flex-1 min-w-[250px]">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-text-muted" />
                <Input
                  placeholder="Search titles, summaries, tags..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="pl-10"
                />
              </div>
              <select
                value={selectedSource}
                onChange={(e) => setSelectedSource(e.target.value)}
                className="input-field min-w-[150px]"
              >
                {SOURCES.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
              <select
                value={sortBy}
                onChange={(e) => setSortBy(e.target.value as 'viral' | 'date' | 'source')}
                className="input-field min-w-[150px]"
              >
                <option value="viral">Sort: Viral Score</option>
                <option value="date">Sort: Date</option>
                <option value="source">Sort: Source</option>
              </select>
              <div className="flex items-center gap-2 min-w-[200px]">
                <Filter className="w-4 h-4 text-text-muted" />
                <input
                  type="range"
                  min="0"
                  max="100"
                  value={minViralScore}
                  onChange={(e) => setMinViralScore(parseInt(e.target.value))}
                  className="flex-1 accent-accent-cyan"
                />
                <span className="text-sm font-medium text-accent-cyan mono-text w-12 text-right">{minViralScore}+</span>
              </div>
            </div>

            <div className="flex flex-wrap gap-2 mt-3">
              {TAG_FILTERS.map(tag => (
                <button
                  key={tag}
                  onClick={() => setSelectedTags(prev =>
                    prev.includes(tag) ? prev.filter(t => t !== tag) : [...prev, tag]
                  )}
                  className={`px-3 py-1 rounded-full text-xs font-medium border transition-all duration-200 ${
                    selectedTags.includes(tag)
                      ? 'bg-accent-cyan/20 border-accent-cyan/50 text-accent-cyan'
                      : 'bg-bg-tertiary border-border-subtle text-text-muted hover:border-accent-cyan/30'
                  }`}
                >
                  {tag}
                </button>
              ))}
              {selectedTags.length > 0 && (
                <button
                  onClick={() => setSelectedTags([])}
                  className="px-3 py-1 rounded-full text-xs font-medium bg-bg-tertiary border-border-subtle text-text-muted hover:text-error hover:border-error/30"
                >
                  Clear filters
                </button>
              )}
            </div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
        <AnimatePresence mode="popLayout">
          {filteredInsights.map((insight, index) => (
            <motion.div
              key={insight.id}
              initial={{ opacity: 0, y: 20, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95, y: -20 }}
              transition={{ delay: index * 0.03, type: 'spring', stiffness: 300, damping: 30 }}
              className="glass-card p-5 group hover:shadow-[var(--shadow-card-hover)] transition-all duration-300"
            >
              <div className="flex items-start justify-between gap-3 mb-3">
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ backgroundColor: insight.source.includes('Twitter') ? '#1DA1F2' : insight.source.includes('YouTube') ? '#FF0000' : insight.source.includes('TikTok') ? '#000000' : insight.source.includes('Reddit') ? '#FF4500' : insight.source.includes('LinkedIn') ? '#0A66C2' : '#64748b' }}>
                    {insight.source.includes('Twitter') && <Wifi className="w-4 h-4 text-white" />}
                    {insight.source.includes('YouTube') && <Youtube className="w-4 h-4 text-white" />}
                    {insight.source.includes('TikTok') && <Sparkles className="w-4 h-4 text-white" />}
                    {insight.source.includes('Reddit') && <Globe className="w-4 h-4 text-white" />}
                    {insight.source.includes('LinkedIn') && <Brain className="w-4 h-4 text-white" />}
                  </div>
                  <div>
                    <div className="text-xs font-medium text-text-primary truncate max-w-[150px]">{insight.source}</div>
                    <div className="text-xs text-text-muted">{insight.createdAt}</div>
                  </div>
                </div>
                <div className="flex items-center gap-1">
                  <span className={`text-lg font-bold mono-text ${getViralColor(insight.viralPotential)}`}>{insight.viralPotential}</span>
                  <Sparkles className="w-4 h-4 text-accent-amber" />
                </div>
              </div>

              <h3 className="font-semibold text-text-primary mb-2 line-clamp-2 group-hover:text-accent-cyan transition-colors">{insight.title}</h3>
              <p className="text-sm text-text-muted mb-3 line-clamp-3">{insight.summary}</p>

              <div className="flex flex-wrap gap-1 mb-4">
                {insight.tags.slice(0, 4).map(tag => (
                  <span key={tag} className="px-2 py-0.5 rounded text-xs bg-bg-tertiary border border-border-subtle text-text-muted">{tag}</span>
                ))}
                {insight.tags.length > 4 && (
                  <span className="px-2 py-0.5 rounded text-xs bg-bg-tertiary border border-border-subtle text-text-muted">+{insight.tags.length - 4}</span>
                )}
              </div>

              <div className="flex items-center gap-2 pt-3 border-t border-border-subtle">
                <Button variant="ghost" size="sm" className="flex-1" onClick={() => { setSelectedInsight(insight); setShowInsightModal(true); }}>
                  <Eye className="w-4 h-4 mr-1" />
                  View Details
                </Button>
                <Button variant="ghost" size="sm" onClick={() => { navigator.clipboard.writeText(insight.content); }}>
                  <Copy className="w-4 h-4" />
                </Button>
                <Button variant={insight.inContentPlan ? 'secondary' : 'primary'} size="sm" onClick={() => addToContentPlan(insight)} disabled={insight.inContentPlan}>
                  {insight.inContentPlan ? (
                    <>
                      <Tag className="w-4 h-4 mr-1" />
                      <span>In Plan</span>
                    </>
                  ) : (
                    <>
                      <ArrowRight className="w-4 h-4 mr-1" />
                      <span>Add</span>
                    </>
                  )}
                </Button>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {filteredInsights.length === 0 && (
        <div className="glass-card p-12 text-center">
          <Sparkles className="w-12 h-12 mx-auto text-text-muted mb-4" />
          <h3 className="text-lg font-medium text-text-secondary mb-2">No insights match your filters</h3>
          <p className="text-text-muted">Try adjusting your search or filters</p>
        </div>
      )}

      <Modal isOpen={showParserModal} onClose={() => { setShowParserModal(false); setParserUrl(''); setParserResults([]); }} title="Parse URL for Insights">
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-text-secondary mb-2">Enter URL to Analyze</label>
            <Input
              value={parserUrl}
              onChange={(e) => setParserUrl(e.target.value)}
              placeholder="https://twitter.com/... or https://youtube.com/... or any article URL"
            />
          </div>
          <Button onClick={parseUrl} disabled={!parserUrl.trim()} className="w-full">
            <Brain className="w-4 h-4 mr-2" />
            Extract Insights
          </Button>

          {parserResults.length > 0 && (
            <div className="space-y-2">
              <div className="font-medium">Extracted Insights:</div>
              <div className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle text-sm text-text-secondary space-y-1 max-h-60 overflow-auto">
                {parserResults.map((line, i) => (
                  <div key={i} className="font-mono">{line}</div>
                ))}
              </div>
              <Button variant="secondary" onClick={() => { setShowParserModal(false); setParserUrl(''); setParserResults([]); }}>
                Done
              </Button>
            </div>
          )}
        </div>
      </Modal>

      <Modal isOpen={!!selectedInsight} onClose={() => setSelectedInsight(null)} title={selectedInsight?.title || 'Insight Details'}>
        {selectedInsight && (
          <div className="space-y-4 max-h-[60vh] overflow-auto">
            <div className="flex items-center gap-2 flex-wrap">
              <Badge variant="info">{selectedInsight.source}</Badge>
              <Badge variant={selectedInsight.viralPotential >= 95 ? 'error' : selectedInsight.viralPotential >= 90 ? 'warning' : 'success'}>
                Viral: {selectedInsight.viralPotential}/100
              </Badge>
              {selectedInsight.inContentPlan && <Badge variant="success">In Content Plan</Badge>}
            </div>

            <div className="flex flex-wrap gap-1">
              {selectedInsight.tags.map(tag => (
                <Badge key={tag} variant="neutral" className="text-xs">{tag}</Badge>
              ))}
            </div>

            <div className="pt-4 border-t border-border-subtle">
              <div className="font-medium mb-2">Full Content</div>
              <div className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle text-sm text-text-secondary whitespace-pre-wrap">{selectedInsight.content}</div>
            </div>

            <div className="flex justify-end gap-3 pt-4 border-t border-border-subtle">
              <Button variant="secondary" onClick={() => { navigator.clipboard.writeText(selectedInsight.content); }}>
                <Copy className="w-4 h-4 mr-2" />
                Copy Content
              </Button>
              <Button onClick={() => addToContentPlan(selectedInsight)} disabled={selectedInsight.inContentPlan}>
                <ArrowRight className="w-4 h-4 mr-2" />
                {selectedInsight.inContentPlan ? 'Already in Plan' : 'Add to Content Plan'}
              </Button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
};