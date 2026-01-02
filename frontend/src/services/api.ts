/**
 * Complete API Service for NTPC Dashboard
 * Provides typed API calls for all dashboard endpoints
 */

import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_BASE_URL,
    timeout: 120000,
});

// Simple in-memory cache to avoid re-running heavy analysis on every render
type CacheEntry = { ts: number; data: any };
const cache = new Map<string, CacheEntry>();
const DEFAULT_TTL = 5 * 60 * 1000; // 5 minutes

async function cached<T>(key: string, fetcher: () => Promise<T>, ttl = DEFAULT_TTL, force = false): Promise<T> {
    if (!force && cache.has(key)) {
        const entry = cache.get(key)!;
        if (Date.now() - entry.ts < ttl) {
            return entry.data as T;
        }
    }
    const data = await fetcher();
    cache.set(key, { ts: Date.now(), data });
    return data as T;
}

export function clearCache(key?: string) {
    if (key) cache.delete(key);
    else cache.clear();
}

// ============================================================================
// TYPES
// ============================================================================

export interface ChatMessage {
    id: string;
    type: 'user' | 'bot';
    content: string;
    timestamp: Date;
    data?: {
        sql_query?: string;
        results?: any[];
        visualization?: string;
    };
}

export interface DashboardMetrics {
    total_cost_per_ton: number;
    coal_cost_per_ton: number;
    freight_cost_per_ton: number;
    total_volume: number;
    total_coal_cost: number;
    total_freight_cost: number;
    total_cost: number;
}

export interface CostBreakdown {
    coal_cost: number;
    freight_cost: number;
    total_cost: number;
    coal_percentage: number;
    freight_percentage: number;
}

export interface BenchmarkData {
    value: number;
    delta: number;
    delta_percentage: number;
}

export interface BenchmarkComparison {
    ntpc_coal_cost: number;
    benchmarks: {
        industry_standard: BenchmarkData;
        cil_benchmark: BenchmarkData;
        australian_benchmark: BenchmarkData;
    };
}

export interface DailyTrend {
    'Entry Dt': string;
    'Gross Total (Coal_Z_TOT) P Val': number;
    'Gross Total (Rail_Z_TOT) P Val': number;
    'GR Qty': number;
    'Total Cost': number;
    'Cost per Ton': number;
}

export interface BenchmarkReference {
    category: string;
    geography: string;
    benchmark: number;
    year: string;
    source: string;
    url: string;
}

export interface VendorMetric {
    'Coal Vendor': string;
    'GR Qty': number;
    'Gross Total (Coal_Z_TOT) P Val': number;
    'Gross Total (Rail_Z_TOT) P Val': number;
    'Total Cost': number;
    'Cost per Ton': number;
    'Market Share': number;
    'Vendor Type': string;
}

export interface AnomalyStats {
    anomaly_count: number;
    total_count: number;
    anomaly_percentage: number;
}

export interface AnomalyRecord {
    is_anomaly: boolean;
    anomaly_score?: number;
    [key: string]: any;
}

// ============================================================================
// NTPC COST ANALYSIS APIs
// ============================================================================

export const getNTPCExecutiveSummary = async (): Promise<{ success: boolean; metrics: DashboardMetrics }> => {
    const response = await api.get('/api/dashboard/ntpc/executive-summary');
    return response.data;
};

// Simple cached wrappers for dashboard pages (used by UI tabs)
export const getOverview = async (force = false): Promise<any> => {
    return cached('overview', async () => {
        const response = await api.get('/api/overview');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getAvoidableCosts = async (force = false): Promise<any> => {
    return cached('avoidable_costs', async () => {
        const response = await api.get('/api/avoidable-costs');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getBenchmarks = async (force = false): Promise<any> => {
    return cached('benchmarks', async () => {
        const response = await api.get('/api/benchmarks');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getVendorsKpis = async (force = false): Promise<any> => {
    return cached('vendors_kpis', async () => {
        const response = await api.get('/api/vendors/kpis');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getAprilSummary = async (force = false): Promise<any> => {
    return cached('april_summary', async () => {
        const response = await api.get('/api/april/summary');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getAprilCostVariants = async (force = false): Promise<any> => {
    return cached('april_cost_variants', async () => {
        const response = await api.get('/api/april/cost-variants');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getAprilCoalVsFreight = async (force = false): Promise<any> => {
    return cached('april_coal_vs_freight', async () => {
        const response = await api.get('/api/april/coal-vs-freight');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getAprilGradeBenchmark = async (force = false): Promise<any> => {
    return cached('april_grade_benchmark', async () => {
        const response = await api.get('/api/april/grade-benchmark');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getAprilCostBreakdown = async (force = false): Promise<any> => {
    return cached('april_cost_breakdown', async () => {
        const response = await api.get('/api/april/cost-breakdown');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getNTPCCostBreakdown = async (): Promise<{ success: boolean; breakdown: CostBreakdown }> => {
    const response = await api.get('/api/dashboard/ntpc/cost-breakdown');
    return response.data;
};

export const getNTPCBenchmarkComparison = async (): Promise<BenchmarkComparison & { success: boolean }> => {
    const response = await api.get('/api/dashboard/ntpc/benchmark-comparison');
    return response.data;
};

export const getNTPCDailyTrends = async (): Promise<{ success: boolean; trends: DailyTrend[] }> => {
    return cached('ntpc_daily_trends', async () => {
        const response = await api.get('/api/dashboard/ntpc/daily-trends');
        return response.data;
    });
};

export const getComprehensiveBenchmarks = async (): Promise<{ success: boolean; comparison: any }> => {
    return cached('comprehensive_benchmarks', async () => {
        const response = await api.get('/api/dashboard/ntpc/comprehensive-benchmarks');
        return response.data;
    });
};

export const getBenchmarkReferences = async (): Promise<{ success: boolean; references: BenchmarkReference[] }> => {
    return cached('benchmark_references', async () => {
        const response = await api.get('/api/dashboard/ntpc/benchmark-references');
        return response.data;
    });
};

// ============================================================================
// VENDOR ANALYSIS APIs
// ============================================================================

export const getVendorComparison = async (): Promise<{ success: boolean; vendor_metrics: any; top_vendors: any }> => {
    return cached('vendor_comparison', async () => {
        const response = await api.get('/api/dashboard/vendor/comparison');
        return response.data;
    });
};

export const getVendorDetailedAnalysis = async (): Promise<{ success: boolean; vendors: VendorMetric[] }> => {
    return cached('vendor_detailed_analysis', async () => {
        const response = await api.get('/api/dashboard/vendor/detailed-analysis');
        return response.data;
    });
};

// ============================================================================
// SUNBURST APIs
// ============================================================================

export const getCostSunburst = async (force = false): Promise<{ success: boolean; data: any }> => {
    return cached('sunburst_cost', async () => {
        const response = await api.get('/api/dashboard/sunburst/cost-hierarchy');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const getVendorSunburst = async (force = false): Promise<{ success: boolean; data: any }> => {
    return cached('sunburst_vendor', async () => {
        const response = await api.get('/api/dashboard/sunburst/vendor');
        return response.data;
    }, DEFAULT_TTL, force);
};

// ============================================================================
// ANOMALY DETECTION APIs
// ============================================================================

export const getAnomalySuggestedColumns = async (force = false): Promise<{ success: boolean; columns: string[] }> => {
    return cached('anomaly_suggested_columns', async () => {
        const response = await api.get('/api/dashboard/anomalies/suggested-columns');
        return response.data;
    }, DEFAULT_TTL, force);
};

export const detectAnomalies = async (contamination: number = 0.05, force = false): Promise<{
    success: boolean;
    anomalies: AnomalyRecord[];
    analysis_columns: string[];
    statistics: AnomalyStats;
}> => {
    const key = `anomalies:${contamination}`;
    return cached(key, async () => {
        const formData = new FormData();
        formData.append('contamination', contamination.toString());
        const response = await api.post('/api/dashboard/anomalies/detect', formData);
        return response.data;
    }, DEFAULT_TTL, force);
};

// ============================================================================
// OPERATIONS APIs
// ============================================================================

export const getOperationsOverview = async (): Promise<{
    success: boolean;
    total_coal_received: number;
    total_cost: number;
    average_cost_per_ton: number;
    record_count: number;
}> => {
    return cached('operations_overview', async () => {
        const response = await api.get('/api/dashboard/operations/overview');
        return response.data;
    });
};

// ============================================================================
// DATA VALIDATION APIs
// ============================================================================

export const validateDataUpload = async (file: File): Promise<{
    success: boolean;
    message?: string;
    sheets?: string[];
    record_count?: number;
    error?: string;
}> => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/api/data/validate', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
    });
    const data = response.data;

    // If upload/validation succeeded, clear both client and server caches
    if (data && data.success) {
        try {
            // clear client-side in-memory cache used by this service
            clearCache();
        } catch (e) {
            // ignore
        }

        try {
            await clearServerCache();
        } catch (e) {
            // non-fatal; server may be down or endpoint missing
            // eslint-disable-next-line no-console
            console.warn('Failed to clear server cache:', e);
        }
    }

    return data;
};

// ============================================================================
// SERVER CACHE CONTROL
// ============================================================================

export const clearServerCache = async (key?: string): Promise<{ success: boolean; cleared_key?: string; error?: string }> => {
    const url = key ? `/api/cache/clear?key=${encodeURIComponent(key)}` : '/api/cache/clear';
    const response = await api.post(url);
    return response.data;
};

// ============================================================================
// CHATBOT APIs (existing)
// ============================================================================

export interface QueryResponse {
    success: boolean;
    query_type?: 'conversational' | 'data_query';
    message?: {
        content: string;
        data?: {
            sql_query?: string;
            results?: any[];
            visualization?: string;
        };
    };
    response?: string;
    sql_query?: string;
    results?: any[];
    explanation?: string;
    visualization?: string;
    error?: string;
}

export const queryData = async (question: string, fileId?: string): Promise<QueryResponse> => {
    const form = new FormData();
    form.append('question', question);
    if (fileId) form.append('file_id', fileId);
    const response = await api.post('/api/chat', form, {
        headers: { 'Content-Type': 'multipart/form-data' },
    });
    return response.data;
};

export const getAvailableDatasets = async (): Promise<any> => {
    const response = await api.get('/api/datasets');
    return response.data;
};

export const getDataSchema = async (dataset: string = ''): Promise<any> => {
    const response = await api.get('/api/data/schema', { params: { dataset } });
    return response.data;
};

export const getDataSummary = async (dataset: string = ''): Promise<any> => {
    const response = await api.get('/api/data/summary', { params: { dataset } });
    return response.data;
};

// ============================================================================
// HEALTH CHECK
// ============================================================================

export const healthCheck = async (): Promise<boolean> => {
    try {
        const response = await api.get('/health');
        return response.status === 200;
    } catch {
        return false;
    }
};

export const listEndpoints = async (): Promise<any> => {
    const response = await api.get('/api/endpoints');
    return response.data;
};

export default api;
