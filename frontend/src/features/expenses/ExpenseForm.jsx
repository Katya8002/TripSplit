import { useState } from "react";

import { createExpense } from "./expensesApi";
import "./expenses.css";

export default function ExpenseForm({ tripId, members, onCreated }) {
  const [title, setTitle] = useState("");
  const [amount, setAmount] = useState("");
  const [paidBy, setPaidBy] = useState("");
  const [participants, setParticipants] = useState(
    members.map((member) => member.id)
  );
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function toggleParticipant(id) {
    if (participants.includes(id)) {
      setParticipants(participants.filter((member) => member !== id));
    } else {
      setParticipants([...participants, id]);
    }
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    if (participants.length === 0) {
      setError("Оберіть хоча б одного учасника");
      return;
    }

    setLoading(true);

    try {
      const expense = await createExpense(tripId, {
        title: title.trim(),
        amount: amount,
        paid_by: Number(paidBy),
        participants: participants,
      });

      onCreated(expense);
      setTitle("");
      setAmount("");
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
          </div>
        ))}
      </fieldset>

      {error && <p className="expense-error">{error}</p>}

      <button type="submit" disabled={loading}>
        {loading ? "Збереження..." : "Додати витрату"}
      </button>
    </form>
  );
}