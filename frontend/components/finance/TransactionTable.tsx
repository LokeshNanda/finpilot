"use client";

import { useState } from "react";
import { Badge } from "@/components/ui/badge";
import { cn, formatRupees } from "@/lib/utils";
import type { Transaction } from "@/lib/types";

export interface TransactionTableProps {
  transactions: Transaction[];
  onCategoryChange?: (id: number, category: string, subcategory?: string) => void;
  className?: string;
}

export function TransactionTable({
  transactions,
  onCategoryChange,
  className,
}: TransactionTableProps) {
  const [sortBy, setSortBy] = useState<"date" | "amount">("date");
  const [filter, setFilter] = useState("");

  const filtered = transactions.filter(
    (t) =>
      !filter ||
      t.description.toLowerCase().includes(filter.toLowerCase()) ||
      (t.category?.toLowerCase().includes(filter.toLowerCase()) ?? false)
  );

  const sorted = [...filtered].sort((a, b) => {
    if (sortBy === "date") return b.date.localeCompare(a.date);
    return Math.abs(b.amount_paise) - Math.abs(a.amount_paise);
  });

  return (
    <div className={cn("space-y-4", className)}>
      <div className="flex gap-4 items-center">
        <input
          type="text"
          placeholder="Filter by description or category..."
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="flex-1 rounded-md border border-input bg-background px-3 py-2 text-sm"
        />
        <button
          type="button"
          onClick={() => setSortBy(sortBy === "date" ? "amount" : "date")}
          className="text-sm text-muted-foreground hover:text-foreground"
        >
          Sort by {sortBy === "date" ? "amount" : "date"}
        </button>
      </div>
      <div className="rounded-lg border border-border overflow-hidden">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border bg-muted/50">
              <th className="text-left p-3 font-medium">Date</th>
              <th className="text-left p-3 font-medium">Description</th>
              <th className="text-left p-3 font-medium">Category</th>
              <th className="text-right p-3 font-medium">Amount</th>
            </tr>
          </thead>
          <tbody>
            {sorted.map((tx) => {
              const isCredit = tx.amount_paise > 0;
              return (
                <tr
                  key={tx.id}
                  className="border-b border-border hover:bg-muted/30"
                >
                  <td className="p-3 text-muted-foreground">{tx.date}</td>
                  <td className="p-3">
                    <span className="font-medium">{tx.description}</span>
                  </td>
                  <td className="p-3">
                    {tx.category ? (
                      <Badge variant="secondary">{tx.category}</Badge>
                    ) : (
                      <span className="text-muted-foreground">—</span>
                    )}
                  </td>
                  <td
                    className={cn(
                      "p-3 text-right font-mono font-semibold",
                      isCredit ? "text-green-500" : "text-red-400"
                    )}
                  >
                    {isCredit ? "+" : ""}₹{formatRupees(tx.amount_paise)}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
