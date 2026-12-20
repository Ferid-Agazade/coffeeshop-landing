import { motion } from 'framer-motion';
import { Input } from './input';
import { Button } from './button';
import { Sparkles, Target, Zap, Palette, RefreshCw } from 'lucide-react';

interface HookGeneratorProps {
  topic: string;
  setTopic: (topic: string) => void;
  niche: string;
  setNiche: (niche: string) => void;
  style: string;
  setStyle: (style: string) => void;
  onGenerate: () => void;
  formulas: { id: number; name: string; template: string; bestFor: string }[];
  niches: string[];
  styles: string[];
}

export const HookGenerator = ({
  topic,
  setTopic,
  niche,
  setNiche,
  style,
  setStyle,
  onGenerate,
  formulas,
  niches,
  styles,
}: HookGeneratorProps) => {
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="glass-card p-6"
          >
            <div className="flex items-center gap-2 mb-6">
              <Sparkles className="w-6 h-6 text-accent-cyan" />
              <h2 className="text-xl font-semibold">Generate Viral Hooks</h2>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-text-secondary mb-2">Video Topic</label>
                <Input
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  placeholder="e.g., AI video generation, productivity tips, coding tutorial..."
                  className="text-base"
                />
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-text-secondary mb-2">Niche</label>
                  <select
                    value={niche}
                    onChange={(e) => setNiche(e.target.value)}
                    className="input-field appearance-none cursor-pointer"
                  >
                    {niches.map((n) => (
                      <option key={n} value={n}>{n}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-text-secondary mb-2">Style</label>
                  <select
                    value={style}
                    onChange={(e) => setStyle(e.target.value)}
                    className="input-field appearance-none cursor-pointer"
                  >
                    {styles.map((s) => (
                      <option key={s} value={s}>{s}</option>
                    ))}
                  </select>
                </div>
              </div>

              <Button onClick={onGenerate} className="w-full py-4 text-lg" disabled={!topic.trim()}>
                <Zap className="w-5 h-5 mr-2" />
                Generate 5 Hook Variants
              </Button>
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="glass-card p-6"
          >
            <div className="flex items-center gap-2 mb-4">
              <Target className="w-5 h-5 text-accent-cyan" />
              <h3 className="font-semibold">20 Hook Formulas Available</h3>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {formulas.map((f) => (
                <motion.div
                  key={f.id}
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: f.id * 0.02 }}
                  className="p-3 rounded-lg bg-bg-tertiary border border-border-subtle hover:border-accent-cyan/30 transition-colors cursor-pointer"
                >
                  <div className="font-medium text-sm text-text-primary mb-1">{f.name}</div>
                  <div className="text-xs text-text-muted">{f.template.slice(0, 80)}...</div>
                  <div className="text-xs text-accent-cyan/70 mt-1">Best for: {f.bestFor}</div>
                </motion.div>
              ))}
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
            <div className="flex items-center gap-2 mb-4">
              <Palette className="w-5 h-5 text-accent-cyan" />
              <h3 className="font-semibold">Quick Templates</h3>
            </div>
            <div className="space-y-2">
              {[
                "How I built $10k MRR in 30 days",
                "The AI tool that replaces 5 apps",
                "Why 90% of creators fail at hooks",
                "My exact content calendar system",
                "From 0 to 100k subscribers: the breakdown",
              ].map((t, i) => (
                <motion.button
                  key={i}
                  onClick={() => setTopic(t)}
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  className="w-full p-3 rounded-lg bg-bg-tertiary border border-border-subtle text-left text-sm text-text-secondary hover:border-accent-cyan/30 hover:text-text-primary transition-colors"
                >
                  {t}
                </motion.button>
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
              <RefreshCw className="w-5 h-5 text-accent-cyan" />
              <h3 className="font-semibold">Recent Generations</h3>
            </div>
            <div className="space-y-3">
              {[
                "AI video tools comparison",
                "SEO automation workflow",
                "React 19 migration guide",
              ].map((t, i) => (
                <motion.div
                  key={i}
                  className="p-3 rounded-lg bg-bg-tertiary border border-border-subtle text-sm text-text-secondary flex items-center justify-between"
                >
                  <span>{t}</span>
                  <motion.button whileHover={{ scale: 1.1 }} onClick={() => setTopic(t)} className="text-accent-cyan text-xs">Use</motion.button>
                </motion.div>
              ))}
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
};