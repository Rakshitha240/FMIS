export default function EmptyState({ title, message, action }) {
  return (
    <div className="empty-state">
      <span aria-hidden="true">🌾</span>
      <h3>{title}</h3>
      {message && <p>{message}</p>}
      {action}
    </div>
  );
}
