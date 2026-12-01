import "./expenses.css";

export default function BalanceList({ balances }) {
  return (
    <section className="expenses-section">
      <h3>Баланси учасників</h3>

      {balances.length === 0 && (
        <p>Баланси поки відсутні.</p>
      )}

      <div className="balance-grid">
        {balances.map((member) => {
          const balance = Number(member.balance);

          let balanceClass = "balance-zero";

          if (balance > 0) {
            balanceClass = "balance-positive";
          } else if (balance < 0) {
            balanceClass = "balance-negative";
          }

          return (
            <div className="balance-card" key={member.member}>
              <div className="balance-header">
                <div className="balance-avatar">
                  {member.username.charAt(0).toUpperCase()}
                </div>

                <h4>{member.username}</h4>
              </div>

              <div className="balance-row">
                <span>Оплачено</span>
                <strong>{Number(member.paid).toFixed(2)}</strong>
              </div>

              <div className="balance-row">
                <span>Частка витрат</span>
                <strong>{Number(member.share).toFixed(2)}</strong>
              </div>

              <div className="balance-row balance-total">
                <span>Баланс</span>

                <strong className={balanceClass}>
                  {balance > 0 ? "+" : ""}
                  {balance.toFixed(2)}
                </strong>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}