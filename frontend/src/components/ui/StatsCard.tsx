'use client';

import { cn, formatCurrency, formatPercent } from '@/lib/utils';

interface StatsCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  trend?: number;
  trendLabel?: string;
  icon?: React.ReactNode;
  variant?: 'default' | 'success' | 'warning' | 'danger';
}

export function StatsCard({
  title,
  value,
  subtitle,
  trend,
  trendLabel,
  icon,
  variant = 'default',
}: StatsCardProps) {
  const variantStyles = {
    default: 'border-gray-200 dark:border-gray-800',
    success: 'border-green-200 dark:border-green-900',
    warning: 'border-yellow-200 dark:border-yellow-900',
    danger: 'border-red-200 dark:border-red-900',
  };

  const trendColors = trend !== undefined
    ? trend > 0
      ? 'text-green-600'
      : trend < 0
        ? 'text-red-600'
        : 'text-gray-500'
    : '';

  return (
    <div
      className={cn(
        'rounded-lg border bg-white p-4 shadow-sm dark:bg-gray-900',
        variantStyles[variant]
      )}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500 dark:text-gray-400">
            {title}
          </p>
          <p className="mt-1 text-2xl font-bold text-gray-900 dark:text-white">
            {typeof value === 'number' ? formatCurrency(value) : value}
          </p>
          {subtitle && (
            <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">
              {subtitle}
            </p>
          )}
          {trend !== undefined && (
            <p className={cn('mt-1 text-sm font-medium', trendColors)}>
              {formatPercent(trend)} {trendLabel}
            </p>
          )}
        </div>
        {icon && (
          <div className="rounded-lg bg-gray-100 p-2 dark:bg-gray-800">
            {icon}
          </div>
        )}
      </div>
    </div>
  );
}
