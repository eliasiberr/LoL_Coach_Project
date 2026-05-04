import { LayerZeroScope } from "@lol-coach/shared";
import {
  AuthPlaceholder,
  EvidenceList,
  MatchDetailDrawer,
  PrivacyControlList,
  ReviewAction,
  RiotDisclaimer,
  SectionLabel
} from "@lol-coach/ui";

const flow = [
  {
    title: "Import one match",
    body: "Start from a completed ranked ADC game and keep the review post-game only."
  },
  {
    title: "Find one moment",
    body: "Choose the most decisive reviewed moment before broad analysis."
  },
  {
    title: "Publish one card",
    body: "Show a verdict, one improvement, one positive, and cited evidence."
  },
  {
    title: "Carry one habit",
    body: "Track the next-game cue across the next three ranked games."
  }
];

export default function Home() {
  const evidenceItems = [
    {
      label: "timeline_supported",
      description: "Recall, death, objective, and lane event timing."
    },
    {
      label: "limited_data",
      description: "Wave state and spacing wait for replay or uploaded VOD."
    }
  ];
  const privacyControls = [
    {
      label: "Delete reviewed sources",
      status: "available" as const,
      description: "Immediately disables retrieval, citations, sharing, and model context."
    },
    {
      label: "Request report export",
      status: "queued" as const,
      description: "Queues generated Coach Card and report data; download artifacts stay off until later gates."
    },
    {
      label: "Privacy settings",
      status: "available" as const,
      description: "Keeps coaching scoped to post-game reviewed evidence."
    }
  ];
  const selectedMatchFacts = [
    {
      label: "Resolved Riot ID",
      value: "ArcBolt#NA1"
    },
    {
      label: "PUUID status",
      value: "Resolved server-side for this import"
    },
    {
      label: "Queue and role",
      value: "Ranked Solo/Duo · Bottom · Jinx"
    },
    {
      label: "Eligibility filter",
      value: "Ranked ADC candidate"
    },
    {
      label: "Why these details are shown",
      value: "They explain the death_before_objective window at 10:20-11:10."
    }
  ];

  return (
    <div className="shell">
      <header className="topbar">
        <div className="brand" aria-label="AI League of Legends Coach">
          <strong>AI LoL Coach</strong>
          <span>Reviewed Moment + Habit Beta</span>
        </div>
        <div className="nav-note">
          {LayerZeroScope.PostGameOnly} · evidence-backed · ADC first
        </div>
        <AuthPlaceholder className="auth-pill" />
      </header>

      <main className="main">
        <section className="hero" aria-labelledby="page-title">
          <div className="intro">
            <SectionLabel className="eyebrow">Layer 0 scaffold</SectionLabel>
            <h1 id="page-title">One painful match. One Coach Card. One habit.</h1>
            <p>
              The first product surface stays focused on post-game review: import
              a completed ranked ADC match, identify one decisive reviewed
              moment, cite the evidence, and leave the player with a single
              next-game cue.
            </p>

            <div className="flow" aria-label="Reviewed moment loop">
              {flow.map((step) => (
                <div className="flow-item" key={step.title}>
                  <strong>{step.title}</strong>
                  <span>{step.body}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="review-stack" aria-label="Coach Card shell">
            <article
              aria-label="Selected review window"
              className="coach-card"
              data-ui="selected-review-window"
            >
              <div className="moment">
                <div>
                  <SectionLabel className="eyebrow">Selected review window</SectionLabel>
                  <h2>Bot lane tempo break</h2>
                </div>
                <span className="timestamp">18:42</span>
              </div>

              <p className="verdict">
                You stayed for one extra wave after your support reset, turning
                a small lane lead into a dragon setup loss.
              </p>

              <div className="coach-grid">
                <div>
                  <h3>Primary improvement</h3>
                  <p>
                    Recall with your support when the next wave is already
                    secured and your buy changes the next fight.
                  </p>
                </div>
                <div>
                  <h3>Positive behavior</h3>
                  <p className="positive">
                    You protected the slow push before leaving lane, which kept
                    the next review focused on timing rather than wave control.
                  </p>
                </div>
              </div>

              <MatchDetailDrawer
                className="match-detail-drawer"
                facts={selectedMatchFacts}
                summary="Only match facts that explain this selected review window are shown."
                title="Match details for selected window"
              />
            </article>

            <section className="privacy-panel" aria-labelledby="manual-preview-title">
              <div>
                <SectionLabel className="eyebrow">Unverified preview</SectionLabel>
                <h2 id="manual-preview-title">Manual Riot ID lookup preview</h2>
              </div>
              <p className="citation">
                Entering a Riot ID reviews the selected participant only. It does
                not verify account ownership or unlock durable memory, private
                coach chat, paid account history, shareable profiles, or
                VOD-to-account linking.
              </p>
              <ReviewAction className="habit-text">
                Public custom-match history stays hidden unless the relevant
                player opts in under the required model.
              </ReviewAction>
            </section>

            <section className="habit-panel" aria-labelledby="habit-title">
              <h2 id="habit-title">Current Habit</h2>
              <ReviewAction className="habit-text">
                Before contesting dragon, ask: did support reset with me?
              </ReviewAction>
            </section>

            <section className="evidence-panel" aria-labelledby="evidence-title">
              <h2 id="evidence-title">Evidence Drawer</h2>
              <p className="citation">
                Claims remain qualified until source-backed evidence is attached.
              </p>
              <EvidenceList className="evidence-list" items={evidenceItems} />
            </section>

            <section className="privacy-panel" aria-labelledby="privacy-title">
              <div>
                <SectionLabel className="eyebrow">Privacy</SectionLabel>
                <h2 id="privacy-title">Controls</h2>
              </div>
              <PrivacyControlList className="privacy-list" items={privacyControls} />
              <RiotDisclaimer className="riot-disclaimer" />
            </section>
          </div>
        </section>
      </main>
    </div>
  );
}
