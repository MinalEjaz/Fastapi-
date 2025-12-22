import ConversationListItem from './ConversationListItem';
import { salesforceTheme } from '../theme/salesforceTheme';

export default function ConversationList({
  conversations,
  selectedId,
  onSelect,
  query,
  onQueryChange,
}) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', backgroundColor: salesforceTheme.background.default }}>
      <div style={{ padding: 12 }}>
        <div style={{ 
          fontWeight: salesforceTheme.typography.fontWeight.bold, 
          marginBottom: 8,
          fontSize: salesforceTheme.typography.fontSize.base,
          color: salesforceTheme.text.primary,
        }}>
          Conversations
        </div>
        <input
          value={query}
          onChange={(e) => onQueryChange(e.target.value)}
          placeholder="Search conversations..."
          style={{
            width: '100%',
            padding: '10px 12px',
            border: `1px solid ${salesforceTheme.border.default}`,
            borderRadius: salesforceTheme.borderRadius.md,
            fontSize: salesforceTheme.typography.fontSize.sm,
            color: salesforceTheme.text.primary,
            backgroundColor: salesforceTheme.background.default,
            fontFamily: salesforceTheme.typography.fontFamily,
          }}
          onFocus={(e) => {
            e.target.style.borderColor = salesforceTheme.primary.main;
            e.target.style.boxShadow = `0 0 0 2px ${salesforceTheme.primary.light}`;
          }}
          onBlur={(e) => {
            e.target.style.borderColor = salesforceTheme.border.default;
            e.target.style.boxShadow = 'none';
          }}
        />
      </div>
      <div style={{ overflow: 'auto', padding: 12, paddingTop: 0 }}>
        {conversations.map((c) => (
          <ConversationListItem
            key={c.id}
            conversation={c}
            isActive={c.id === selectedId}
            onClick={() => onSelect(c.id)}
          />
        ))}
        {conversations.length === 0 && (
          <div style={{ 
            color: salesforceTheme.text.secondary, 
            padding: 12,
            textAlign: 'center',
            fontSize: salesforceTheme.typography.fontSize.sm,
          }}>
            No conversations
          </div>
        )}
      </div>
    </div>
  );
}
