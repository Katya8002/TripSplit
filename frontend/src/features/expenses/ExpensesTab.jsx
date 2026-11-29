import { useEffect, useState } from "react";

import ExpenseForm from "./ExpenseForm";
import ExpenseList from "./ExpenseList";
import { fetchExpenses, fetchMembers } from "./expensesApi";

export default function ExpensesTab({ tripId }) {
  const [expenses, setExpenses] = useState([]);
  const [members, setMembers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let ignore = false;

    Promise.all([
      fetchExpenses(tripId),
      fetchMembers(tripId),
    ])
      .then(([expensesData, membersData]) => {
        if (!ignore) {
          setExpenses(expensesData);
          setMembers(membersData);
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
  }, [tripId]);

  function handleCreated(expense) {
    setExpenses((prev) => [expense, ...prev]);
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
    </div>
  );
}