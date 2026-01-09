'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import * as api from '@/lib/api';
import type {
  AnalyzeProfileRequest,
  DatePreset,
  GenerateReportRequest,
} from '@/types';

export function useAnalytics(
  walletAddress: string | null,
  options?: {
    preset?: DatePreset;
    category?: string;
    subcategory?: string;
  }
) {
  return useQuery({
    queryKey: ['analytics', walletAddress, options],
    queryFn: () => api.getAnalytics(walletAddress!, options),
    enabled: !!walletAddress,
    staleTime: 1000 * 60 * 5, // 5 minutes
  });
}

export function useActivities(
  walletAddress: string | null,
  options?: {
    preset?: DatePreset;
    activity_type?: string;
    category?: string;
    offset?: number;
    limit?: number;
  }
) {
  return useQuery({
    queryKey: ['activities', walletAddress, options],
    queryFn: () => api.getActivities(walletAddress!, options),
    enabled: !!walletAddress,
  });
}

export function usePositions(
  walletAddress: string | null,
  options?: {
    preset?: DatePreset;
    is_open?: boolean;
    outcome_status?: string;
  }
) {
  return useQuery({
    queryKey: ['positions', walletAddress, options],
    queryFn: () => api.getPositions(walletAddress!, options),
    enabled: !!walletAddress,
  });
}

export function useAnalyzeProfile() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: AnalyzeProfileRequest) => api.analyzeProfile(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['analytics'] });
    },
  });
}

export function useGenerateReport() {
  return useMutation({
    mutationFn: (request: GenerateReportRequest) => api.generateReport(request),
  });
}

export function useJobStatus(jobId: string | null) {
  return useQuery({
    queryKey: ['job', jobId],
    queryFn: () => api.getJobStatus(jobId!),
    enabled: !!jobId,
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (status === 'COMPLETED' || status === 'FAILED') {
        return false;
      }
      return 2000; // Poll every 2 seconds while running
    },
  });
}

export function useReport(reportId: string | null) {
  return useQuery({
    queryKey: ['report', reportId],
    queryFn: () => api.getReport(reportId!),
    enabled: !!reportId,
    refetchInterval: (query) => {
      const status = query.state.data?.status;
      if (status === 'COMPLETED' || status === 'FAILED') {
        return false;
      }
      return 2000;
    },
  });
}
