import type { ReactNode } from "react";

export const layerZeroUiPrimitiveNames = [
  "auth_placeholder",
  "review_action",
  "coach_card",
  "current_habit",
  "evidence_drawer",
  "settings_privacy",
  "riot_disclaimer"
] as const;

export type LayerZeroUiPrimitiveName = (typeof layerZeroUiPrimitiveNames)[number];

export type AuthPlaceholderStatus = "signed_out" | "checking";

export function SectionLabel({
  children,
  className
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <span className={className} data-ui="section-label">
      {children}
    </span>
  );
}

export function AuthPlaceholder({
  status = "signed_out",
  className
}: {
  status?: AuthPlaceholderStatus;
  className?: string;
}) {
  return (
    <div
      aria-label="Authentication status"
      className={className}
      data-auth-placeholder
      data-status={status}
      data-ui="auth-placeholder"
    >
      <span>Private beta account</span>
      <strong>{status === "checking" ? "Checking access" : "Signed out"}</strong>
    </div>
  );
}

export function ReviewAction({
  children,
  className
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <div className={className} data-ui="review-action">
      {children}
    </div>
  );
}

export function LayerZeroPanel({
  primitive,
  title,
  children,
  className
}: {
  primitive: LayerZeroUiPrimitiveName;
  title: string;
  children: ReactNode;
  className?: string;
}) {
  return (
    <section aria-label={title} className={className} data-ui={primitive}>
      {children}
    </section>
  );
}

export type EvidenceListItem = {
  label: string;
  description: ReactNode;
  clipTimestamp?: string;
  alignmentCopy?: ReactNode;
  limitationCopy?: ReactNode;
  privacyControls?: readonly {
    label: string;
    status: "active" | "available" | "disabled";
    description: ReactNode;
  }[];
  visibility?: "private" | "shared_redacted" | "shared_unredacted";
};

export type MatchDetailDrawerFact = {
  label: string;
  value: ReactNode;
};

export function MatchDetailDrawer({
  title,
  summary,
  facts,
  className
}: {
  title: string;
  summary: string;
  facts: MatchDetailDrawerFact[];
  className?: string;
}) {
  return (
    <details
      aria-label="Supporting match detail drawer"
      className={className}
      data-ui="match-detail-drawer"
      open
    >
      <summary>{title}</summary>
      <p>{summary}</p>
      <dl>
        {facts.map((fact) => (
          <div key={fact.label}>
            <dt>{fact.label}</dt>
            <dd>{fact.value}</dd>
          </div>
        ))}
      </dl>
    </details>
  );
}

export function EvidenceList({
  items,
  className
}: {
  items: EvidenceListItem[];
  className?: string;
}) {
  return (
    <ul className={className} data-ui="evidence-drawer">
      {items.map((item) => (
        <li
          data-clip-timestamp={item.clipTimestamp}
          data-support-label={item.label}
          data-ui="evidence-drawer-item"
          data-visibility={item.visibility ?? "private"}
          key={item.label}
        >
          <span className="label">{item.label}</span>
          <span>{item.description}</span>
          {item.clipTimestamp ? (
            <span className="evidence-detail" data-ui="evidence-clip-timestamp">
              Clip timestamp: {item.clipTimestamp}
            </span>
          ) : null}
          {item.alignmentCopy ? (
            <span className="evidence-detail" data-ui="evidence-alignment-copy">
              {item.alignmentCopy}
            </span>
          ) : null}
          {item.limitationCopy ? (
            <span className="evidence-detail" data-ui="evidence-limitation-copy">
              {item.limitationCopy}
            </span>
          ) : null}
          {item.privacyControls ? (
            <ul className="evidence-privacy-controls" data-ui="evidence-private-controls">
              {item.privacyControls.map((control) => (
                <li data-status={control.status} key={control.label}>
                  <strong>{control.label}</strong>
                  <span>{control.description}</span>
                </li>
              ))}
            </ul>
          ) : null}
        </li>
      ))}
    </ul>
  );
}

export type PrivacyControlItem = {
  label: string;
  status: "available" | "queued" | "later_layer";
  description: ReactNode;
};

export function PrivacyControlList({
  items,
  className
}: {
  items: PrivacyControlItem[];
  className?: string;
}) {
  return (
    <ul className={className} data-ui="settings-privacy">
      {items.map((item) => (
        <li key={item.label} data-status={item.status}>
          <strong>{item.label}</strong>
          <span>{item.description}</span>
        </li>
      ))}
    </ul>
  );
}

export function RiotDisclaimer({ className }: { className?: string }) {
  return (
    <p
      aria-label="Riot legal disclaimer"
      className={className}
      data-ui="riot-disclaimer"
    >
      AI LoL Coach is not endorsed by Riot Games and does not reflect Riot
      Games or anyone officially involved in League of Legends.
    </p>
  );
}
