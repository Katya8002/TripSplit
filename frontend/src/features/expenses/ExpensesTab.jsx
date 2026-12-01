import { useEffect, useState } from "react";

import ExpenseForm from "./ExpenseForm";
import ExpenseList from "./ExpenseList";
import BalanceList from "./BalanceList";
import TransferList from "./TransferList";

import {
  fetchExpenses,
  fetchMembers,
  fetchBalances,
} from "./expensesApi";

export default function ExpensesTab({ tripId }) {
  const [expenses, setExpenses] = useState([]);
  const [members, setMembers] = useState([]);
  const [balances, setBalances] = useState([]);
  const [transfers, setTransfers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [version, setVersion] = useState(0);

  useEffect(() => {
    let ignore = false;

    Promise.all([
      fetchExpenses(tripId),
      fetchMembers(tripId),
      fetchBalances(tripId),
    ])
      .then(([expensesData, membersData, balancesData]) => {
        if (!ignore) {
          setExpenses(expensesData);
          setMembers(membersData);
          setBalances(balancesData.balances);
          setTransfers(balancesData.transfers);
          setError("");
        }
      })
      .catch(() => {
        if (!ignore) {
          setError("Не вдалося завантажити витрати");
        }
      })
      .finally(() => {
        if (!ignore) {
          setLoading(false);
        }
      });

    return () => {
      ignore = true;
    };
  }, [tripId, version]);

  function handleCreated(expense) {
    setExpenses((prev) => [expense, ...prev]);
    setVersion((prev) => prev + 1);
  }

  if (loading) return <p>Завантаження...</p>;
  if (error) return <p>{error}</p>;

  return (
    <div>
      <h2>Витрати</h2>

      <ExpenseForm
        tripId={tripId}
        members={members}
        onCreated={handleCreated}
      />

      <hr />

      <ExpenseList
        expenses={expenses}
        members={members}
      />

      <hr />

      <BalanceList balances={balances} />

      <hr />

      <TransferList
        transfers={transfers}
        members={members}
      />
    </div>
  );
}