import "./expenses.css";

export default function ExpenseList({ expenses, members }) {
  function getMemberName(id) {
    const member = members.find((m) => m.id === id);
    return member ? member.username : "Невідомий учасник";
  }

  const total = expenses.reduce(
    (sum, expense) => sum + Math.round(Number(expense.amount) * 100),
    0
  );

  return (
    <section className="expenses-section">
      <div className="expense-summary">
        <p>Загальні витрати поїздки</p>

        <h2>{(total / 100).toFixed(2)}</h2>

        <span>
          Учасників: {members.length} · Витрат: {expenses.length}
        </span>
      </div>

      <h3>Список витрат</h3>

      {expenses.length === 0 && <p>Витрат поки немає.</p>}

      <div className="expense-list">
        {expenses.map((expense) => (
          <div className="expense-card" key={expense.id}>
            <div className="expense-card-header">
              <h4>{expense.title}</h4>

              <strong>
                {Number(expense.amount).toFixed(2)}
              </strong>
            </div>

            <p className="expense-payer">
              Оплатив(-ла): {getMemberName(expense.paid_by)}
            </p>

            <p>Частки учасників:</p>

            <div className="expense-shares">
              {expense.shares.map((share) => (
                <div className="expense-share" key={share.id}>
                  <span>{getMemberName(share.member)}</span>

                  <strong>
                    {Number(share.amount).toFixed(2)}
                  </strong>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}