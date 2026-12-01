export default function TransferList({ transfers, members }) {
  function getMemberName(id) {
    const member = members.find((m) => m.id === id);
    return member ? member.username : "Невідомий учасник";
  }

  return (
    <section>
      <h3>Необхідні перекази</h3>

      {transfers.length === 0 && (
        <p>Непогашених боргів немає.</p>
      )}

      {transfers.map((transfer) => (
        <div key={`${transfer.from_member}-${transfer.to_member}`}>
          <p>
            {getMemberName(transfer.from_member)}
            {" → "}
            {getMemberName(transfer.to_member)}
          </p>

          <p>
            Сума: {Number(transfer.amount).toFixed(2)}
          </p>
        </div>
      ))}
    </section>
  );
}