import { motion } from 'framer-motion';
import type { ButtonHTMLAttributes } from 'react';
import { forwardRef } from 'react';

interface ButtonProps extends Omit<ButtonHTMLAttributes<HTMLButtonElement>, 'onDrag' | 'onDragStart' | 'onDragEnd' | 'onDragOver' | 'onDrop'> {
  variant?: 'primary' | 'secondary' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  onAnimationStart?: () => void;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = 'primary', size = 'md', children, type = 'button', onAnimationStart, ...rest }, ref) => {
    const variantStyles = {
      primary: 'bg-accent-cyan/10 border border-accent-cyan/30 text-text-primary',
      secondary: 'bg-bg-tertiary border border-border-default text-text-secondary',
      ghost: 'text-text-secondary hover:text-text-primary hover:bg-bg-tertiary',
    };

    const sizeStyles = {
      sm: 'px-4 py-2 text-sm',
      md: 'px-6 py-3 text-base',
      lg: 'px-8 py-4 text-lg',
    };

    return (
      <motion.button
        ref={ref}
        type={type}
        className={`${variantStyles[variant]} ${sizeStyles[size]} rounded-lg transition-all duration-200 ${className || ''}`}
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        onAnimationStart={onAnimationStart}
        {...rest}
      >
        {children}
      </motion.button>
    );
  }
);

Button.displayName = 'Button';