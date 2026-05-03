import type { ReactNode } from "react";

export function SectionLabel({ children }: { children: ReactNode }) {
  return <span data-ui="section-label">{children}</span>;
}
