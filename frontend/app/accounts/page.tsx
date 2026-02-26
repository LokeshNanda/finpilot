"use client";

import { useEffect, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { api } from "@/lib/api";
import { formatRupees } from "@/lib/utils";
import type { BankAccount } from "@/lib/types";

export default function AccountsPage() {
  const [accounts, setAccounts] = useState<BankAccount[]>([]);
  const [balances, setBalances] = useState<Record<number, number>>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.accounts
      .list()
      .then(async (accs) => {
        setAccounts(accs);
        const res: Record<number, number> = {};
        for (const a of accs) {
          const b = await api.accounts.balance(a.id);
          res[a.id] = b.balance_paise;
        }
        setBalances(res);
      })
      .catch(() => setAccounts([]))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold mb-2">Accounts</h1>
        <p className="text-muted-foreground">
          Your linked bank accounts and balances.
        </p>
      </div>

      {loading ? (
        <p className="text-muted-foreground">Loading...</p>
      ) : accounts.length === 0 ? (
        <p className="text-muted-foreground">
          No accounts yet. Upload a bank statement to add one.
        </p>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {accounts.map((acc) => (
            <Card key={acc.id}>
              <CardHeader className="pb-2">
                <CardTitle className="text-base">{acc.display_name}</CardTitle>
                <p className="text-sm text-muted-foreground">
                  {acc.bank_name} •••• {acc.account_number_masked}
                </p>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-mono font-bold">
                  ₹{formatRupees(balances[acc.id] ?? 0)}
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
