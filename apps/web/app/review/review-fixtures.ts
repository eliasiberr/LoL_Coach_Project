import type {
  ReviewContextNoteView,
  ReviewLookupResult,
  ReviewMatchSummary,
  ReviewPlatformRoute,
  ReviewReportView,
  ReviewRoleKey,
  ReviewSectionSupport,
  ReviewTimelineEntry,
  ReviewTimelineFinding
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
  "positive_behavior"
] as const;

// Advice-bearing model sections: coaching recommendations anchored to the
// deterministic timeline evidence shown with them. The backend labels these
// knowledge_based with an advice-specific visible limit.
const adviceSectionKeys = ["timeline_findings", "next_game_habit"] as const;

const adviceSectionVisibleLimit =
  "This is a coaching recommendation (knowledge_based) anchored to the timestamped " +
  "timeline evidence shown with it; the recommendation language is general coaching " +
  "knowledge, not an observed fact from this match.";

const knowledgeSectionKeys = [
  "matchup_guidance",
  "build_guidance",
  "phase_guidance",
  "knowledge_based_notes"
] as const;

type FixtureTimelineSeed = {
  windowType: string;
  startMs: number;
  endMs: number;
  selectionReason: string;
  evidenceSummary: string;
  findingTitle: string;
  coachingNote: string;
  selected: boolean;
};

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
  timelineEntries: FixtureTimelineSeed[];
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
    ],
    timelineEntries: [
      {
        windowType: "death",
        startMs: 372000,
        endMs: 400000,
        selectionReason: "First death of the lane came from an extended trade with no exit plan.",
        evidenceSummary:
          "Death event at 06:31 after two extended trades with no recall gap in between.",
        findingTitle: "Trade exit discipline",
        coachingNote:
          "End trades one auto earlier when the wave is neutral; a top laner who leaves at forty percent health keeps the freeze instead of gifting a plate.",
        selected: false
      },
      {
        windowType: "lane_phase",
        startMs: 605000,
        endMs: 645000,
        selectionReason: "Two waves died at the tower during a base timing.",
        evidenceSummary:
          "Minion deaths at the top tower between 10:12 and 10:39 with no player proximity events.",
        findingTitle: "Wave catch after reset",
        coachingNote:
          "Time recalls so you can catch the returning wave or use Teleport to meet it; two lost waves is a full item component at this stage.",
        selected: false
      },
      {
        windowType: "reset",
        startMs: 850000,
        endMs: 895000,
        selectionReason:
          "The recall at 14:10 was the last safe reset before the second Rift Herald spawn, and the Teleport decision inside it shaped the next two minutes.",
        evidenceSummary:
          "Recall at 14:10, walk-back path events, and the Herald fight starting at 14:41 with Teleport unused.",
        findingTitle: "Teleport plan before Herald",
        coachingNote:
          "Decide walk versus Teleport before the recall ends; holding Teleport here keeps both the wave and the Herald trade alive.",
        selected: true
      },
      {
        windowType: "teamfight",
        startMs: 1470000,
        endMs: 1510000,
        selectionReason: "Late arrival to the mid teamfight after side-lane pushing.",
        evidenceSummary: "Fight events began at 24:34; your first combat event is 24:58.",
        findingTitle: "Side-lane fight timing",
        coachingNote:
          "Start walking when the fight becomes likely, not when it starts; a top laner arriving twenty seconds late trades the whole side wave for nothing.",
        selected: false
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
    ],
    timelineEntries: [
      {
        windowType: "objective_setup",
        startMs: 465000,
        endMs: 500000,
        selectionReason: "First dragon spawned while the jungle path was topside.",
        evidenceSummary:
          "Dragon taken by the enemy team at 08:04 with no allied damage events on it.",
        findingTitle: "First dragon concession",
        coachingNote:
          "Path the second clear toward the first dragon spawn or trade it knowingly for topside camps plus a Herald look — conceding it without a trade loses tempo for free.",
        selected: false
      },
      {
        windowType: "death",
        startMs: 800000,
        endMs: 830000,
        selectionReason: "Death in the enemy jungle without ally proximity.",
        evidenceSummary:
          "Death event at 13:37 in the enemy jungle quadrant with no allied participation events nearby.",
        findingTitle: "Invade risk pricing",
        coachingNote:
          "Invade only off tracked timers or a numbers advantage; an untracked invade death hands the enemy jungler two free camps and the next objective.",
        selected: false
      },
      {
        windowType: "objective_setup",
        startMs: 1170000,
        endMs: 1215000,
        selectionReason:
          "The dragon spawn at 20:00 was the highest-swing objective window of the game, and the pathing decision at 19:30 decided whether smite pressure existed for it.",
        evidenceSummary:
          "Raptor camp start at 19:30 and dragon fight events beginning at 19:52 without your smite present.",
        findingTitle: "Camp versus objective arrival",
        coachingNote:
          "Bank the camp and arrive 45 seconds early; smite pressure plus an entrance hold beats full camps and a late arrival.",
        selected: true
      },
      {
        windowType: "gold_swing",
        startMs: 1630000,
        endMs: 1675000,
        selectionReason: "Cross-map trade resolved down two kills and a turret.",
        evidenceSummary:
          "Enemy team took a turret and three kills bot side while topside camps were farmed.",
        findingTitle: "Cross-map trade math",
        coachingNote:
          "Before farming away from a brewing fight, count what the map trade costs; three kills and a turret is never paid for by two camps.",
        selected: false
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
    ],
    timelineEntries: [
      {
        windowType: "lane_phase",
        startMs: 340000,
        endMs: 370000,
        selectionReason: "Early CS gap opened during repeated short trades.",
        evidenceSummary:
          "CS delta events show a six-minion gap forming between 05:40 and 06:10.",
        findingTitle: "Trade versus farm balance",
        coachingNote:
          "Take the trade only when the wave is already yours; mid priority starts from last-hits, not from poke tallies.",
        selected: false
      },
      {
        windowType: "reset",
        startMs: 675000,
        endMs: 710000,
        selectionReason: "Recall without crashing left the wave in the enemy's control.",
        evidenceSummary:
          "Recall at 11:18 with the mid wave stalling outside your tower afterward.",
        findingTitle: "Crash before reset",
        coachingNote:
          "Shove the wave into the tower before you base; a crash-less recall hands the enemy mid a free roam window on your timer.",
        selected: false
      },
      {
        windowType: "gold_swing",
        startMs: 1325000,
        endMs: 1370000,
        selectionReason:
          "The roam at 22:05 was the largest tempo swing of the mid game: the wave crash created a real window, but the timing inside it decided the bot skirmish.",
        evidenceSummary:
          "Mid wave crash at 21:48, river movement at 22:05, and an even bot-side skirmish at 22:19.",
        findingTitle: "Roam shot clock",
        coachingNote:
          "Roam on the first seconds of the crash or convert priority into vision; a stale roam spends your lead on an even fight.",
        selected: true
      },
      {
        windowType: "teamfight",
        startMs: 1820000,
        endMs: 1860000,
        selectionReason: "Face-check into fog before the Baron-side fight.",
        evidenceSummary:
          "Movement into unwarded river at 30:26 preceded the enemy engage events.",
        findingTitle: "Fog discipline before Baron",
        coachingNote:
          "Hold priority and let a warded path open the river; mid controls the tempo by seeing first, not stepping first.",
        selected: false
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
    ],
    timelineEntries: [
      {
        windowType: "death",
        startMs: 545000,
        endMs: 575000,
        selectionReason: "Overextension past river without lane vision.",
        evidenceSummary:
          "Death event at 09:22 past the river line with no active ward events nearby.",
        findingTitle: "Spacing off vision",
        coachingNote:
          "Space off what you can see: without river vision, the safe spacing anchor is your own tower line, not the enemy wave.",
        selected: false
      },
      {
        windowType: "gold_swing",
        startMs: 1050000,
        endMs: 1085000,
        selectionReason: "Two waves missed after the mid rotation.",
        evidenceSummary:
          "Missed minion events mid lane between 17:30 and 18:05 following the rotation.",
        findingTitle: "Reset ledger protection",
        coachingNote:
          "Pair every rotation with a wave plan — push in first or accept the trade knowingly; unplanned missed waves undo the reset math.",
        selected: false
      },
      {
        windowType: "teamfight",
        startMs: 1720000,
        endMs: 1765000,
        selectionReason:
          "The Baron-flank fight at 28:40 was the game-deciding fight, and the entry angle after a full reset decided whether your item spike ever got to act.",
        evidenceSummary:
          "Reset completion at 28:12, arrival at 28:40, enemy engage at 28:47, and death before any attack events.",
        findingTitle: "Post-reset spacing anchor",
        coachingNote:
          "Arrive on the off-angle behind your anchor so the first engage lands elsewhere; a fresh item spike only counts if it swings.",
        selected: true
      },
      {
        windowType: "teamfight",
        startMs: 2050000,
        endMs: 2090000,
        selectionReason: "Second fight entered from the same angle as the frontline.",
        evidenceSummary:
          "Fight events at 34:14 show shared entry clustering with your frontline again.",
        findingTitle: "Angle separation repeat",
        coachingNote:
          "Split one skirmish width from the frontline before the engage; spacing decisions repeat until practiced.",
        selected: false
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
    ],
    timelineEntries: [
      {
        windowType: "death",
        startMs: 495000,
        endMs: 525000,
        selectionReason: "Face-check death in river fog before the first drake window.",
        evidenceSummary: "Death event at 08:31 entering unwarded river brush.",
        findingTitle: "Safe-side warding line",
        coachingNote:
          "Ward the safe side first and trade fog checks only with a teammate covering; supports set vision lines, not coin flips.",
        selected: false
      },
      {
        windowType: "lane_phase",
        startMs: 760000,
        endMs: 790000,
        selectionReason: "Roam timing left the lane during an enemy dive setup.",
        evidenceSummary:
          "Roam movement at 12:44 followed by a two-versus-one dive event bot at 12:58.",
        findingTitle: "Roam window reading",
        coachingNote:
          "Roam when the wave protects your ADC — after a crash or on their reset; a roam into a dive window trades a ward for a death.",
        selected: false
      },
      {
        windowType: "objective_setup",
        startMs: 1100000,
        endMs: 1145000,
        selectionReason:
          "The dragon setup at 18:42 was the reviewed game's clearest support tempo window, and first-ward timing decided whether the entry was planned or improvised.",
        evidenceSummary:
          "Base exit at 18:20, dragon setup events near 18:35, and the first river ward at 18:49 from contested fog.",
        findingTitle: "Pre-objective vision timer",
        coachingNote:
          "Treat 45 seconds before dragon as the ward deadline: safe line placed, then decide hover versus regroup.",
        selected: true
      },
      {
        windowType: "objective_setup",
        startMs: 1550000,
        endMs: 1590000,
        selectionReason: "Baron-side vision placed after enemy control was established.",
        evidenceSummary:
          "Ward events on the Baron side at 26:12 followed immediately by enemy sweep events.",
        findingTitle: "Vision tempo on Baron",
        coachingNote:
          "Sweep and re-ward on your team's approach path before the timer pressures the play; late wards feed the enemy's vision line instead.",
        selected: false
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

function fixtureClock(milliseconds: number): string {
  const totalSeconds = Math.max(0, Math.floor(milliseconds / 1000));
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
}

function fixtureTimestamp(startMs: number, endMs: number): string {
  return `${fixtureClock(startMs)}-${fixtureClock(endMs)}`;
}

function fixtureEntryId(seed: FixtureRoleSeed, index: number): string {
  return `rw-${seed.role}-${String(index + 1).padStart(2, "0")}`;
}

function fixtureMistakeTimeline(seed: FixtureRoleSeed): ReviewTimelineEntry[] {
  return seed.timelineEntries.map((entry, index) => ({
    entryId: fixtureEntryId(seed, index),
    timestamp: fixtureTimestamp(entry.startMs, entry.endMs),
    startMs: entry.startMs,
    endMs: entry.endMs,
    windowType: entry.windowType,
    selectionReason: entry.selectionReason,
    evidenceSummary: entry.evidenceSummary,
    supportLabel: "timeline_supported",
    selectedReviewedMoment: entry.selected
  }));
}

function fixtureTimelineFindings(seed: FixtureRoleSeed): ReviewTimelineFinding[] {
  return seed.timelineEntries.map((entry, index) => ({
    entryId: fixtureEntryId(seed, index),
    timestamp: fixtureTimestamp(entry.startMs, entry.endMs),
    title: entry.findingTitle,
    coachingNote: entry.coachingNote
  }));
}

function fixtureSectionSupport(): Record<string, ReviewSectionSupport> {
  const support: Record<string, ReviewSectionSupport> = {};
  for (const sectionKey of evidenceTiedSectionKeys) {
    support[sectionKey] = {
      supportLabel: "timeline_supported",
      visibleLimits: [fixtureTimelineVisibleLimit]
    };
  }
  for (const sectionKey of adviceSectionKeys) {
    support[sectionKey] = {
      supportLabel: "knowledge_based",
      visibleLimits: [adviceSectionVisibleLimit]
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
      mistakeTimeline: fixtureMistakeTimeline(seed),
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
        synthesisSchemaVersion: "coach-card-synthesis-v3",
        promptVersion: "coach-card-synthesis-prompt-v3",
        providerKind: "test_fixture",
        sections: {
          timelineFindings: fixtureTimelineFindings(seed),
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
