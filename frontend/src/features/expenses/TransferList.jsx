import "./expenses.css";

export default function TransferList({
  transfers,
  members,
  currentMemberId,
  onSettle,
  disabled,
}) {
  function getMemberName(id) {
    const member = members.find((m) => m.id === id);
    return member ? member.username : "Невідомий учасник";
  }

  return (
    <section className="expenses-section">
      <h3>Необхідні перекази</h3>

      {transfers.length === 0 && (
        <p>Непогашених боргів немає.</p>
      )}

      <div className="transfer-list">
        {transfers.map((transfer) => (
          <div
            className="transfer-card"
            key={`${transfer.from_member}-${transfer.to_member}`}
          >
            <div>
              <p className="transfer-names">
                {getMemberName(transfer.from_member)}
                <span className="transfer-arrow">→</span>
                {getMemberName(transfer.to_member)}
              </p>

              <p className="transfer-amount">
                {Number(transfer.amount).toFixed(2)}
              </p>
            </div>

            {transfer.from_member === currentMemberId ? (
              <button
                type="button"
                disabled={disabled}
                onClick={() => onSettle(transfer)}
              >
                Позначити як сплачено
              </button>
            ) : (
              <span className="transfer-status">
                Очікує погашення
              </span>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}