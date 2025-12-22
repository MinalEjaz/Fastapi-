import { NavLink } from 'react-router-dom';
import { useState, useEffect } from 'react';
import { PLATFORMS } from '../mock/data';
import { salesforceTheme } from '../theme/salesforceTheme';

export default function PlatformTabs() {
  const [isMobile, setIsMobile] = useState(window.innerWidth < 768);

  useEffect(() => {
    function handleResize() {
      setIsMobile(window.innerWidth < 768);
    }

    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  return (
    <div 
      style={{ 
        display: 'flex', 
        gap: isMobile ? 6 : 12, 
        borderBottom: `1px solid ${salesforceTheme.border.default}`, 
        paddingBottom: 8,
        overflowX: isMobile ? 'auto' : 'visible',
        WebkitOverflowScrolling: 'touch',
      }}
    >
      {PLATFORMS.map((p) => (
        <NavLink
          key={p.key}
          to={`/inbox/${p.key}`}
          style={({ isActive }) => ({
            padding: isMobile ? '8px 12px' : '10px 16px',
            borderRadius: salesforceTheme.borderRadius.md,
            textDecoration: 'none',
            color: isActive ? salesforceTheme.primary.contrast : salesforceTheme.text.secondary,
            background: isActive ? salesforceTheme.primary.main : 'transparent',
            fontSize: isMobile ? 13 : 14,
            fontWeight: isActive ? salesforceTheme.typography.fontWeight.semibold : salesforceTheme.typography.fontWeight.normal,
            whiteSpace: 'nowrap',
            flexShrink: 0,
            transition: 'all 0.2s',
            border: isActive ? 'none' : `1px solid transparent`,
          })}
          onMouseEnter={(e) => {
            if (!e.target.classList.contains('active')) {
              e.target.style.backgroundColor = salesforceTheme.background.hover;
            }
          }}
          onMouseLeave={(e) => {
            if (!e.target.classList.contains('active')) {
              e.target.style.backgroundColor = 'transparent';
            }
          }}
        >
          {p.label}
        </NavLink>
      ))}
    </div>
  );
}
