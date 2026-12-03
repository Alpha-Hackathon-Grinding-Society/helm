/**
 * Helm's mark: the verdict gauge in miniature. A filled position, and the part of the
 * model's number the contract cut, hatched in amber.
 */
export function HelmMark() {
  return (
    <svg className="wordmark-mark" viewBox="0 0 22 22" aria-hidden="true" focusable="false">
      <defs>
        <pattern id="helm-cut" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
          <rect width="1.2" height="3" fill="#e5a443" />
        </pattern>
      </defs>
      <rect x="0.75" y="0.75" width="20.5" height="20.5" rx="6" fill="#231c18" stroke="rgba(246,243,236,0.2)" strokeWidth="1.5" />
      <rect x="5" y="8" width="7" height="6" rx="1.5" fill="#f6f3ec" />
      <rect x="12.5" y="8" width="4.5" height="6" rx="1" fill="url(#helm-cut)" />
    </svg>
  );
}
