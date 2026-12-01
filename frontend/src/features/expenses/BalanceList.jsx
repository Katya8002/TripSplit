export default function BalanceList({ balances }) {
  return (
    <section>
      <h3>Баланси учасників</h3>

      {balances.length === 0 && (
        <p>Баланси поки відсутні.</p>
      )}

      {balances.map((member) => {
        const balance = Number(member.balance);

        return (
          <div key={member.member}>
            <h4>{member.username}</h4>

            <p>Оплачено: {Number(member.paid).toFixed(2)}</p>

            <p>Частка витрат: {Number(member.share).toFixed(2)}</p>

            <p>
              Баланс:{" "}
              <strong
                style={{
                  color: balance > 0
                    ? "green"
                    : balance < 0
                      ? "crimson"
                      : "var(--muted)",
                }}
              >
                {balance > 0 ? "+" : ""}
                {balance.toFixed(2)}
              </strong>
            </p>
          </div>
        );
      })}
    </section>
  );
}