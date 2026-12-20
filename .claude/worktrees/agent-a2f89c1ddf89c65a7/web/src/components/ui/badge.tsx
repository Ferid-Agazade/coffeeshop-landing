import { motion } from 'framer-motion';
import type { HTMLAttributes } from 'react';

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: 'success' | 'warning' | 'error' | 'info' | 'neutral';
}

export const Badge = ({ variant = 'neutral', children, className }: BadgeProps) => {
  const variantClasses = {
    success: 'bg-success/10 border-success/30 text-success',
    warning: 'bg-warning/10 border-warning/30 text-warning',
    error: 'bg-error/10 border-error/30 text-error',
    info: 'bg-info/10 border-info/30 text-info',
    neutral: 'bg-bg-tertiary border-border-subtle text-text-secondary',
  };

  return (
    <motion.span
      className={`${variantClasses[variant]} px-3 py-1 rounded-full text-xs font-medium transition-all duration-200 ${className || ''}`}
      role="presentation"
    >
      {children}
    </motion.span>
  );
};