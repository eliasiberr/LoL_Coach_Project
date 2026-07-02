import type {
  ReviewContextNoteView,
  ReviewLookupResult,
  ReviewMatchSummary,
  ReviewPlatformRoute,
  ReviewReportView,
  ReviewRoleKey,
  ReviewSectionSupport
} from "./coach-api";

export const fixturePuuid = "fixture-puuid-role-test-0001";

export const fixtureMatchIdsByRole = {
  top: "NA1_FIXTURE_TOP_0001",
  jungle: "NA1_FIXTURE_JUNGLE_0002",
  mid: "NA1_FIXTURE_MID_0003",
  adc: "NA1_FIXTURE_ADC_0004",
  support: "NA1_FIXTURE_SUPPORT_0005"
} as const;

export const fixtureBlockedMatchId = "NA1_FIXTURE_BLOCKED_0006";

const fixtureRankVisibleLimit =
  "Rank context comes from a test fixture, not a verified Riot ranked tier.";

const fixtureTimelineVisibleLimit =
  "Timeline evidence shows event timing; wave state, spacing, target selection, and camera behavior stay unclaimed without matching visual evidence.";

const knowledgeSectionVisibleLimit =
  "This section is general role/rank guidance (knowledge_based); it is not an " +
  "observed fact from this match's reviewed evidence.";

const evidenceTiedSectionKeys = [
  "reviewed_moment",
  "coach_verdict",
  "what_happened",
  "why_it_mattered",
  "better_play",
  "primary_improvement",
  "positive_behavior",
  "next_game_habit"
] as const;

const knowledgeSectionKeys = [
  "matchup_guidance",
  "build_guidance",
  "phase_guidance",
  "knowledge_based_notes"
] as const;

type FixtureRoleSeed = {
  role: ReviewRoleKey;
  matchId: string;
  champion: string;
  win: boolean;
  durationSec: number;
  playedAt: string;
  rankBand: string;
  rankTier: string;
  coachingDepth: string;
  roleTaxonomyKey: string;
  habitPatternKey: string;
  windowType: string;
  startMs: number;
  endMs: number;
  selectionReason: string;
  reviewedMoment: string;
  verdict: string;
  habitText: string;
  habitCue: string;
  improvementText: string;
  positiveText: string;
  whatHappened: string;
  macroReasoning: string;
  microReasoning: string;
  betterPlay: string;
  matchupGuidance: string;
  buildGuidance: string;
  earlyGame: string;
  midGame: string;
  lateGame: string;
  knowledgeBasedNotes: string[];
  known: string[];
  inferred: string[];
  unknown: string[];
  contextNotes: ReviewContextNoteView[];
};

const fixtureRoleSeeds: readonly FixtureRoleSeed[] = [
  {
    role: "top",
    matchId: fixtureMatchIdsByRole.top,
    champion: "Malphite",
    win: true,
    durationSec: 1815,
    playedAt: "2026-06-24T19:12:00.000Z",
    rankBand: "iron_bronze_silver",
    rankTier: "silver",
    coachingDepth: "single_fundamental_plain_language",
    roleTaxonomyKey: "top_side_lane_pressure_objective_timing",
    habitPatternKey: "top_reset_or_hover_before_objective",
    windowType: "reset",
    startMs: 850000,
    endMs: 895000,
    selectionReason:
      "The recall at 14:10 was the last safe reset before the second Rift Herald spawn, and the Teleport decision inside it shaped the next two minutes.",
    reviewedMoment: "Top-lane reset at 14:10 without a Teleport plan before Herald.",
    verdict:
      "You recalled at a good time after shoving the top wave, but you walked back to lane with Teleport unused, so the wave died and the Herald trade started while you were still on the side path.",
    habitText:
      "For the next 3 ranked games as top, before every recall after 14:00, decide first: walk back to lane, or hold Teleport for the objective side.",
    habitCue: "You just pressed B after shoving the top wave and an objective spawns within a minute.",
    improvementText:
      "Pick the Teleport plan before the recall finishes, not after the wave has already crashed into your tower.",
    positiveText:
      "You matched the enemy top laner's recall instead of staying in a losing freeze, which kept the lane even on timing.",
    whatHappened:
      "Timeline events show a top wave shove, a recall at 14:10, a walk back toward lane, and a Herald fight that started at 14:41 with your Teleport still available.",
    macroReasoning:
      "Herald windows decide early top-side map pressure. Walking instead of holding Teleport meant the team played the Herald trade a member down while your wave still died.",
    microReasoning:
      "The recall itself was well timed against the enemy reset; the cost came from the route choice afterward, which the event timing supports without needing wave-state video.",
    betterPlay:
      "Finish the reset, hover the Herald side of the lane, and keep Teleport for the play or for catching the returning wave, whichever the timer demands.",
    matchupGuidance:
      "Into short-trade bullies at this band, tanks like Malphite usually want to trade only when the wave protects them and to save sums for objective timers rather than lane duels.",
    buildGuidance:
      "Armor-first component timing matters more than a fast full item in this band; a Bramble or cloth-armor buy before a hard AD matchup smooths the exact reset window reviewed here.",
    earlyGame: "Play for safe wave states and even recalls; one clean reset beats two greedy trades.",
    midGame: "Hold Teleport for objective spawns and side-wave catches instead of returning to a static lane.",
    lateGame: "Front-line only when your team is in position, and track which sums are still owed before starting fights.",
    knowledgeBasedNotes: [
      "One-item tanks turn objective fights with crowd control, not with side-lane damage.",
      "A held Teleport is map pressure even when it is never cast."
    ],
    known: [
      "Recall timing at 14:10 and the Herald fight start at 14:41 come from timeline events.",
      "Teleport stayed unused through the reviewed window."
    ],
    inferred: [
      "The wave likely crashed before you returned, based on lane event timing gaps."
    ],
    unknown: [
      "Exact wave state and trading stance are unclaimed without replay or VOD evidence.",
      "Camera attention on the Herald timer requires player-POV evidence."
    ],
    contextNotes: [
      {
        noteType: "build",
        title: "Armor component timing",
        summary:
          "General guidance: the reviewed reset was a natural armor-component buy window in this matchup class.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Actual shop decisions beyond item events are not claimed."]
      },
      {
        noteType: "matchup",
        title: "Short-trade lane pattern",
        summary:
          "General guidance: against short-trade top laners, resets that end with a held Teleport preserve both lane and objective presence.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Enemy intent is not claimed from timeline data."]
      }
    ]
  },
  {
    role: "jungle",
    matchId: fixtureMatchIdsByRole.jungle,
    champion: "Vi",
    win: false,
    durationSec: 1968,
    playedAt: "2026-06-25T20:41:00.000Z",
    rankBand: "gold_platinum_emerald",
    rankTier: "gold",
    coachingDepth: "moderate_role_pattern_specificity",
    roleTaxonomyKey: "jungle_objective_crossmap_farm_tradeoff",
    habitPatternKey: "jungle_reset_before_spawn_timer",
    windowType: "objective_setup",
    startMs: 1170000,
    endMs: 1215000,
    selectionReason:
      "The dragon spawn at 20:00 was the highest-swing objective window of the game, and the pathing decision at 19:30 decided whether smite pressure existed for it.",
    reviewedMoment: "Jungle pathing into the 20:00 dragon spawn, starting raptors at 19:30.",
    verdict:
      "You started raptors as the dragon timer passed 45 seconds, so the clear finished after the fight had begun and the drake trade happened without your smite or your engage range in it.",
    habitText:
      "For the next 3 ranked games as jungle, 60 seconds before dragon or Herald spawns, ask: is this camp worth arriving late to the objective?",
    habitCue: "The objective timer crosses 60 seconds and you are about to start a new camp.",
    improvementText:
      "Path toward the spawning objective one camp earlier and bank the last camp for after the setup resolves.",
    positiveText:
      "Your first clear tracked the enemy jungler's topside start and farmed the mirrored side safely, which the kill and camp timing supports.",
    whatHappened:
      "Timeline events show a raptor camp start at 19:30, the dragon fight beginning near 19:52, and your first damage contribution arriving after the objective was secured by the enemy team.",
    macroReasoning:
      "Objective trades at this band are decided by who arrives with tempo. Losing the drake without a contest also conceded river vision and the next two waves of mid pressure.",
    microReasoning:
      "Vi's engage needs to start from fog with cooldowns ready; arriving as the fight ends removed both, which event ordering shows without needing positioning video.",
    betterPlay:
      "Clear raptors before 19:00 or skip them entirely, hold the river entrance from 19:20, and let the enemy jungler face-check into your team instead.",
    matchupGuidance:
      "Against faster-clearing junglers, Vi generally wants to trade the third camp for early river presence rather than racing full clears she cannot win.",
    buildGuidance:
      "General guidance for this pattern: completing the first item before the second dragon matters less than reaching level 6 with smite advantage for it.",
    earlyGame: "Mirror or cross-map the enemy start, and concede camps rather than tempo when the tracking is unclear.",
    midGame: "Convert camp income into objective setups: arrive 45-60 seconds early, hold entrances, and let smite pressure decide the trade.",
    lateGame: "Play engage-first only when your team can follow within one second; otherwise hold the flank and track the enemy smite.",
    knowledgeBasedNotes: [
      "A jungler who arrives 30 seconds early with vision beats one who arrives 5 seconds late with full camps.",
      "Objective tempo compounds: each secured dragon makes the next setup cheaper."
    ],
    known: [
      "Raptor start at 19:30 and the dragon fight timing come from timeline events.",
      "Your first fight contribution landed after the objective was taken."
    ],
    inferred: [
      "The enemy jungler likely reached river before 19:45, based on ward and combat event ordering."
    ],
    unknown: [
      "Exact positioning, smite timing intent, and vision lines are unclaimed without replay or VOD evidence.",
      "Voice or ping coordination is not visible in timeline data."
    ],
    contextNotes: [
      {
        noteType: "matchup",
        title: "Clear-speed tempo gap",
        summary:
          "General guidance: into faster clears, plan objective arrivals around being early rather than matching farm.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Enemy pathing intent is not claimed from timeline data."]
      },
      {
        noteType: "build",
        title: "Level 6 before second drake",
        summary:
          "General guidance: engage junglers value the ultimate spike over finishing a component when an objective spawns inside the same minute.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Actual gold state beyond item events is not claimed."]
      }
    ]
  },
  {
    role: "mid",
    matchId: fixtureMatchIdsByRole.mid,
    champion: "Ahri",
    win: true,
    durationSec: 2104,
    playedAt: "2026-06-27T17:03:00.000Z",
    rankBand: "diamond_master",
    rankTier: "diamond",
    coachingDepth: "high_precision_tempo_information_execution",
    roleTaxonomyKey: "mid_river_objective_jungle_entrance_skirmish",
    habitPatternKey: "mid_reset_before_objective_timer",
    windowType: "gold_swing",
    startMs: 1325000,
    endMs: 1370000,
    selectionReason:
      "The roam at 22:05 was the largest tempo swing of the mid game: the wave crash created a real window, but the timing inside it decided the bot skirmish.",
    reviewedMoment: "Mid-priority roam at 22:05 that left after the window had started closing.",
    verdict:
      "You built mid priority with a clean crash, but the roam left a full wave cycle after the window opened, so the enemy mid's cooldowns and the bot wave state had both recovered and the skirmish started even instead of ahead.",
    habitText:
      "For the next 3 ranked games as mid, before roaming off a shoved wave, check: does the enemy mid still owe cooldowns, or has the roam already gone stale?",
    habitCue: "Your wave crashes and you are deciding whether to move river-side.",
    improvementText:
      "Leave on the first crash while the enemy mid is still answering the wave, or stay and convert priority into river vision instead of a late roam.",
    positiveText:
      "You crashed the wave before leaving lane, protecting your CS ledger while creating the roam window in the first place.",
    whatHappened:
      "Timeline events show a mid wave crash at 21:48, a river move at 22:05, and a bot-side skirmish beginning at 22:19 that traded one for one instead of producing an advantage.",
    macroReasoning:
      "Mid roams convert lane priority into map tempo only while the enemy mid is pinned. A stale roam trades your priority for an even fight and gifts the next mid wave.",
    microReasoning:
      "Event ordering shows the enemy mid's answer to the crash resolved before your river move began, which is exactly when charm-first engages stop being clean.",
    betterPlay:
      "Commit to the roam within the first seconds of the crash, or hold lane, take the entrance ward, and play for the next crash with jungler timing instead.",
    matchupGuidance:
      "Into control mages at this depth, Ahri's roam windows live and die on the first wave crash; the second crash is usually answered by a recall-timed rotation.",
    buildGuidance:
      "General guidance: at this band, holding a completed component for the roam-heavy midgame beats delaying a base to force a full item.",
    earlyGame: "Trade priority for entrance vision and jungler tempo, not for solo-kill attempts against stable matchups.",
    midGame: "Treat every crash as a decision point with a shot clock; a roam that leaves late is worse than no roam.",
    lateGame: "Hold charm for the pick phase and let the wave state, not the minimap emotion, choose your side of the map.",
    knowledgeBasedNotes: [
      "A roam's value decays by the second after the wave crashes.",
      "Priority spent on vision is never wasted; priority spent on stale roams usually is."
    ],
    known: [
      "The crash at 21:48, the move at 22:05, and the skirmish at 22:19 come from timeline events.",
      "The skirmish traded evenly by kill and objective events."
    ],
    inferred: [
      "The enemy mid likely matched your roam through the recall timer, based on movement-adjacent event gaps."
    ],
    unknown: [
      "Exact spacing in the skirmish and target selection are unclaimed without replay or VOD evidence.",
      "Cooldown states are inferred from event usage, not observed directly."
    ],
    contextNotes: [
      {
        noteType: "rune",
        title: "Roam-timer thinking",
        summary:
          "General guidance: tempo runes reward the first-crash roam pattern this review focuses on; their value collapses on stale roams.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Actual rune interactions beyond loadout data are not claimed."]
      },
      {
        noteType: "matchup",
        title: "Control-mage answer patterns",
        summary:
          "General guidance: control mages answer the first crash slowly and the second crash quickly; plan roams on the first.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Enemy intent is not claimed from timeline data."]
      }
    ]
  },
  {
    role: "adc",
    matchId: fixtureMatchIdsByRole.adc,
    champion: "Jinx",
    win: false,
    durationSec: 2287,
    playedAt: "2026-06-29T21:55:00.000Z",
    rankBand: "grandmaster_challenger",
    rankTier: "grandmaster",
    coachingDepth: "intricate_evidence_backed_decision_tree",
    roleTaxonomyKey: "adc_farm_retention_cs_reset_item_spike",
    habitPatternKey: "adc_reset_before_objective",
    windowType: "teamfight",
    startMs: 1720000,
    endMs: 1765000,
    selectionReason:
      "The Baron-flank fight at 28:40 was the game-deciding fight, and the entry angle after a full reset decided whether your item spike ever got to act.",
    reviewedMoment: "Teamfight entry at 28:40 from the same angle as the frontline after a full reset.",
    verdict:
      "You entered the Baron-flank fight stacked on your frontline's angle after a clean reset, so the first enemy engage reached you before your first attack, and the fight ended with your item spike effectively unused.",
    habitText:
      "For the next 3 ranked games as ADC, before each fight that follows a reset, pick your spacing anchor: which ally do I kite behind when the first engage starts?",
    habitCue: "The fight is about to start and you have just arrived from a reset.",
    improvementText:
      "Split your entry angle from the frontline by one skirmish width, and let the first engage land on the anchor, not on you.",
    positiveText:
      "You converted the pre-fight reset into a full item spike and arrived before the fight started, which purchase and movement events support.",
    whatHappened:
      "Timeline events show a reset completing at 28:12, arrival at the Baron flank at 28:40, the enemy engage landing at 28:47, and your death within the opening two seconds of the fight.",
    macroReasoning:
      "At this level, fights after resets are decided by who spends their spike; dying to the opening engage converts your gold lead into zero fight equity and hands Baron over.",
    microReasoning:
      "The event ordering shows no attack events from you between arrival and death, consistent with sharing the engage lane with your frontline rather than an off-angle.",
    betterPlay:
      "Arrive on the off-angle behind your anchor, hold range until the first engage commits, then step forward into the disengage window where the spike actually deals its damage.",
    matchupGuidance:
      "Against hard-engage compositions, hyper-carries generally want the second row of the fight: present enough to threaten, far enough that the first lockdown has a better target.",
    buildGuidance:
      "General guidance: at this spike pattern, a defensive component after the third item usually buys more fight uptime than the next damage component.",
    earlyGame: "Protect the CS ledger through safe trades; reset on your own timer, not the lane's emotion.",
    midGame: "Pair every reset with a spacing plan for the next objective fight, not just an item plan.",
    lateGame: "Choose the anchor before the fight, keep the off-angle, and treat the first engage as something to survive, not to race.",
    knowledgeBasedNotes: [
      "An unused item spike is the most expensive mistake in late-game fights.",
      "Spacing is a decision made before the fight, not a reaction inside it."
    ],
    known: [
      "The reset completion, arrival, engage, and death timings come from timeline events.",
      "No attack events from you were recorded between arrival and death."
    ],
    inferred: [
      "Your entry likely shared the frontline's lane, based on shared position-adjacent event clusters."
    ],
    unknown: [
      "Exact spacing distances and target selection are unclaimed without replay or VOD evidence.",
      "Camera and cursor behavior require player-POV evidence."
    ],
    contextNotes: [
      {
        noteType: "build",
        title: "Third-item defensive component",
        summary:
          "General guidance: hyper-carry patterns at this band often trade the fourth damage component for survivability that protects the whole spike.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Actual shop alternatives beyond item events are not claimed."]
      },
      {
        noteType: "matchup",
        title: "Hard-engage fight rows",
        summary:
          "General guidance: into hard engage, the carry's row in the fight matters more than total damage dealt in a vacuum.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Enemy engage intent is not claimed from timeline data."]
      }
    ]
  },
  {
    role: "support",
    matchId: fixtureMatchIdsByRole.support,
    champion: "Thresh",
    win: true,
    durationSec: 1893,
    playedAt: "2026-07-01T18:37:00.000Z",
    rankBand: "gold_platinum_emerald",
    rankTier: "emerald",
    coachingDepth: "moderate_role_pattern_specificity",
    roleTaxonomyKey: "support_vision_denial_objective_ward_timing",
    habitPatternKey: "support_setup_vision_before_objective",
    windowType: "objective_setup",
    startMs: 1100000,
    endMs: 1145000,
    selectionReason:
      "The dragon setup at 18:42 was the reviewed game's clearest support tempo window, and first-ward timing decided whether the entry was planned or improvised.",
    reviewedMoment: "Support dragon setup at 18:42 with river vision placed after setup had begun.",
    verdict:
      "You left base in sync with your ADC, but the first river ward went down after dragon setup had already started, so the entry vision line came from a face-check instead of a plan.",
    habitText:
      "For the next 3 ranked games as support, 45 seconds before dragon, ask: is my first safe river ward line already placed?",
    habitCue: "The dragon timer crosses 45 seconds and your lane wave is safe.",
    improvementText:
      "Move first, place the safe river ward line, then decide whether to hover mid or regroup for the objective.",
    positiveText:
      "You synced your roam timing with the wave state, so your ADC never lost lane position while you moved, which lane event timing supports.",
    whatHappened:
      "Timeline events show a coordinated base exit at 18:20, dragon setup beginning near 18:35, and your first river ward placed at 18:49 from inside contested fog.",
    macroReasoning:
      "Support vision decides whether objective setups are proactive or reactive; a late first ward turns the whole team's approach into a coin-flip river entry.",
    microReasoning:
      "Ward and position event ordering shows the vision line went down after enemy presence was already possible, which is the definition of a face-check rather than a setup.",
    betterPlay:
      "Place the safe outer river ward before the 45-second mark, then trade forward vision only with a teammate covering the path.",
    matchupGuidance:
      "Against hook supports, vision lines generally want to be placed from the safe side first; trading face-checks into fog is their best-case scenario.",
    buildGuidance:
      "General guidance: at this band, holding a control ward in the slot for every objective spawn matters more than any single item timing.",
    earlyGame: "Win the lane's vision game before trying to win its all-ins; a tracked jungler is worth more than a poke lead.",
    midGame: "Own the 45-second pre-objective window: safe line first, deep line only with cover, then position for the entry.",
    lateGame: "Sweep and re-ward on the same path your team intends to take, and save the lantern-class tools for the first engage, not the last.",
    knowledgeBasedNotes: [
      "A ward placed 30 seconds early is a plan; the same ward placed 10 seconds late is a coin flip.",
      "Support roams are wave-state decisions before they are map decisions."
    ],
    known: [
      "The base exit, setup start, and ward placement timings come from timeline events.",
      "Your ADC held lane position through the roam window."
    ],
    inferred: [
      "The river entry was likely contested when the ward was placed, based on nearby combat events."
    ],
    unknown: [
      "Exact ward line choice quality and enemy vision state are unclaimed without replay or VOD evidence.",
      "Screen attention on the dragon timer requires player-POV evidence."
    ],
    contextNotes: [
      {
        noteType: "matchup",
        title: "Hook-support fog discipline",
        summary:
          "General guidance: into hook supports, the safe-side ward line is the setup; fog trades are their win condition.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Enemy intent is not claimed from timeline data."]
      },
      {
        noteType: "build",
        title: "Control-ward slot habit",
        summary:
          "General guidance: keeping a control ward available for each objective spawn supports the exact ward-timing habit reviewed here.",
        supportLabel: "knowledge_based",
        known: [],
        inferred: [],
        unknown: ["Actual shop decisions beyond item events are not claimed."]
      }
    ]
  }
];

function fixtureMatchSummary(seed: FixtureRoleSeed): ReviewMatchSummary {
  return {
    riotMatchId: seed.matchId,
    champion: seed.champion,
    role: seed.role,
    win: seed.win,
    durationSec: seed.durationSec,
    playedAt: seed.playedAt,
    queueId: 420
  };
}

function fixtureSectionSupport(): Record<string, ReviewSectionSupport> {
  const support: Record<string, ReviewSectionSupport> = {};
  for (const sectionKey of evidenceTiedSectionKeys) {
    support[sectionKey] = {
      supportLabel: "timeline_supported",
      visibleLimits: [fixtureTimelineVisibleLimit]
    };
  }
  for (const sectionKey of knowledgeSectionKeys) {
    support[sectionKey] = {
      supportLabel: "knowledge_based",
      visibleLimits: [knowledgeSectionVisibleLimit]
    };
  }
  return support;
}

function buildFixtureReport(
  seed: FixtureRoleSeed,
  platform: ReviewPlatformRoute
): ReviewReportView {
  const visibleLimits = [fixtureRankVisibleLimit, fixtureTimelineVisibleLimit];
  const improvementEvidenceRefIds = [
    `evref-${seed.role}-window-timing-1`,
    `evref-${seed.role}-window-timing-2`
  ];
  const positiveEvidenceRefIds = [`evref-${seed.role}-positive-1`];

  return {
    mode: "fixture",
    status: "coach_card_published",
    coachCardPublished: true,
    modelSynthesisStatus: "model_synthesized",
    modelSynthesisFallbackReason: null,
    qualityChecks: [],
    retryActions: [],
    match: fixtureMatchSummary(seed),
    puuid: fixturePuuid,
    platform,
    report: {
      role: seed.role,
      rankBand: seed.rankBand,
      rankTier: seed.rankTier,
      rankContextSource: "test_fixture",
      coachingDepth: seed.coachingDepth,
      roleTaxonomyKey: seed.roleTaxonomyKey,
      habitPatternKey: seed.habitPatternKey,
      visibleLimits,
      reviewWindow: {
        windowType: seed.windowType,
        startMs: seed.startMs,
        endMs: seed.endMs,
        selectionReason: seed.selectionReason,
        supportLabel: "timeline_supported"
      },
      coachVerdict: seed.verdict,
      primaryImprovement: {
        text: seed.improvementText,
        supportLabel: "timeline_supported",
        confidence: 0.74,
        evidenceRefIds: improvementEvidenceRefIds
      },
      positiveBehavior: {
        text: seed.positiveText,
        supportLabel: "timeline_supported",
        confidence: 0.68,
        evidenceRefIds: positiveEvidenceRefIds
      },
      habit: {
        habitText: seed.habitText,
        cue: seed.habitCue,
        attemptWindowCount: 3,
        role: seed.role,
        rankBand: seed.rankBand
      },
      known: seed.known,
      inferred: seed.inferred,
      unknown: seed.unknown,
      dataReceipt: {
        evidenceUsed: [...improvementEvidenceRefIds, ...positiveEvidenceRefIds],
        evidenceMissing: ["uploaded_player_pov_vod", "replay_world_vod"],
        limitations: seed.unknown,
        visibleLimits,
        rankContextSource: "test_fixture"
      },
      contextNotes: seed.contextNotes,
      modelSynthesis: {
        promptVersion: "coach-card-synthesis-prompt-v2",
        providerKind: "test_fixture",
        sections: {
          reviewedMoment: seed.reviewedMoment,
          coachVerdict: seed.verdict,
          whatHappened: seed.whatHappened,
          macroReasoning: seed.macroReasoning,
          microReasoning: seed.microReasoning,
          betterPlay: seed.betterPlay,
          primaryImprovement: seed.improvementText,
          positiveBehavior: seed.positiveText,
          nextGameHabit: seed.habitText,
          matchupGuidance: seed.matchupGuidance,
          buildGuidance: seed.buildGuidance,
          earlyGame: seed.earlyGame,
          midGame: seed.midGame,
          lateGame: seed.lateGame,
          knowledgeBasedNotes: seed.knowledgeBasedNotes,
          evidenceRefs: [...improvementEvidenceRefIds, ...positiveEvidenceRefIds]
        },
        sectionSupport: fixtureSectionSupport()
      }
    }
  };
}

function buildBlockedFixtureReport(platform: ReviewPlatformRoute): ReviewReportView {
  return {
    mode: "fixture",
    status: "coach_card_blocked",
    coachCardPublished: false,
    modelSynthesisStatus: "model_skipped_claims_blocked",
    modelSynthesisFallbackReason: "candidate_claims_blocked",
    qualityChecks: [
      {
        checkId: "T-L2-CC-034",
        gateClass: "candidate_claim_generation",
        status: "blocked",
        errorCode: "insufficient_timeline_evidence",
        reason:
          "The imported timeline did not contain enough usable events inside any review window to support an evidence-backed claim.",
        blocking: true
      },
      {
        checkId: "T-L2-CC-043",
        gateClass: "publication",
        status: "blocked",
        errorCode: "publication_blocked_upstream",
        reason:
          "Publication stays blocked while an upstream quality gate fails; no Coach Card was published for this match.",
        blocking: true
      }
    ],
    retryActions: ["reimport_match_timeline", "select_a_different_recent_match"],
    match: {
      riotMatchId: fixtureBlockedMatchId,
      champion: "Zed",
      role: "mid",
      win: false,
      durationSec: 1204,
      playedAt: "2026-06-30T22:18:00.000Z",
      queueId: 420
    },
    puuid: fixturePuuid,
    platform,
    report: null
  };
}

export function fixtureLookupResult(input: {
  gameName: string;
  tagLine: string;
  platform: ReviewPlatformRoute;
}): ReviewLookupResult {
  return {
    mode: "fixture",
    puuid: fixturePuuid,
    gameName: input.gameName,
    tagLine: input.tagLine,
    platform: input.platform,
    matches: fixtureRoleSeeds.map((seed) => fixtureMatchSummary(seed))
  };
}

export function fixtureReviewReport(input: {
  puuid: string;
  platform: ReviewPlatformRoute;
  matchId: string;
}): ReviewReportView | null {
  if (input.matchId === fixtureBlockedMatchId) {
    return buildBlockedFixtureReport(input.platform);
  }
  const seed = fixtureRoleSeeds.find((candidate) => candidate.matchId === input.matchId);
  if (seed === undefined) {
    return null;
  }
  return buildFixtureReport(seed, input.platform);
}
