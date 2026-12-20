import { motion, AnimatePresence } from 'framer-motion';
import React from 'react';

interface TooltipProps {
  content: string;
  children: React.ReactElement;
  delay?: number;
}

export const Tooltip = ({ content, children, delay = 300 }: TooltipProps) => {
  const child = React.Children.only(children);
  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      transition={{ duration: 0.2 }}
      className="relative group"
      style={{ display: 'inline-block' }}
    >
      <motion.div
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        className="inline-block"
        style={{ pointerEvents: 'auto' }}
      >
        {React.cloneElement(child as React.ReactElement<any>, {
          className: `${child.props.className || ''} group-hover:text-accent-cyan`,
        })}
      </motion.div>
      <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-3 py-1.5 rounded-md bg-bg-secondary border border-border-default text-xs text-text-primary whitespace-nowrap opacity-0 group-hover:opacity-100 transition-opacity duration-300 pointer-events-none z-50">
        {content}
      </div>
    </motion.div>
  );
};