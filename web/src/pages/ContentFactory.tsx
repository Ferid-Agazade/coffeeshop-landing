import { motion, AnimatePresence } from 'framer-motion';
import { useState, useCallback } from 'react';
import { KPICard } from '../components/ui/kpi-card';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Badge } from '../components/ui/badge';
import { Modal } from '../components/ui/modal';
import { KanbanBoard } from '../components/ui/kanban-board';
import { HookGenerator } from '../components/ui/hook-generator';
import { TrendingUp, Users, Star, MessageCircle, Plus, MoreVertical, Edit, Trash, Download, Upload, FileText, Youtube, Sparkles, Target, Zap } from 'lucide-react';

const HOOK_FORMULAS = [
  { id: 1, name: "The Contrarian Hook", template: "Everyone says {topic} is {common_belief}. But what if I told you {counter_truth}?", bestFor: "Tech, Business, Education" },
  { id: 2, name: "The Curiosity Gap", template: "I discovered {secret} about {topic} that {authority} doesn't want you to know.", bestFor: "Investigative, Exposé, Insider" },
  { id: 3, name: "The Transformation Story", template: "How I went from {pain_point} to {desired_outcome} in {timeframe} using {method}.", bestFor: "Personal Growth, Case Studies" },
  { id: 4, name: "The Numbered List", template: "{number} {adjective} ways to {achieve_result} without {pain_point}.", bestFor: "How-to, Tutorials, Tips" },
  { id: 5, name: "The Shocking Statistic", template: "{percentage}% of {audience} fail at {topic} because they {mistake}. Here's the fix.", bestFor: "Data-driven, Authority" },
  { id: 6, name: "The Behind the Scenes", template: "What actually happens when you {action}? I recorded the entire process.", bestFor: "Process, Tutorial, Vlog" },
  { id: 7, name: "The Bold Prediction", template: "By {year}, {topic} will be {prediction}. Here's why I'm betting on it.", bestFor: "Future trends, Tech, Finance" },
  { id: 8, name: "The Relatable Struggle", template: "I've been stuck at {problem} for {time}. Then I found {solution}.", bestFor: "Personal, Authentic, Community" },
  { id: 9, name: "The Expert Roundup", template: "I asked {number} experts about {topic}. Their answers surprised me.", bestFor: "Authority, Interview, Compilation" },
  { id: 10, name: "The Myth Buster", template: "Stop believing {myth} about {topic}. The truth is {reality}.", bestFor: "Education, Debunking, Science" },
  { id: 11, name: "The Urgency Hook", template: "You have {timeframe} to {action} before {consequence}. Here's what to do.", bestFor: "Limited offers, Deadlines, News" },
  { id: 12, name: "The Visual Promise", template: "Watch me {action} in real-time. No cuts, no edits, just results.", bestFor: "Demo, Live coding, Art" },
  { id: 13, name: "The Question Hook", template: "What would you do if {scenario}? Most people get this wrong.", bestFor: "Psychology, Decision making, Quiz" },
  { id: 14, name: "The Secret Revealed", template: "The {industry} secret to {result} that {competitors} don't share.", bestFor: "Insider, Business, Marketing" },
  { id: 15, name: "The Before/After", template: "This is what {topic} looked like before {solution}. The difference is {metric}.", bestFor: "Visual, Transformation, Results" },
  { id: 16, name: "The Counter-Intuitive", template: "To {achieve_result}, you actually need to {opposite_action}. Here's why.", bestFor: "Productivity, Strategy, Mindset" },
  { id: 17, name: "The Step-by-Step", template: "The exact {number}-step framework I use to {achieve_result} consistently.", bestFor: "Framework, System, Process" },
  { id: 18, name: "The Cost of Inaction", template: "Every day you don't {action}, you lose {cost}. The math is simple.", bestFor: "ROI, Business, Urgency" },
  { id: 19, name: "The Insider Access", template: "I got early access to {product/tool}. Here's my honest {timeframe} review.", bestFor: "Review, First look, Tech" },
  { id: 20, name: "The Community Challenge", template: "Join {number} creators doing {challenge} for {timeframe}. Here are the rules.", bestFor: "Community, Challenge, Engagement" },
];

const NICHES = ['AI & Tech', 'Business', 'Education', 'Productivity', 'Creative', 'Finance', 'Health', 'Gaming'];
const STYLES = ['Educational', 'Entertaining', 'Inspirational', 'Analytical', 'Storytelling', 'Minimalist'];

export const ContentFactory = () => {
  const [activeTab, setActiveTab] = useState<'hooks' | 'kanban'>('hooks');
  const [hookTopic, setHookTopic] = useState('');
  const [hookNiche, setHookNiche] = useState(NICHES[0]);
  const [hookStyle, setHookStyle] = useState(STYLES[0]);
  const [generatedHooks, setGeneratedHooks] = useState<string[]>([]);
  const [showHookModal, setShowHookModal] = useState(false);
  const [selectedHook, setSelectedHook] = useState<string>('');

  const generateHooks = useCallback(() => {
    if (!hookTopic.trim()) return;
    const shuffled = [...HOOK_FORMULAS].sort(() => 0.5 - Math.random()).slice(0, 5);
    const hooks = shuffled.map(f => f.template
      .replace('{topic}', hookTopic)
      .replace('{common_belief}', 'easy')
      .replace('{counter_truth}', 'it\'s actually the hardest part')
      .replace('{secret}', 'the hidden mechanism')
      .replace('{authority}', 'big tech')
      .replace('{pain_point}', 'struggling with consistency')
      .replace('{desired_outcome}', 'viral growth')
      .replace('{timeframe}', '30 days')
      .replace('{method}', 'the hook framework')
      .replace('{number}', '7')
      .replace('{adjective}', 'proven')
      .replace('{achieve_result}', '10x engagement')
      .replace('{percentage}', '90')
      .replace('{audience}', 'creators')
      .replace('{mistake}', 'ignore the hook')
      .replace('{action}', 'build an AI agent')
      .replace('{year}', '2027')
      .replace('{prediction}', 'autonomous')
      .replace('{problem}', 'low views')
      .replace('{solution}', 'the hook formula')
      .replace('{myth}', 'you need expensive gear')
      .replace('{reality}', 'you need a strong hook')
      .replace('{scenario}', 'your video flops')
      .replace('{industry}', 'YouTube')
      .replace('{result}', 'retention')
      .replace('{competitors}', 'gurus')
      .replace('{opposite_action}', 'do less')
      .replace('{cost}', '$500 in reach')
      .replace('{product/tool}', 'Claude Code')
      .replace('{challenge}', '30-day hook challenge')
    );
    setGeneratedHooks(hooks);
    setShowHookModal(true);
  }, [hookTopic]);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold font-display tracking-tight">Content Factory</h1>
          <p className="text-text-muted mt-1">Viral hook generator & content pipeline management</p>
        </div>
        <Button onClick={() => setActiveTab('hooks')}>
          <Plus className="w-4 h-4" />
          <span>New Content</span>
        </Button>
      </div>

      <div className="flex items-center gap-4 border-b border-border-subtle">
        {(['hooks', 'kanban'] as const).map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-3 text-sm font-medium rounded-t-lg border-b-2 transition-all duration-200 ${
              activeTab === tab
                ? 'border-accent-cyan text-accent-cyan'
                : 'border-transparent text-text-muted hover:text-text-primary'
            }`}
          >
            {tab === 'hooks' ? (
              <>
                <Sparkles className="w-4 h-4 inline mr-2" />
                Hook Generator
              </>
            ) : (
              <>
                <FileText className="w-4 h-4 inline mr-2" />
                Content Pipeline
              </>
            )}
          </button>
        ))}
      </div>

      {activeTab === 'hooks' && (
        <HookGenerator
          topic={hookTopic}
          setTopic={setHookTopic}
          niche={hookNiche}
          setNiche={setHookNiche}
          style={hookStyle}
          setStyle={setHookStyle}
          onGenerate={generateHooks}
          formulas={HOOK_FORMULAS}
          niches={NICHES}
          styles={STYLES}
        />
      )}

      {activeTab === 'kanban' && (
        <div className="h-[calc(100vh-300px)]">
          <KanbanBoard />
        </div>
      )}

      <Modal
        isOpen={showHookModal}
        onClose={() => setShowHookModal(false)}
        title="Generated Hooks"
      >
        <div className="space-y-4">
          {generatedHooks.map((hook, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
              className="p-4 rounded-lg bg-bg-tertiary border border-border-subtle flex items-start gap-4"
            >
              <span className="text-lg font-bold text-accent-cyan/50 flex-shrink-0 mt-1">{i + 1}.</span>
              <div className="flex-1">
                <p className="text-text-primary">{hook}</p>
                <div className="flex items-center gap-2 mt-3">
                  <Button size="sm" variant="ghost" onClick={() => navigator.clipboard.writeText(hook)}>
                    Copy
                  </Button>
                  <Button size="sm" variant="ghost" onClick={() => { setSelectedHook(hook); setShowHookModal(false); }}>
                    Add to Pipeline
                  </Button>
                </div>
              </div>
            </motion.div>
          ))}
          <div className="flex justify-end pt-4">
            <Button variant="secondary" onClick={() => setShowHookModal(false)}>
              Close
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
};