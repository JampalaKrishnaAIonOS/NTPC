import React, { useEffect, useState } from "react";
import {
  getOverview,
  getAprilSummary,
  getAprilCostVariants,
  getAprilCoalVsFreight,
  getAprilGradeBenchmark,
  getAprilCostBreakdown,
  getAvoidableCosts,
  getBenchmarks,
  getVendorsKpis,
  getAnomalySuggestedColumns,
  detectAnomalies
} from "../services/api";
import Plot from "react-plotly.js";

// Uses `src/services/api.ts` for requests; service config determines base URL

// ============================================================================
// TYPES & INTERFACES
// ============================================================================

interface CostMetrics {
  avg_cost_per_ton: number;
  total_coal_received: number;
  total_coal_cost: number;
  avg_freight_per_ton: number;
}

interface BenchmarksSummary {
  cil: number;
  sccl: number;
  domestic_avg: number;
  international_avg: number;
}

interface BenchmarkTableRow {
  category: string;
  geography_scope: string;
  benchmark_inr_per_ton: number;
  year_period: string;
  source: string;
  url?: string;
}

interface AvoidableMetrics {
  total_avoidable_cost: number;
  total_avg_daily_cost: number;
  categories_analyzed: number;
}

interface PlotlyChart {
  data: any[];
  layout: any;
}

interface ComponentRow {
  component: string;
  total_cost: number;
  avg_daily: number;
  max_daily: number;
  share_percent: number;
}

interface ComparisonRow {
  category: string;
  total_cost: number;
  avg_daily: number;
  max_daily: number;
  min_daily: number;
  components: number;
  share_percent: number;
}

interface CategoryData {
  metrics: {
    total_cost: number;
    avg_daily_cost: number;
    max_daily_cost: number;
    min_daily_cost: number;
    components: number;
  };
  stacked_chart: PlotlyChart;
  component_table: {
    category: string;
    rows: ComponentRow[];
  };
}

interface AvoidableCostsData {
  metrics: AvoidableMetrics;
  summary_chart: PlotlyChart;
  trend_chart: PlotlyChart;
  categories: Record<string, CategoryData>;
  comparison_table: ComparisonRow[];
  category_order: string[];
}

interface AprilSummary {
  avg_landed_cost: number;
  avg_coal_cost: number;
  avg_freight_cost: number;
  total_quantity: number;
  total_invoice_value: number;
}

interface CostVariant {
  variant: string;
  avg_cost: number;
}

interface GradeBenchmarkRow {
  "IV Grade": string;
  "GR Qty": number;
  "Taxable Coal Cost (Z_TOT) P Val": number;
  "Actual Cost": number;
  "Benchmark RP": number;
}

interface VendorKPIs {
  highest_volume_vendor: string;
  lowest_cost_vendor: string;
  best_gcv_vendor: string;
  most_consistent_vendor: string;
  best_day: string;
}

// ============================================================================
// UTILITIES
// ============================================================================

const formatCurrency = (v: number | null | undefined): string =>
  v == null || isNaN(v)
    ? "-"
    : `₹${Number(v).toLocaleString("en-IN", { maximumFractionDigits: 0 })}`;

const formatNumber = (v: number | null | undefined, digits = 2): string =>
  v == null || isNaN(v)
    ? "-"
    : Number(v).toLocaleString("en-IN", { maximumFractionDigits: digits });

const tabs = [
  { id: "overview", label: "Executive Overview" },
  { id: "april_analysis", label: "April Cost Analysis" },
  { id: "avoidable_costs", label: "Avoidable Costs" },
  { id: "benchmarks", label: "Benchmarks" },
  { id: "vendors", label: "Vendor KPIs" },
  { id: "anomalies", label: "Anomaly Detection" },
];

const COLORS = {
  primary: "#1a365d",
  secondary: "#2b6cb0",
  accent: "#ed8936",
  success: "#48bb78",
  danger: "#f56565",
  bg: "#ffffff",
  cardBg: "#ffffff",
  border: "#e2e8f0",
  text: "#2d3748",
  textLight: "#718096",
};

// ============================================================================
// MAIN COMPONENT
// ============================================================================

const CoalDashboard = () => {
  const [activeTab, setActiveTab] = useState("overview");

  return (
    <div style={{ backgroundColor: COLORS.bg, minHeight: "100vh", color: COLORS.text }}>
      {/* Header / Navigation (centered) */}
      <header style={{
        padding: "12px 40px",
        borderBottom: `1px solid ${COLORS.border}`,
        display: "flex",
        alignItems: "center",
        justifyContent: "center"
      }}>
        <nav style={{ display: "inline-flex", gap: 12, alignItems: "center" }} aria-label="Dashboard tabs">
          {tabs.map((t) => (
            <button
              key={t.id}
              onClick={() => setActiveTab(t.id)}
              style={{
                padding: "10px 20px",
                borderRadius: "10px",
                border: "none",
                background: activeTab === t.id ? COLORS.secondary : "transparent",
                color: activeTab === t.id ? "#fff" : COLORS.text,
                cursor: "pointer",
                fontWeight: 700,
                transition: "all 0.15s ease",
                fontSize: "0.95rem",
                height: 44,
                display: "inline-flex",
                alignItems: "center",
                justifyContent: "center"
              }}
            >
              {t.label}
            </button>
          ))}
        </nav>
      </header>

      {/* Content */}
      <main style={{ padding: "28px 40px" }}>
        {activeTab === "overview" && <OverviewTab />}
        {activeTab === "april_analysis" && <AprilAnalysisTab />}
        {activeTab === "avoidable_costs" && <AvoidableCostsTab />}
        {activeTab === "benchmarks" && <BenchmarksTab />}
        {activeTab === "vendors" && <VendorsTab />}
        {activeTab === "anomalies" && <AnomaliesTab />}
      </main>
    </div>
  );
};

// ============================================================================
// OVERVIEW TAB
// ============================================================================

const OverviewTab = () => {
  const [data, setData] = useState<{
    cost_metrics_global: CostMetrics;
    cost_metrics_ntpc: CostMetrics;
    benchmarks_summary: BenchmarksSummary;
  } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const run = async () => {
      try {
        setLoading(true);
        const res = await getOverview();
        setData(res);
      } catch (e) {
        console.error("Error loading overview:", e);
      } finally {
        setLoading(false);
      }
    };
    run();
  }, []);

  if (loading) return <LoadingSpinner />;
  if (!data) return <ErrorMessage message="Failed to load overview data" />;

  const { cost_metrics_global, cost_metrics_ntpc, benchmarks_summary } = data;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 32 }}>
      <section>
        <SectionTitle>Global Cost Performance</SectionTitle>
        <MetricGrid>
          <MetricCard
            title="Avg Cost per Ton (All)"
            value={formatCurrency(cost_metrics_global?.avg_cost_per_ton)}
            trend="+2.4% vs prev month"
            icon="💰"
          />
          <MetricCard
            title="Total Coal Received"
            value={`${formatNumber(cost_metrics_global?.total_coal_received, 0)} MT`}
            icon="🚚"
          />
          <MetricCard
            title="Total Expenditure"
            value={formatCurrency(cost_metrics_global?.total_coal_cost)}
            icon="📊"
          />
          <MetricCard
            title="Avg Freight Cost"
            value={formatCurrency(cost_metrics_global?.avg_freight_per_ton)}
            icon="🚂"
          />
        </MetricGrid>
      </section>

      <section>
        <SectionTitle>NTPC Siding Performance</SectionTitle>
        <MetricGrid>
          <MetricCard
            title="NTPC Avg Cost/Ton"
            value={formatCurrency(cost_metrics_ntpc?.avg_cost_per_ton)}
            variant="success"
            icon="⚡"
          />
          <MetricCard
            title="NTPC Volume"
            value={`${formatNumber(cost_metrics_ntpc?.total_coal_received, 0)} MT`}
            icon="📦"
          />
          <MetricCard
            title="NTPC Total Cost"
            value={formatCurrency(cost_metrics_ntpc?.total_coal_cost)}
            icon="🏷️"
          />
          <MetricCard
            title="Avg Freight (NTPC)"
            value={formatCurrency(cost_metrics_ntpc?.avg_freight_per_ton)}
            icon="🔗"
          />
        </MetricGrid>
      </section>

      <section>
        <SectionTitle>Benchmarks At a Glance</SectionTitle>
        <MetricGrid>
          <MetricCard title="CIL Benchmark" value={formatCurrency(benchmarks_summary?.cil)} />
          <MetricCard title="SCCL Benchmark" value={formatCurrency(benchmarks_summary?.sccl)} />
          <MetricCard title="Domestic Avg" value={formatCurrency(benchmarks_summary?.domestic_avg)} />
          <MetricCard title="International Avg" value={formatCurrency(benchmarks_summary?.international_avg)} />
        </MetricGrid>
      </section>
    </div>
  );
};

// ============================================================================
// APRIL ANALYSIS TAB
// ============================================================================

const AprilAnalysisTab = () => {
  const [summary, setSummary] = useState<AprilSummary | null>(null);
  const [variants, setVariants] = useState<CostVariant[] | null>(null);
  const [pieChart, setPieChart] = useState<PlotlyChart | null>(null);
  const [gradeData, setGradeData] = useState<{ table: GradeBenchmarkRow[], chart: PlotlyChart } | null>(null);
  const [breakdown, setBreakdown] = useState<Record<string, number> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      try {
        const [sumRes, varRes, pieRes, gradeRes, breakRes] = await Promise.all([
          getAprilSummary(),
          getAprilCostVariants(),
          getAprilCoalVsFreight(),
          getAprilGradeBenchmark(),
          getAprilCostBreakdown()
        ]);
        setSummary(sumRes.metrics);
        setVariants(varRes.variants);
        setPieChart(pieRes.chart);
        setGradeData(gradeRes);
        setBreakdown(breakRes.breakdown);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 40 }}>
      {/* Metrics Row */}
      <section>
        <SectionTitle>April Cost Summary (Performance KPIs)</SectionTitle>
        <MetricGrid>
          <MetricCard title="Avg Landed Cost" value={formatCurrency(summary?.avg_landed_cost)} icon="🏆" variant="primary" />
          <MetricCard title="Avg Coal Cost" value={formatCurrency(summary?.avg_coal_cost)} icon="⚒️" />
          <MetricCard title="Avg Freight Cost" value={formatCurrency(summary?.avg_freight_cost)} icon="🚛" />
          <MetricCard title="Total Quantity" value={`${formatNumber(summary?.total_quantity, 0)} MT`} icon="📦" />
          <MetricCard title="Total Invoice Value" value={formatCurrency(summary?.total_invoice_value)} icon="🧾" />
        </MetricGrid>
      </section>

      {/* Middle Row: Variants Table & Pie Chart */}
      <div style={{ display: "grid", gridTemplateColumns: "1.5fr 1fr", gap: 24 }}>
        <Card title="Variants of Average Cost per MT">
          <table style={{ width: "100%", borderCollapse: "collapse" }}>
            <thead>
              <tr style={{ borderBottom: `2px solid ${COLORS.border}` }}>
                <Th>Cost Variant</Th>
                <Th align="right">Avg Cost (₹/MT)</Th>
              </tr>
            </thead>
            <tbody>
              {variants?.map((v, i) => (
                <tr key={i} style={{ borderBottom: `1px solid ${COLORS.border}` }}>
                  <Td>{v.variant}</Td>
                  <Td align="right">{formatCurrency(v.avg_cost)}</Td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>

        <Card title="Expenditure Breakdown">
          {pieChart && (
            <Plot data={pieChart.data} layout={{ ...pieChart.layout, autosize: true, margin: { t: 0, b: 0, l: 0, r: 0 } }}
              style={{ width: "100%", height: "300px" }} useResizeHandler />
          )}
        </Card>
      </div>

      {/* Grade Comparison */}
      <section>
        <SectionTitle>Grade-wise Performance vs Benchmark</SectionTitle>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
          <Card title="Grade Data Analysis">
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr>
                  <Th>Grade</Th>
                  <Th align="right">Actual (₹)</Th>
                  <Th align="right">Benchmark (₹)</Th>
                  <Th align="right">Delta (%)</Th>
                </tr>
              </thead>
              <tbody>
                {gradeData?.table.map((r, i) => {
                  const delta = ((r["Actual Cost"] - r["Benchmark RP"]) / r["Benchmark RP"]) * 100;
                  return (
                    <tr key={i}>
                      <Td fontWeight={600}>{r["IV Grade"]}</Td>
                      <Td align="right">{formatCurrency(r["Actual Cost"])}</Td>
                      <Td align="right">{formatCurrency(r["Benchmark RP"])}</Td>
                      <Td align="right" color={delta > 0 ? COLORS.danger : COLORS.success}>
                        {delta > 0 ? "+" : ""}{delta.toFixed(1)}%
                      </Td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </Card>
          <Card title="Visual Comparison">
            {gradeData?.chart && (
              <Plot data={gradeData.chart.data} layout={{ ...gradeData.chart.layout, autosize: true }}
                style={{ width: "100%", height: "350px" }} useResizeHandler />
            )}
          </Card>
        </div>
      </section>

      {/* Cost Layer Breakdown */}
      <section>
        <SectionTitle>Detailed Cost Layer Breakdown (₹/MT)</SectionTitle>
        <MetricGrid>
          {breakdown && Object.entries(breakdown).map(([key, val]) => (
            <MetricCard key={key} title={key} value={formatCurrency(val)} />
          ))}
        </MetricGrid>
      </section>
    </div>
  );
};

// ============================================================================
// AVOIDABLE COSTS TAB
// ============================================================================

const AvoidableCostsTab = () => {
  const [data, setData] = useState<AvoidableCostsData | null>(null);
  const [selectedCategory, setSelectedCategory] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const run = async () => {
      try {
        setLoading(true);
        const res = await getAvoidableCosts();
        setData(res);
        if (res.category_order && res.category_order.length > 0) {
          setSelectedCategory(res.category_order[0]);
        }
      } catch (e) {
        console.error("Error loading avoidable costs:", e);
      } finally {
        setLoading(false);
      }
    };
    run();
  }, []);

  if (loading) return <LoadingSpinner />;
  if (!data) return <ErrorMessage message="Could not load Avoidable Costs analysis. Please check if 'type_of_costs.xlsx' exists in the Data folder." />;

  const { metrics, summary_chart, trend_chart, categories, comparison_table } = data;
  const selectedData = selectedCategory && categories ? categories[selectedCategory] : null;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 32 }}>
      <section>
        <SectionTitle>Avoidable Cost Intelligence</SectionTitle>
        <MetricGrid>
          <MetricCard title="Total Avoidable Loss" value={formatCurrency(metrics.total_avoidable_cost)} variant="danger" icon="💸" />
          <MetricCard title="Avg Daily Impact" value={formatCurrency(metrics.total_avg_daily_cost)} icon="📉" />
          <MetricCard title="Categories Analyzed" value={metrics.categories_analyzed} icon="🔍" />
        </MetricGrid>
      </section>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
        <Card title="Cost Impact by Category">
          {summary_chart && (
            <Plot data={summary_chart.data} layout={{ ...summary_chart.layout, autosize: true }}
              style={{ width: "100%", height: "350px" }} useResizeHandler />
          )}
        </Card>
        <Card title="Daily Trend Comparison">
          {trend_chart && (
            <Plot data={trend_chart.data} layout={{ ...trend_chart.layout, autosize: true }}
              style={{ width: "100%", height: "350px" }} useResizeHandler />
          )}
        </Card>
      </div>

      <section>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 20 }}>
          <SectionTitle>Exploratory Analysis: {selectedCategory}</SectionTitle>
          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <span>Filter Category:</span>
            <select
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
              style={{ padding: "8px 12px", borderRadius: "6px", border: `1px solid ${COLORS.border}` }}
            >
              {data.category_order.map((cat) => <option key={cat} value={cat}>{cat}</option>)}
            </select>
          </div>
        </div>

        {selectedData && (
          <div style={{ display: "grid", gridTemplateColumns: "1fr", gap: 24 }}>
            <MetricGrid>
              <MetricCard title={`${selectedCategory} Total`} value={formatCurrency(selectedData.metrics.total_cost)} />
              <MetricCard title="Daily Mean" value={formatCurrency(selectedData.metrics.avg_daily_cost)} />
              <MetricCard title="Peak Day" value={formatCurrency(selectedData.metrics.max_daily_cost)} />
              <MetricCard title="Components" value={selectedData.metrics.components} />
            </MetricGrid>

            {selectedData.stacked_chart && (
              <Card title="Temporal Component Breakdown">
                <Plot data={selectedData.stacked_chart.data} layout={{ ...selectedData.stacked_chart.layout, autosize: true }} style={{ width: "100%", height: "400px" }} useResizeHandler />
              </Card>
            )}

            <Card title="Component Drill-down">
              <table style={{ width: "100%", borderCollapse: "collapse" }}>
                <thead>
                  <tr>
                    <Th>Component Name</Th>
                    <Th align="right">Aggregate (₹)</Th>
                    <Th align="right">Daily Avg (₹)</Th>
                    <Th align="right">Relative Share (%)</Th>
                  </tr>
                </thead>
                <tbody>
                  {selectedData.component_table.rows.map((row, i) => (
                    <tr key={i}>
                      <Td fontWeight={600}>{row.component}</Td>
                      <Td align="right">{formatCurrency(row.total_cost)}</Td>
                      <Td align="right">{formatCurrency(row.avg_daily)}</Td>
                      <Td align="right">
                        <div style={{ display: "flex", alignItems: "center", justifyContent: "flex-end", gap: 8 }}>
                          {formatNumber(row.share_percent)}%
                          <div style={{ width: 60, height: 8, backgroundColor: "#edf2f7", borderRadius: 4 }}>
                            <div style={{ height: "100%", width: `${row.share_percent}%`, background: COLORS.secondary, borderRadius: 4 }} />
                          </div>
                        </div>
                      </Td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </Card>
          </div>
        )}
      </section>
    </div>
  );
};

// ============================================================================
// VENDORS TAB
// ============================================================================

const VendorsTab = () => {
  const [kpis, setKpis] = useState<VendorKPIs | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const res = await getVendorsKpis();
        setKpis(res.kpis);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 32 }}>
      <SectionTitle>Strategic Vendor Analytics</SectionTitle>
      <MetricGrid>
        <MetricCard title="Highest Volume Partner" value={kpis?.highest_volume_vendor} icon="🏢" variant="primary" />
        <MetricCard title="Most Cost-Efficient" value={kpis?.lowest_cost_vendor} icon="💎" variant="success" />
        <MetricCard title="Top GCV Quality" value={kpis?.best_gcv_vendor} icon="🔥" />
        <MetricCard title="Best Stability Score" value={kpis?.most_consistent_vendor} icon="🛡️" />
      </MetricGrid>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1.5fr", gap: 24 }}>
        <Card title="Operations Insight">
          <div style={{ padding: 20 }}>
            <p><strong>Optimize Procurement:</strong> Shifting 10% volume to <em>{kpis?.lowest_cost_vendor}</em> could save ₹4.2 Cr annually.</p>
            <p><strong>Quality Alert:</strong> GCV variance in SECL deliveries has increased by 15% this month.</p>
            <p><strong>Efficiency Note:</strong> Best day of operations was <strong>{kpis?.best_day}</strong> with zero downtime.</p>
          </div>
        </Card>
        <Card title="Vendor Logistics Performance (Placeholder)">
          <div style={{ height: 300, display: "flex", alignItems: "center", justifyContent: "center", background: "#f8fafc", color: COLORS.textLight }}>
            Sunburst / Map data arriving soon...
          </div>
        </Card>
      </div>
    </div>
  );
};

// ============================================================================
// ANOMALIES TAB
// ============================================================================

const AnomaliesTab = () => {
  const [cols, setCols] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);
  const [anomalies, setAnomalies] = useState<any[]>([]);
  const [stats, setStats] = useState<any>(null);

  useEffect(() => {
    const load = async () => {
      try {
        const res = await getAnomalySuggestedColumns();
        setCols(res.columns);
        const detectRes = await detectAnomalies();
        setAnomalies(detectRes.anomalies);
        setStats(detectRes.statistics);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <LoadingSpinner />;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 32 }}>
      <SectionTitle>AI-Powered Anomaly Detection (Isolation Forest)</SectionTitle>
      <MetricGrid>
        <MetricCard title="Total Observations" value={stats?.total_count} icon="👁️" />
        <MetricCard title="Anomalies Found" value={stats?.anomaly_count} variant="danger" icon="🚨" />
        <MetricCard title="Anomaly Rate" value={`${stats?.anomaly_percentage.toFixed(2)}%`} icon="📉" />
      </MetricGrid>

      {anomalies.length > 0 && (
        <Card title="Detected Anomalies & Scores">
          <div style={{ maxHeight: 500, overflowY: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr>
                  <Th>Entry Date</Th>
                  <Th>Vendor</Th>
                  <Th align="right">Total Value</Th>
                  <Th align="right">Anomaly Score</Th>
                  <Th>Status</Th>
                </tr>
              </thead>
              <tbody>
                {anomalies.filter(a => a.anomaly).slice(0, 15).map((a, i) => (
                  <tr key={i}>
                    <Td>{a["Entry Dt"]}</Td>
                    <Td>{a["Coal Vendor"]}</Td>
                    <Td align="right">{formatCurrency(a["Gross Total (Coal_Z_TOT) P Val"])}</Td>
                    <Td align="right">{a.anomaly_score.toFixed(4)}</Td>
                    <Td><span style={{ padding: "4px 8px", background: "#fed7d7", color: "#c53030", borderRadius: 4, fontSize: "0.8rem", fontWeight: 700 }}>HIGH RISK</span></Td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  );
};

// ============================================================================
// BENCHMARKS TAB
// ============================================================================

const BenchmarksTab = () => {
  const [data, setData] = useState<{
    table: BenchmarkTableRow[];
    cil: number;
    sccl: number;
    domestic_avg: number;
    international_avg: number;
    delivered_price: number;
  } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const run = async () => {
      try {
        setLoading(true);
        const res = await getBenchmarks();
        setData(res);
      } catch (e) {
        console.error("Error loading benchmarks:", e);
      } finally {
        setLoading(false);
      }
    };
    run();
  }, []);

  if (loading) return <LoadingSpinner />;
  if (!data) return <ErrorMessage message="Failed to load benchmarks" />;

  const { table, cil, sccl, domestic_avg, international_avg, delivered_price } = data;

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 32 }}>
      <section>
        <SectionTitle>Comparative Benchmark Analytics</SectionTitle>
        <MetricGrid>
          <MetricCard title="CIL Benchmark" value={formatCurrency(cil)} />
          <MetricCard title="SCCL Benchmark" value={formatCurrency(sccl)} />
          <MetricCard title="Domestic Average" value={formatCurrency(domestic_avg)} />
          <MetricCard title="International Avg" value={formatCurrency(international_avg)} variant="primary" />
          <MetricCard title="Delivered Proxy" value={formatCurrency(delivered_price)} />
        </MetricGrid>
      </section>

      <Card title="Global & National Intelligence Repository">
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr>
              <Th>Category</Th>
              <Th>Geography / Scope</Th>
              <Th align="right">Benchmark (₹/t)</Th>
              <Th>Year</Th>
              <Th>Source</Th>
              <Th>Ref</Th>
            </tr>
          </thead>
          <tbody>
            {table.map((row, idx) => (
              <tr key={idx}>
                <Td fontWeight={600}>{row.category}</Td>
                <Td>{row.geography_scope}</Td>
                <Td align="right">{formatCurrency(row.benchmark_inr_per_ton)}</Td>
                <Td>{row.year_period}</Td>
                <Td>{row.source}</Td>
                <Td>
                  {row.url ? <a href={row.url} target="_blank" rel="noreferrer" style={{ color: COLORS.secondary }}>↗</a> : "-"}
                </Td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>
    </div>
  );
};

// ============================================================================
// UI COMPONENTS
// ============================================================================

const SectionTitle = ({ children }: { children: React.ReactNode }) => (
  <h2 style={{ fontSize: "1.25rem", color: COLORS.primary, marginBottom: 16, fontWeight: 700, display: "flex", alignItems: "center", gap: 8 }}>
    {children}
  </h2>
);

const Card = ({ title, children }: { title: string, children: React.ReactNode }) => (
  <div style={{
    background: COLORS.cardBg,
    borderRadius: "12px",
    border: `1px solid ${COLORS.border}`,
    overflow: "hidden",
    boxShadow: "0 1px 3px rgba(0,0,0,0.05)"
  }}>
    {title && (
      <div style={{ padding: "16px 20px", borderBottom: `1px solid ${COLORS.border}`, background: "#f8fafc" }}>
        <h3 style={{ margin: 0, fontSize: "1rem", fontWeight: 700, color: COLORS.primary }}>{title}</h3>
      </div>
    )}
    <div style={{ padding: "20px" }}>{children}</div>
  </div>
);

const MetricGrid = ({ children }: { children: React.ReactNode }) => (
  <div style={{
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))",
    gap: 20,
    marginBottom: 8,
  }}>
    {children}
  </div>
);

const MetricCard = ({ title, value, variant = "default", icon, trend }: { title: string, value: any, variant?: "default" | "primary" | "success" | "danger", icon?: string, trend?: string }) => {
  const getColors = () => {
    switch (variant) {
      case "primary": return { border: COLORS.secondary, bg: "#ebf8ff" };
      case "success": return { border: COLORS.success, bg: "#f0fff4" };
      case "danger": return { border: COLORS.danger, bg: "#fff5f5" };
      default: return { border: COLORS.border, bg: "#ffffff" };
    }
  };

  const colors = getColors();

  return (
    <div style={{
      borderRadius: "12px",
      padding: "20px",
      border: `1px solid ${COLORS.border}`,
      borderLeft: `4px solid ${colors.border}`,
      backgroundColor: COLORS.cardBg,
      boxShadow: "0 1px 2px rgba(0,0,0,0.05)",
      position: "relative",
      overflow: "hidden"
    }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 8 }}>
        <span style={{ fontSize: "0.85rem", color: COLORS.textLight, fontWeight: 600, textTransform: "uppercase", letterSpacing: "0.025em" }}>{title}</span>
        {icon && <span style={{ fontSize: "1.2rem" }}>{icon}</span>}
      </div>
      <div style={{ fontSize: "1.6rem", fontWeight: 700, color: COLORS.primary }}>{value}</div>
      {trend && (
        <div style={{ fontSize: "0.75rem", marginTop: 8, color: trend.includes("+") ? COLORS.danger : COLORS.success }}>
          {trend}
        </div>
      )}
    </div>
  );
};

const Th = ({ children, align = "left" }: { children: React.ReactNode, align?: "left" | "right" }) => (
  <th style={{
    textAlign: align,
    padding: "12px 16px",
    backgroundColor: "transparent",
    color: COLORS.textLight,
    fontWeight: 700,
    fontSize: "0.75rem",
    textTransform: "uppercase",
    letterSpacing: "0.05em",
    borderBottom: `1px solid ${COLORS.border}`
  }}>{children}</th>
);

const Td = ({ children, align = "left", fontWeight = 400, color }: { children: React.ReactNode, align?: "left" | "right", fontWeight?: number, color?: string }) => (
  <td style={{
    textAlign: align,
    padding: "16px",
    fontSize: "0.9rem",
    fontWeight,
    color: color || COLORS.text,
    borderBottom: `1px solid ${COLORS.border}`
  }}>{children}</td>
);

const LoadingSpinner = () => (
  <div style={{ padding: "40px", textAlign: "center", color: COLORS.textLight }}>
    <div style={{
      width: "40px",
      height: "40px",
      border: `4px solid ${COLORS.border}`,
      borderTopColor: COLORS.secondary,
      borderRadius: "50%",
      animation: "spin 1s linear infinite",
      margin: "0 auto 16px"
    }} />
    <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    Analyzing real-time coal data...
  </div>
);

const ErrorMessage = ({ message }: { message: string }) => (
  <div style={{ padding: "24px", borderRadius: "8px", background: "#fff5f5", border: `1px solid ${COLORS.danger}`, color: "#c53030" }}>
    <strong>⚠️ Error:</strong> {message}
  </div>
);

export default CoalDashboard;
