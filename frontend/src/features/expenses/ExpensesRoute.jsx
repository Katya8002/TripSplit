import { useParams } from "react-router-dom";

import ExpensesTab from "./ExpensesTab";

export default function ExpensesRoute() {
  const { id } = useParams();

  return <ExpensesTab key={id} tripId={id} />;
}
