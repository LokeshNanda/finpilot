"use client";

import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { InsightCard } from "@/components/finance/InsightCard";
import { StatementUploader } from "@/components/finance/StatementUploader";
import { api } from "@/lib/api";
import { formatRupees, formatRupeesShort } from "@/lib/utils";

export default function DashboardPage() {
  const now = new Date();
  const [summary, setSummary] = useState<{
    income_paise: number;
    expense_paise: number;
    by_category: { category: string; total_paise: number; count: number }[];
  } | null>(null);
  const [netWorth, setNetWorth] = useState(0);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      const [summaryRes, accountsRes] = await Promise.all([
        api.transactions.summary(now.getFullYear(), now.getMonth() + 1),
        api.accounts.list(),
      ]);
      setSummary(summaryRes);
      let total = 0;
      for (const acc of accountsRes) {
        const bal = await api.accounts.balance(acc.id);
        total += bal.balance_paise;
      }
      setNetWorth(total);
    } catch {
      setSummary({
        income_paise: 0,
        expense_paise: 0,
        by_category: [],
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleUpload = async (file: File, password?: string) => {
    await api.statements.upload(file, password);
    fetchData();
  };

  const chartData = summary
    ? [
        { name: "Income", amount: summary.income_paise / 100, fill: "#22c55e" },
        { name: "Expense", amount: summary.expense_paise / 100, fill: "#ef4444" },
      ]
    : [];

  const topCategories = (summary?.by_category ?? [])
    .sort((a, b) => b.total_paise - a.total_paise)
    .slice(0, 5);

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold mb-2">Dashboard</h1>
        <p className="text-muted-foreground">
          Your financial overview. Upload statements to get started.
        </p>
      </div>

      <StatementUploader onUpload={handleUpload} />

      {loading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : (
        <>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            <InsightCard
              title="Net Worth"
              value={formatRupeesShort(netWorth)}
              description="Total across all accounts"
            />
            <InsightCard
              title="Monthly Income"
              value={`₹${formatRupees(summary?.income_paise ?? 0)}`}
            />
            <InsightCard
              title="Monthly Expense"
              value={`₹${formatRupees(summary?.expense_paise ?? 0)}`}
              description="This month"
            />
          </div>

          <div className="rounded-lg border border-border p-4">
            <h2 className="text-lg font-semibold mb-4">Income vs Expense</h2>
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
                  <XAxis dataKey="name" className="text-xs" />
                  <YAxis />
                  <Tooltip
                    formatter={(v: number) => `₹${v.toLocaleString("en-IN")}`}
                  />
                  <Bar dataKey="amount" name="Amount (₹)" />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="rounded-lg border border-border p-4">
            <h2 className="text-lg font-semibold mb-4">Top 5 Spending Categories</h2>
            {topCategories.length === 0 ? (
              <p className="text-muted-foreground text-sm">
                No categories yet. Upload a statement to see breakdown.
              </p>
            ) : (
              <ul className="space-y-2">
                {topCategories.map((c) => (
                  <li
                    key={c.category}
                    className="flex justify-between items-center font-mono"
                  >
                    <span className="capitalize">{c.category}</span>
                    <span className="text-red-400">
                      ₹{formatRupees(c.total_paise)}
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </>
      )}
    </div>
  );
}
