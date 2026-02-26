"use client";

import { useEffect, useState } from "react";
import { TransactionTable } from "@/components/finance/TransactionTable";
import { api } from "@/lib/api";
import type { Transaction } from "@/lib/types";

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.transactions
      .list({ limit: 200 })
      .then((res) => setTransactions(res.transactions))
      .catch(() => setTransactions([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold mb-2">Transactions</h1>
        <p className="text-muted-foreground">
          View and filter your transaction history.
        </p>
      </div>

      {loading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : (
        <TransactionTable transactions={transactions} />
      )}
    </div>
  );
}
