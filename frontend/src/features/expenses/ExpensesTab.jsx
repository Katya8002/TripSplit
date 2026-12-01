import { useEffect, useState } from "react";

import ExpenseForm from "./ExpenseForm";
import ExpenseList from "./ExpenseList";
import BalanceList from "./BalanceList";
import TransferList from "./TransferList";
import "./expenses.css";

import {
  fetchExpenses,
  fetchMembers,
  fetchBalances,
  fetchCurrentUser,
  createSettlement,
} from "./expensesApi";

export default function ExpensesTab({ tripId }) {
  const [expenses, setExpenses] = useState([]);
  const [members, setMembers] = useState([]);
  const [balances, setBalances] = useState([]);
  const [transfers, setTransfers] = useState([]);
  const [currentUser, setCurrentUser] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [version, setVersion] = useState(0);
  const [loadedVersion, setLoadedVersion] = useState(-1);
  const [settling, setSettling] = useState(false);
  const [settlementError, setSettlementError] = useState("");

  useEffect(() => {
    let ignore = false;

    Promise.all([
      fetchExpenses(tripId),
      fetchMembers(tripId),
      fetchBalances(tripId),
      fetchCurrentUser(),
    ])
      .then(([expensesData, membersData, balancesData, userData]) => {
        if (!ignore) {
          setExpenses(expensesData);
          setMembers(membersData);
          setBalances(balancesData.balances);
          setTransfers(balancesData.transfers);
          setCurrentUser(userData);
          setLoadedVersion(version);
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

  async function handleSettlement(transfer) {
    if (!window.confirm("Підтвердити погашення боргу?")) {
      return;
    }

    setSettling(true);
    setSettlementError("");

    try {
      await createSettlement(tripId, {
        from_member: transfer.from_member,
        to_member: transfer.to_member,
        amount: Number(transfer.amount).toFixed(2),
      });

      setVersion((prev) => prev + 1);
    } catch {
      setSettlementError(
        "Не вдалося підтвердити погашення. Перевірте оновлені баланси."
      );
      setVersion((prev) => prev + 1);
    } finally {
      setSettling(false);
    }
  }

  const currentMember = members.find(
    (member) => member.user === currentUser?.id
  );

  if (loading) return <p>Завантаження...</p>;

  if (error) {
    return (
      <div>
        <p className="expense-error">{error}</p>

        <button
          type="button"
          onClick={() => {
            setError("");
            setLoading(true);
            setVersion((prev) => prev + 1);
          }}
        >
          Спробувати ще раз
        </button>
      </div>
    );
  }

  return (
    <div>
      <h2>Витрати</h2>

      <ExpenseForm
        tripId={tripId}
        members={members}
        onCreated={handleCreated}
      />

      <ExpenseList
        expenses={expenses}
        members={members}
      />

      <BalanceList balances={balances} />

      {settlementError && (
        <p className="expense-error">{settlementError}</p>
      )}

      <TransferList
        transfers={transfers}
        members={members}
        currentMemberId={currentMember?.id}
        onSettle={handleSettlement}
        disabled={settling || loadedVersion !== version}
      />
    </div>
  );
}