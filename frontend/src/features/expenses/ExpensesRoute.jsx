import { useParams } from "react-router-dom";

import ExpensesTab from "./ExpensesTab";
import CalendarExportButton from "./CalendarExportButton";

export default function ExpensesRoute() {
  const { id } = useParams();

  return (
    <div>
      <CalendarExportButton key={id} tripId={id} />
      <ExpensesTab key={id} tripId={id} />
    </div>
  );
}