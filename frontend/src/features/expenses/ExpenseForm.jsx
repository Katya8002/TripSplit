import { useState } from "react";

import { createExpense } from "./expensesApi";
import "./expenses.css";

export default function ExpenseForm({ tripId, members, onCreated }) {
  const [title, setTitle] = useState("");
  const [amount, setAmount] = useState("");
  const [paidBy, setPaidBy] = useState("");
  const [splitMethod, setSplitMethod] = useState("equal");
  const [customAmounts, setCustomAmounts] = useState({});

  const [participants, setParticipants] = useState(
    members.map((member) => member.id)
  );

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const totalCents = Math.round(Number(amount) * 100);

  const assignedCents = participants.reduce(
    (sum, id) =>
      sum + Math.round(Number(customAmounts[id] || 0) * 100),
    0
  );

  const remainingCents = totalCents - assignedCents;

  function toggleParticipant(id) {
    if (participants.includes(id)) {
      setParticipants(participants.filter((member) => member !== id));
    } else {
      setParticipants([...participants, id]);
    }
  }

  function updateCustomAmount(id, value) {
    setCustomAmounts((prev) => ({
      ...prev,
      [id]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    if (participants.length === 0) {
      setError("Оберіть хоча б одного учасника");
      return;
    }

    const payload = {
      title: title.trim(),
      amount: amount,
      paid_by: Number(paidBy),
    };

    if (splitMethod === "equal") {
      payload.participants = participants;
    } else {
      const customShares = participants.map((id) => ({
        member: id,
        amount: customAmounts[id] ?? "",
      }));

      if (customShares.some((share) => share.amount === "")) {
        setError("Вкажіть суму для кожного учасника");
        return;
      }

      if (remainingCents !== 0) {
        setError("Сума часток повинна дорівнювати сумі витрати");
        return;
      }

      payload.custom_shares = customShares;
    }

    setLoading(true);

    try {
      const expense = await createExpense(tripId, payload);

      onCreated(expense);
      setTitle("");
      setAmount("");
      setCustomAmounts({});
    } catch {
      setError("Не вдалося додати витрату. Перевірте дані.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="expense-form" onSubmit={handleSubmit}>
      <h3>Додати витрату</h3>

      <div>
        <label>
          Назва витрати
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Наприклад, вечеря"
            maxLength={200}
            required
          />
        </label>
      </div>

      <div>
        <label>
          Сума
          <input
            type="number"
            value={amount}
            onChange={(e) => setAmount(e.target.value)}
            min="0.01"
            max="99999999.99"
            step="0.01"
            required
          />
        </label>
      </div>

      <div>
        <label>
          Хто оплатив
          <select
            value={paidBy}
            onChange={(e) => setPaidBy(e.target.value)}
            required
          >
            <option value="">Оберіть учасника</option>

            {members.map((member) => (
              <option key={member.id} value={member.id}>
                {member.username}
              </option>
            ))}
          </select>
        </label>
      </div>

      <div>
        <label>
          Спосіб розподілу
          <select
            value={splitMethod}
            onChange={(e) => setSplitMethod(e.target.value)}
          >
            <option value="equal">Розділити порівну</option>
            <option value="custom">Вказати власні суми</option>
          </select>
        </label>
      </div>

      <fieldset>
        <legend>Між ким розподілити витрату</legend>

        {members.map((member) => (
          <div key={member.id}>
            <label>
              <input
                type="checkbox"
                checked={participants.includes(member.id)}
                onChange={() => toggleParticipant(member.id)}
              />
              {member.username}
            </label>

            {splitMethod === "custom" &&
              participants.includes(member.id) && (
                <label>
                  Частка учасника {member.username}
                  <input
                    type="number"
                    value={customAmounts[member.id] ?? ""}
                    onChange={(e) =>
                      updateCustomAmount(member.id, e.target.value)
                    }
                    min="0"
                    max="99999999.99"
                    step="0.01"
                    placeholder="0.00"
                    required
                  />
                </label>
              )}
          </div>
        ))}
      </fieldset>

      {splitMethod === "custom" && (
        <div className="split-summary">
          <p>
            Розподілено: {(assignedCents / 100).toFixed(2)}
          </p>

          {remainingCents > 0 && (
            <p>
              Залишилось розподілити:
              {" "}{(remainingCents / 100).toFixed(2)}
            </p>
          )}

          {remainingCents < 0 && (
            <p className="expense-error">
              Перевищення суми:
              {" "}{(-remainingCents / 100).toFixed(2)}
            </p>
          )}

          {remainingCents === 0 &&
            totalCents > 0 &&
            participants.length > 0 &&
            participants.every((id) =>
              customAmounts[id] !== undefined &&
              customAmounts[id] !== "" &&
              Number(customAmounts[id]) >= 0
            ) && (
              <p className="balance-positive">
                Суму розподілено правильно
              </p>
            )}
        </div>
      )}

      {error && <p className="expense-error">{error}</p>}

      <button type="submit" disabled={loading}>
        {loading ? "Збереження..." : "Додати витрату"}
      </button>
    </form>
  );
}