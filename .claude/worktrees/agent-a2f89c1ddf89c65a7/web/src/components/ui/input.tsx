import { motion } from 'framer-motion';
import type { InputHTMLAttributes } from 'react';

interface InputProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'onDrag' | 'onDragStart' | 'onDragEnd' | 'onDragOver' | 'onDrop'> {
  onAnimationStart?: () => void;
}

export const Input = ({ className, onAnimationStart, ...rest }: InputProps) => {
  return (
    <motion.input
      className={`${className || ''} w-full px-4 py-3 rounded-lg bg-bg-tertiary border border-border-subtle text-text-primary placeholder-text-muted transition-all duration-200 focus:border-accent-cyan/50 focus:outline-none focus:ring-2 focus:ring-accent-cyan/20`}
      initial={{ y: 10, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.3 }}
      onAnimationStart={onAnimationStart}
      {...rest}
    />
  );
};