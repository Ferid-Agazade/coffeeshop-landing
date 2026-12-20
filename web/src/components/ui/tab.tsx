import { motion } from 'framer-motion';

interface TabProps {
  label: string;
  active: boolean;
  onClick: () => void;
  className?: string;
}

export const Tab = ({ label, active, onClick, className }: TabProps) => {
  const containerStyles = active
    ? 'text-text-primary font-medium border-b border-accent-cyan/50'
    : 'text-text-secondary border-b border-transparent';

  return (
    <motion.button
      type="button"
      className={`${containerStyles} ${className || ''}`}
      onClick={onClick}
      initial={{ y: 2 }}
      animate={{ y: active ? 0 : 2 }}
      transition={{ duration: 0.2 }}
    >
      {label}
    </motion.button>
  );
};