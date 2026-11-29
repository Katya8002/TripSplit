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
    <div>
      <h3>Загальні витрати: {(total / 100).toFixed(2)}</h3>

      <h3>Список витрат</h3>

      {expenses.length === 0 && <p>Витрат поки немає.</p>}

      {expenses.map((expense) => (
        <div key={expense.id}>
          <h4>{expense.title}</h4>

          <p>Сума: {expense.amount}</p>

          <p>Оплатив(-ла): {getMemberName(expense.paid_by)}</p>

          <p>Частки учасників:</p>

          <ul>
            {expense.shares.map((share) => (
              <li key={share.id}>
                {getMemberName(share.member)}: {share.amount}
              </li>
            ))}
          </ul>

          <hr />
        </div>
      ))}
    </div>
  );
}