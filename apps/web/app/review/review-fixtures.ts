import type {
  NotebookFact,
  NotebookMinute,
  NotebookPattern,
  ReviewAnalysisDepth,
  ReviewContextNoteView,
  ReviewGameDecidingMoment,
  ReviewLaningReview,
  ReviewLookupResult,
  ReviewMatchSummary,
  ReviewMinuteNote,
  ReviewMinuteNotebook,
  ReviewModelSynthesisView,
  ReviewPlatformRoute,
  ReviewReplayMoment,
  ReviewReportView,
  ReviewRoleKey,
  ReviewSectionSupport,
  ReviewTimelineEntry,
  ReviewTopPriority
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

const adviceSectionVisibleLimit =
  "This is a coaching recommendation (knowledge_based) anchored to the timestamped " +
  "minute-notebook evidence shown with it; the recommendation language is general " +
  "coaching knowledge, not an observed fact from this match.";

const evidenceTiedSectionKeys = [
  "game_deciding_moment",
  "coach_verdict",
  "game_summary",
  "positive_notes",
  "primary_improvement"
] as const;

const adviceSectionKeys = [
  "minute_notes",
  "top_priorities",
  "laning_review",
  "mid_late_review",
  "role_specific_review",
  "next_game_habit"
] as const;

const knowledgeSectionKeys = [
  "matchup_guidance",
  "build_guidance",
  "knowledge_based_notes"
] as const;

const notebookDataNotes = [
  "Riot timeline data samples each player's position, gold, XP and CS once per " +
    "minute; position-based notes (roam, lane presence, objective proximity) are " +
    "sampled snapshots, not continuous tracking.",
  "Damage totals cover champion combat only; individual trade mechanics, spacing, " +
    "cooldowns, camera and cursor behavior are not visible without a replay or VOD upload."
];

function clock(ms: number): string {
  const totalSeconds = Math.max(0, Math.floor(ms / 1000));
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

type FactSeed = [secondsIntoGame: number, category: string, text: string, basis?: string];

type NotebookSeed = {
  subjectChampion: string;
  subjectRole: string;
  laneOpponentChampion: string | null;
  durationSec: number;
  /** gold diff vs lane opponent at the END of each minute (linear interp between anchors) */
  goldDiffAnchors: Array<[minute: number, goldDiff: number]>;
  csPerMinute: number;
  factsByMinute: Record<number, FactSeed[]>;
  patterns: NotebookPattern[];
};

function interpolate(anchors: Array<[number, number]>, minute: number): number {
  let previous: [number, number] = anchors[0] ?? [0, 0];
  for (const anchor of anchors) {
    if (anchor[0] === minute) {
      return anchor[1];
    }
    if (anchor[0] > minute) {
      const span = anchor[0] - previous[0];
      const progress = span === 0 ? 0 : (minute - previous[0]) / span;
      return Math.round(previous[1] + (anchor[1] - previous[1]) * progress);
    }
    previous = anchor;
  }
  return previous[1];
}

function buildFixtureNotebook(seed: NotebookSeed): ReviewMinuteNotebook {
  const totalMinutes = Math.ceil(seed.durationSec / 60);
  const minutes: NotebookMinute[] = [];
  for (let minute = 0; minute < totalMinutes; minute += 1) {
    const startMs = minute * 60_000;
    const endMs = Math.min((minute + 1) * 60_000, seed.durationSec * 1000);
    const facts: NotebookFact[] = (seed.factsByMinute[minute] ?? []).map(
      ([seconds, category, text, basis]) => ({
        ms: seconds * 1000,
        timestamp: clock(seconds * 1000),
        category,
        basis: basis ?? "event",
        text
      })
    );
    const goldDiff = interpolate(seed.goldDiffAnchors, minute + 1);
    minutes.push({
      minute,
      label: `${clock(startMs)}–${clock(endMs)}`,
      startMs,
      endMs,
      snapshot: {
        at: clock(endMs),
        cs: Math.round(seed.csPerMinute * (minute + 1)),
        level: Math.min(1 + Math.floor((minute + 1) / 1.6), 18),
        totalGold: 500 + 340 * (minute + 1),
        unspentGold: null,
        positionRegion: null,
        opponentLevel: null,
        csDiff: Math.round(goldDiff / 55),
        goldDiff,
        xpDiff: Math.round(goldDiff * 0.8),
        champDamageDealt: null,
        damageTaken: null,
        opponentChampDamageDealt: null
      },
      facts
    });
  }
  return {
    status: "built",
    subjectChampion: seed.subjectChampion,
    subjectRole: seed.subjectRole,
    laneOpponentChampion: seed.laneOpponentChampion,
    minutes,
    patterns: seed.patterns,
    dataNotes: notebookDataNotes
  };
}

type FixtureRoleSeed = {
  role: ReviewRoleKey;
  matchId: string;
  champion: string;
  win: boolean;
  durationSec: number;
  playedAt: string;
  /** 420 = Ranked Solo/Duo, 440 = Ranked Flex */
  queueId: number;
  kills: number;
  deaths: number;
  assists: number;
  cs: number;
  rankBand: string;
  rankTier: string;
  coachingDepth: string;
  roleTaxonomyKey: string;
  habitPatternKey: string;
  windowType: string;
  startMs: number;
  endMs: number;
  selectionReason: string;
  verdict: string;
  gameSummary: string;
  gameDecidingMoment: ReviewGameDecidingMoment;
  topPriorities: ReviewTopPriority[];
  laningReview: ReviewLaningReview;
  midLateReview: string;
  roleSpecificFocus: string;
  roleSpecificNotes: string[];
  matchupGuidance: string;
  buildGuidance: string;
  positiveNotes: string[];
  improvementText: string;
  habitText: string;
  habitCue: string;
  knowledgeBasedNotes: string[];
  minuteNotes: ReviewMinuteNote[];
  notebook: NotebookSeed;
  known: string[];
  inferred: string[];
  unknown: string[];
  contextNotes: ReviewContextNoteView[];
  mistakeTimeline: Array<{
    windowType: string;
    startMs: number;
    endMs: number;
    selectionReason: string;
    evidenceSummary: string;
    selected: boolean;
  }>;
};

/* ===================================================================
   SUPPORT — the flagship fixture: full minute-by-minute coverage.
   Thresh vs Blitzcrank, 24:31 loss.
   =================================================================== */

const supportSeed: FixtureRoleSeed = {
  role: "support",
  matchId: fixtureMatchIdsByRole.support,
  champion: "Thresh",
  win: false,
  durationSec: 1471,
  playedAt: "2026-06-28T21:05:00.000Z",
  queueId: 420,
  kills: 0,
  deaths: 4,
  assists: 12,
  cs: 27,
  rankBand: "gold_platinum_emerald",
  rankTier: "gold",
  coachingDepth: "moderate_role_pattern_specificity",
  roleTaxonomyKey: "support_vision_objective_setup",
  habitPatternKey: "support_setup_vision_before_objective",
  windowType: "objective_setup",
  startMs: 420_000,
  endMs: 480_000,
  selectionReason:
    "The first dragon at 7:53 was taken uncontested with no ward from you in the prior 90 seconds — the ward deadline before the spawn set the tone for every later objective.",
  verdict:
    "You lost this game in hook range and around the dragon pit, not in the late teamfights. Four deaths to catchable positions and two dragons that spawned without a single river ward from you gave the enemy bot side the whole early map. Fix the pre-objective ward deadline first.",
  gameSummary:
    "Lane started even until the 4:22 hook death handed Blitzcrank first blood and the gold lead. The first dragon at 7:53 went uncontested with no vision set up, and the second death at 11:34 in the same river kept bot side dark. Your two mid-game roams split the difference — one produced the 9:12 assist, one cost a wave for nothing. The team stabilized around your ocean dragon setup at 17:21, but the 22:51 pick on you in the enemy jungle opened the baron that ended the game at 24:31.",
  gameDecidingMoment: {
    timestamp: "7:00–8:00",
    title: "First dragon spawned into a dark river",
    whatHappened:
      "The enemy team took the infernal dragon at 7:53 uncontested. Your sampled position was bot lane, and the notebook shows zero wards placed by you in the 90 seconds before the spawn — your last ward was the 3:05 river ward, long expired.",
    whyItMattered:
      "An uncontested first dragon is a free tempo and stat lead, and it told the enemy bot lane they own the river. Every later fight in that quadrant started on their vision terms, including your 11:34 death.",
    betterPlay:
      "Treat the dragon timer as a ward deadline: shove or freeze the wave by 7:00, walk the river with your jungler at 7:10–7:20, and put a control ward on the pit entrance. Even when you concede the objective, arriving with vision makes it a trade instead of a gift."
  },
  topPriorities: [
    {
      title: "Respect hook range against catch supports",
      why:
        "Both laning deaths (4:22 and 11:34) came from grab-range positions — the first in lane while holding 650g, the second face-checking the river solo. Against Blitzcrank, every death to a hook is a full lane-state swing: minutes 4–7 show the gold diff falling from −150 to −700 after the first one.",
      howToPractice:
        "For three games, track one number: deaths to the enemy support's engage tool. Stand behind your minions when the hook is up, and only cross open ground after you see it used."
    },
    {
      title: "Set a ward deadline 45 seconds before every objective",
      why:
        "Dragon one (7:53) and the baron (23:10) both started with no ward from you in the prior 90 seconds. The one objective your team won cleanly — ocean dragon at 17:21 — is also the one where you placed a control ward at 16:48 first. The pattern is one-to-one in this game.",
      howToPractice:
        "When the objective timer shows 1:00, finish the wave action, buy nothing that delays you, and be walking to the pit by 0:45 with a control ward in the slot."
    },
    {
      title: "Spend your gold before you fight",
      why:
        "You died at 4:22 holding 650g and at 18:44 holding 800g — an item component's worth of stats missing from both fights. Support items are cheap; unspent gold on a support is pure waste.",
      howToPractice:
        "Glance at your gold on every recall decision: above 600g, reset unless an objective spawns within 30 seconds. Count how many deaths happen with 600g+ in your wallet — target zero."
    },
    {
      title: "Roam only when the wave covers you",
      why:
        "The 8:00 roam produced nothing and the snapshot shows the lane gold diff dropping another 120g that minute — your ADC ate the push alone. The 9:12 roam worked because the wave was pushing away from you. Same map, opposite wave states, opposite results.",
      howToPractice:
        "Before leaving lane, check one thing: is the wave pushing toward the enemy tower? If it is not, the roam is paid for by your ADC — make it consciously or not at all."
    }
  ],
  laningReview: {
    matchupDynamic:
      "Thresh vs Blitzcrank is a catch-support mirror where whoever lands the first grab controls the lane — but the threat is not symmetric. Blitzcrank's hook pulls you all the way to him, so his connect is closer to a guaranteed kill, and he spikes hardest at levels 2–3 when hook + Power Fist + Overdrive come online together. Thresh wins the long war: Flay can interrupt his pull if it is held for exactly that, lantern un-does his picks on your ADC, and from the first completed fight where a lantern saves a carry, you out-scale him.",
    earlyGamePlan:
      "Play the first three levels around denying the hook, not around damage: stand lane-bush side so every hook path has to cross minions, hold Flay exclusively as the anti-pull answer, and let your ADC take only the safe CS. Track the level-2 and level-3 timers — if his wave leads, he levels first, and those ten-plus seconds are his all-in windows: give ground until you match. First river ward at 3:00–3:15 covers the jungle-clear gank window that stacks on his hook threat. Every ~10 seconds his hook is down is your trading window: E-auto him for free and step back before it comes back up.",
    howYouPlayedIt:
      "You executed the opening well — even-to-winning trades in minutes 1–2 (180 vs 150, then 240 vs 170 champion damage) and the 3:05 river ward was on time. The plan broke at 4:22: standing in open ground with his hook up, holding 650g unspent, you were pulled and killed for first blood. From that death the trade pressure inverted — they out-damaged you in four of the next five minutes — the gold diff slid from −150 to −700 by 7:53, and the lane never flipped back because the 3:05 ward was never refreshed before the first dragon spawned.",
    biggestLaningFix:
      "One positional rule fixes this whole lane: when Blitzcrank's hook is up, your feet belong behind minions — cross open ground only in the seconds right after you see it miss. Hold that rule and his strongest tool does nothing all game, your E-auto trades land for free every hook cooldown, and the lane stays even into the dragon spawns you needed to be warding at."
  },
  midLateReview:
    "Your best stretch was 14:00–18:00: the herald trade at 14:10, the control ward at 16:48, and the credited ocean dragon at 17:21 were proper support play — vision first, objective second. The 18:44 death mid holding 800g undid part of it, and the 22:51 pick in the enemy jungle was the game-ender: you were the vision line for baron, and with you dead the 23:10 baron was free. Late-game deaths as support are worth more than kills are — the enemy used yours to close.",
  roleSpecificFocus: "Roam timers, ward cadence, objective setup",
  roleSpecificNotes: [
    "Ward cadence: 14 wards over 24 minutes is a fine total, but the gaps are the story — nothing between 9:40 and 13:10, exactly the window covering the second dragon spawn. Cadence beats count.",
    "Roam timers: your two real roam windows were 8:00 (empty-handed, wave crashing into your ADC) and 9:00 (assist at 9:12 mid). Leave on cooldown-based timers: after the enemy botlane shows summoners or after you crash a wave, not on impulse.",
    "Objective setup: the 45-second pre-spawn routine (wave, control ward, river entry with jungler) happened once — at the 17:21 ocean dragon, your cleanest sequence of the game. Make that sequence the default, not the exception.",
    "Control wards: you bought 4 and placed 3. The unplaced one sat in your inventory through the baron fight at 23:10 — a control ward in the pit there forces the enemy to clear before starting."
  ],
  matchupGuidance:
    "Thresh into Blitzcrank is a mirror of catch threats where lane control belongs to whoever lands the first grab — but Thresh wins the long game because lantern un-does Blitzcrank picks on your carry. General guidance: hold Flay for his hook (you can interrupt the pull), track his level 2 and 3 spikes (he usually hits them first if his wave leads), and stand lane-bush side so his hook path crosses minions. In the river, never walk first — your hook range is longer when he face-checks you.",
  buildGuidance:
    "General guidance for this pattern, not a review of your actual shop: on engage supports at this band, Locket or Knight's Vow timed to the second dragon fight beats a greedier third component, and boots before 10:00 matter against skillshot supports. Keep one control ward slot always stocked from minute 5 — the 75g is the cheapest objective insurance in the game.",
  positiveNotes: [
    "First ward at 3:05 was on time for the level-3 window, and your ward count (14) was healthy for the game length.",
    "The 17:21 ocean dragon was set up properly: control ward at 16:48, river presence with your jungler, credited participation — your best sequence of the game.",
    "Kill participation stayed high (63%) — when fights happened, you were in them, including the 9:12 roam assist and the 21:30 top-river pick."
  ],
  improvementText:
    "Set a ward deadline 45 seconds before every objective spawn — the uncontested 7:53 dragon started in a river you had left dark since 3:05.",
  habitText:
    "For the next 3 ranked games as support: when the dragon timer hits 1:00, finish the wave, and by 0:45 be moving to the river with a control ward — every spawn, win or lose the pit.",
  habitCue: "The objective timer on the left of your screen crosses 1:00.",
  knowledgeBasedNotes: [
    "A support who arrives at the pit 45 seconds early with a control ward creates a fight the enemy has to win twice — once against your vision, once against your team.",
    "Deaths on a support cost more than they show on the scoreboard: you are the vision line, so the map goes dark with you."
  ],
  minuteNotes: [
    {
      minute: 0,
      timestamp: "0:25",
      category: "general",
      severity: "info",
      observation:
        "Standard start: relic purchases and the walk to lane at 0:25, no invade from either side.",
      whyItMatters:
        "Quiet opening — the walk down is your planning window against Blitzcrank: decide up front whether you hook first at level 1 or auto-trade with E while his hook is down.",
      betterPlay: "",
      expectedOutcome: ""
    },
    {
      minute: 1,
      timestamp: "1:30",
      category: "trading",
      severity: "info",
      observation:
        "Even opening minute — trade damage 180 to 150 in your favor by 1:30, no summoners shown, gold diff flat.",
      whyItMatters:
        "Winning the damage exchange while giving no hook opening is exactly how this lane is played early — your position behind minions is doing the work, not the damage.",
      betterPlay: "",
      expectedOutcome: ""
    },
    {
      minute: 2,
      timestamp: "2:04",
      category: "level",
      severity: "minor",
      observation:
        "Blitzcrank hit level 3 at 2:04, twelve seconds before you, while his wave was leading.",
      whyItMatters:
        "Level 3 is Blitzcrank's biggest early spike: hook + Power Fist + Overdrive is his full kill chain, and for those twelve seconds he had it and you did not. Any trade taken inside that gap risks eating the entire combo with no answer available.",
      betterPlay:
        "When the enemy support levels first, concede space on purpose: step behind your minion line, let your ADC take only the safe CS, and wait out the handful of seconds until you match levels before contesting anything.",
      expectedOutcome:
        "His strongest all-in window of the lane passes with nothing to show for it — a dozen seconds of patience against a spike is far cheaper than the flash or the first blood it usually extracts."
    },
    {
      minute: 3,
      timestamp: "3:05",
      category: "vision",
      severity: "good",
      observation:
        "First stealth ward placed at 3:05 — nearest position sample has you in bot lane, so the dragon-side river entrance is the covered line — and you won the trade-damage exchange this minute (240 to 170).",
      whyItMatters:
        "3:05 is on time for the first gank window: Lee Sin finishes a standard first clear around 3:15, and a hook lane is exactly where a jungler wants to follow up — if Blitzcrank lands a grab while Lee Sin is arriving, the 2v2 becomes a 2v3 on the spot. A river-entrance ward makes his walk-in route visible before that level-3 layered all-in exists.",
      betterPlay:
        "Keep the timing, and fit the spot to the jungler you are actually facing: Lee Sin can Safeguard across the wall and enter behind an entrance ward, so once he has shown that angle, the deeper pixel-brush or lane-brush ward covers the path he really takes — against a walk-in jungler like Amumu, the entrance ward stays correct. And plan the refresh: this ward dies around 4:35, before the next gank window.",
      expectedOutcome:
        "River cover matched to the actual jungler's entry paths turns the hook lane from a three-man coin flip into a lane you can keep trading in — you see the collapse before it exists instead of after it lands."
    },
    {
      minute: 4,
      timestamp: "4:22",
      category: "death",
      severity: "major",
      observation:
        "Hooked and killed by Blitzcrank (+1 assisting) at 4:22, standing in open ground with his hook up, holding 650g unspent. First blood to the enemy botlane.",
      whyItMatters:
        "Two separate mistakes stack in this one death. Positionally, open ground with hook up is the one place Thresh can never stand in this matchup — behind minions the hook is physically blocked and his kill threat is zero. Economically, you fought while holding 650g: a full item component of stats you had already earned but were not wearing.",
      betterPlay:
        "Anchor your feet behind the minion line whenever his hook is up and cross open ground only in the seconds after you see it miss. And convert gold before pressure windows: above 600g with the wave pushed, take the free base.",
      expectedOutcome:
        "No pull means no first blood — the lane stays even instead of sliding to −700 by the first dragon, and the component you would be wearing wins the next even trade by itself."
    },
    {
      minute: 5,
      timestamp: "5:10",
      category: "reset",
      severity: "good",
      observation:
        "Clean recovery reset: control ward bought at 5:10, straight back to lane without missing the next wave.",
      whyItMatters:
        "Converting a death timer into a full shop plus a control ward is the correct damage-control pattern — it turns dead time into item progress instead of compounding the loss.",
      betterPlay:
        "Run the same reset math while you are alive: wave pushed plus 600g in the wallet means base now. Do not reserve good resets for deaths only.",
      expectedOutcome:
        "Proactive resets keep your item curve ahead of the lane's pace — which is exactly how a losing lane stops losing."
    },
    {
      minute: 6,
      timestamp: "6:40",
      category: "wave",
      severity: "minor",
      observation:
        "Your lane lost a bot turret plate at 6:40 while the gold diff slid to about −500.",
      whyItMatters:
        "After the 4:22 death the enemy botlane owned the push, and plates are how a winning lane converts it — 125g per player each, plus tower damage. Drifting between responses (neither calling help nor conceding cleanly) bleeds the plate AND the experience.",
      betterPlay:
        "Decide the wave state on purpose: ping your jungler for a cover gank while you hold the wave, or concede the plate deliberately, keep full XP range, and set up the bounce-back wave instead.",
      expectedOutcome:
        "A decided lane loses at most the plate; a drifting lane loses the plate, the XP and usually the next trade on top."
    },
    {
      minute: 7,
      timestamp: "7:53",
      category: "objective",
      severity: "critical",
      observation:
        "The enemy team took the infernal dragon at 7:53, uncontested. Your sampled position was bot lane, and you had placed no ward in the 90 seconds before the spawn — the 3:05 ward was long dead.",
      whyItMatters:
        "This is the game-deciding pattern. Dragon spawn times are known from champion select, so a dark river at the spawn is a planning failure, not bad luck: the enemy banked a free stat buff and tempo, and — worse for a support — it told their botlane they own the river. Every later fight in that quadrant, including your 11:34 death, started on their vision terms.",
      betterPlay:
        "Treat the dragon timer as a ward deadline: when it shows 1:00, finish the wave action; by 0:45 be walking the river with your jungler and put a control ward on the pit entrance. Concede the objective if the state demands it — but arrive with vision so conceding is a choice, not a gift.",
      expectedOutcome:
        "Even a conceded first dragon with vision becomes a trade — plates, a crab, or a counter-play elsewhere — and the river stays neutral instead of becoming their hunting ground."
    },
    {
      minute: 8,
      timestamp: "8:59",
      category: "roam",
      severity: "minor",
      observation:
        "Sampled mid/river around 9:00 — a roam window with no kill, assist, ward or death recorded around it, while the lane gold diff dropped another 120g.",
      whyItMatters:
        "A roam is a purchase and the wave state is the price tag: with the wave crashing toward your own tower, your ADC paid for this trip in CS and XP while the roam itself produced nothing — the worst of both sides of the trade.",
      betterPlay:
        "Leave lane only when the wave is pushing away from your tower, so your ADC loses nothing while you are gone — and make every trip pay on the way: a ward placed, an assist taken, or a reset folded into the return path.",
      expectedOutcome:
        "Roams turn into map presence your team actually collects on, instead of a quiet tax on your carry's income."
    },
    {
      minute: 9,
      timestamp: "9:12",
      category: "roam",
      severity: "good",
      observation:
        "Roam converted this time: assist on Orianna mid at 9:12, taken while the bot wave pushed away from your tower.",
      whyItMatters:
        "Same map as the 8:59 trip, opposite wave state, opposite result — that pair of minutes is the whole roam lesson in one game. The wave protected your ADC's income while you created a kill mid.",
      betterPlay:
        "Make that wave check the license for every future roam: pushing away from your tower, go; crashing toward you, stay.",
      expectedOutcome:
        "Roams stop being coin flips — each one either produces something or was never taken in the first place."
    },
    {
      minute: 10,
      timestamp: "10:20",
      category: "vision",
      severity: "info",
      observation:
        "Ward placed at 10:20 and an enemy ward cleared moments later — good vision tempo after the reset, lane gold diff steady near −600.",
      whyItMatters:
        "Pairing a sweep with every ward trip flips river control twice per trip — keep the sweeper moving on the same paths as your wards.",
      betterPlay: "",
      expectedOutcome: ""
    },
    {
      minute: 11,
      timestamp: "11:34",
      category: "death",
      severity: "major",
      observation:
        "Killed at 11:34 face-checking the bottom river alone against two enemies — your last ward was 74 seconds old and the second dragon was spawning within the next minutes.",
      whyItMatters:
        "Walking first into unwarded fog is the one death a support fully controls: you are the team's vision line, so your death darkens the map for everyone at exactly the moment — pre-dragon — when vision matters most. Two enemies sitting in a river you could not see means the pick was decided before you stepped in.",
      betterPlay:
        "Never be the first body into a dark river: sweep the entrance, ward from maximum range, and walk in behind your jungler's body — in that order, every time.",
      expectedOutcome:
        "The pick never happens, the river gets lit on your terms, and the dragon spawn becomes a contested setup instead of a second free objective."
    },
    {
      minute: 14,
      timestamp: "14:10",
      category: "objective",
      severity: "good",
      observation: "Your team took the rift herald at 14:10 with you credited on it.",
      whyItMatters:
        "This objective went your way because the preconditions were right: you were alive, the wave was handled, and you moved with your team — the exact sequence the 7:53 dragon was missing.",
      betterPlay:
        "Copy the sequence at every spawn timer: alive, wave handled, move together. The checklist is identical for herald, dragon and baron.",
      expectedOutcome:
        "Objective windows entered with tempo and numbers are the ones that convert — and they pay again afterwards in plates and map control, as this one did."
    },
    {
      minute: 16,
      timestamp: "16:48",
      category: "vision",
      severity: "good",
      observation:
        "Control ward placed at 16:48 on the dragon pit entrance, 33 seconds before the spawn.",
      whyItMatters:
        "This is the ward deadline executed properly: a control ward pre-spawn forces the enemy to either clear it under threat or fight while spotted — they have to win the pit twice.",
      betterPlay:
        "Bottle this exact routine — wave first, control ward down by 0:45, river entry with your jungler — and run it at every timer. It is precisely what minute 7 lacked.",
      expectedOutcome:
        "Objectives contested off pre-placed vision routinely convert, which the 17:21 drake proved one minute later."
    },
    {
      minute: 17,
      timestamp: "17:21",
      category: "objective",
      severity: "good",
      observation:
        "Your team took the ocean dragon at 17:21, credited to you, directly off the back of the 16:48 control ward.",
      whyItMatters:
        "Cleanest sequence of your game and the proof of the pattern: 33 seconds of setup produced a fully secured objective with nothing traded away for it.",
      betterPlay:
        "Anchor the habit here — this drake is what the ward-deadline routine buys at this rank, every time it runs.",
      expectedOutcome:
        "Run the routine at every spawn and vision discipline compounds into a dragon-stack advantage game after game."
    },
    {
      minute: 18,
      timestamp: "18:44",
      category: "death",
      severity: "major",
      observation:
        "Killed mid at 18:44 holding 800g unspent — your third death, and the second one carrying a full component's gold.",
      whyItMatters:
        "Support items are the cheapest in the game, which makes unspent gold on a support pure waste: 800g was a completed component and more of team-wide stats missing from a fight your team effectively took half a member down.",
      betterPlay:
        "Hard rule: above 600g, reset before the next fight unless an objective spawns inside 30 seconds. Your gold only exists once it is an item.",
      expectedOutcome:
        "The same fight with the item bought plays out materially differently — and the dying-rich pattern (4:22, 18:44) disappears from your games."
    },
    {
      minute: 21,
      timestamp: "21:30",
      category: "combat",
      severity: "good",
      observation:
        "Assist on the pick in the top river at 21:30 — you moved with four teammates and the catch set up baron pressure.",
      whyItMatters:
        "Picks with numbers are exactly how a catch support closes games: your hook threat forces the catch, and your team's bodies make attempting it safe.",
      betterPlay:
        "Keep warding and catching only inside body-block range of your team this late — the very next minute is the counter-example.",
      expectedOutcome:
        "Late-game picks taken with numbers convert into baron or towers with zero risk of the reverse sweep."
    },
    {
      minute: 22,
      timestamp: "22:51",
      category: "death",
      severity: "critical",
      observation:
        "Caught alone in the enemy jungle at 22:51 — your fourth death, carrying the team's sweeper, with baron live.",
      whyItMatters:
        "Past 20 minutes a support death is worth more than any kill: you are the vision line, so the map went dark for your whole team with baron up — and the enemy started it 19 seconds later. One face-check un-did the 21:30 pick and handed over the game's biggest objective.",
      betterPlay:
        "After 20 minutes you ward with four teammates in body-block range, or you do not ward. With baron spawned there is no third option.",
      expectedOutcome:
        "You stay alive, the sweeper keeps baron lit, and the enemy has to win a real 5v5 to end the game instead of taking it off one catch."
    },
    {
      minute: 23,
      timestamp: "23:10",
      category: "objective",
      severity: "critical",
      observation:
        "The enemy started and finished baron at 23:10, nineteen seconds after your death, with no allied ward in the pit.",
      whyItMatters:
        "Track the chain backwards: baron ← map went dark ← your solo death ← unswept face-check. Every link follows from the first one — which is why catch-range discipline is priority #1 in this review, ahead of raw ward count.",
      betterPlay:
        "Prevent the first link: the 22:51 rule — ward only with numbers around you — is the entire fix. The baron then takes care of itself.",
      expectedOutcome:
        "Deny the pick and the enemy's cleanest path to ending the game — a free baron — never opens at all."
    },
    {
      minute: 24,
      timestamp: "24:31",
      category: "general",
      severity: "info",
      observation: "The baron push ended the game at 24:31.",
      whyItMatters:
        "Carry two things into the next game: the 16:48→17:21 objective routine that worked, and the hook-range discipline whose absence decided minutes 4, 11 and 22.",
      betterPlay: "",
      expectedOutcome: ""
    }
  ],
  notebook: {
    subjectChampion: "Thresh",
    subjectRole: "support",
    laneOpponentChampion: "Blitzcrank",
    durationSec: 1471,
    goldDiffAnchors: [
      [0, 0],
      [2, -30],
      [4, -150],
      [5, -420],
      [7, -700],
      [9, -820],
      [10, -600],
      [14, -450],
      [18, -300],
      [19, -650],
      [22, -700],
      [25, -1050]
    ],
    csPerMinute: 1.1,
    factsByMinute: {
      1: [[95, "trading", "Trade damage this minute: you 180, Blitzcrank 150 — slight edge to you.", "inferred"]],
      2: [
        [124, "level", "Lane opponent (Blitzcrank) reached level 3."],
        [136, "level", "Reached level 3."],
        [155, "trading", "Trade damage this minute: you 240, Blitzcrank 170 — edge to you.", "inferred"]
      ],
      3: [[185, "vision", "Placed a stealth ward (ward #1 this game) — your nearest position sample (3:00) was bot lane."]],
      4: [
        [262, "death", "Died to Blitzcrank (+1 assisting) in the bot lane while holding 650g unspent."],
        [270, "trading", "Trade damage this minute: you 110, Blitzcrank 640 — heavily against you.", "inferred"]
      ],
      5: [
        [310, "reset", "Bought a control ward (#1 this game)."],
        [311, "reset", "Shopping trip: item purchases recorded this minute (reset inferred from purchase timing).", "inferred"]
      ],
      6: [[400, "wave", "Your team lost a bot lane turret plate."]],
      7: [
        [471, "positioning", "Four enemy icons converge on the dragon pit on the minimap while you hold the bot wave — no allied vision shows in the river between you and them. (seen on the replay: minimap cluster at the pit, dark river)", "vod_frame"],
        [473, "objective", "The enemy team took infernal dragon — your sampled position was bot lane. No ward placed by you in the prior 90 seconds."]
      ],
      8: [[539, "roam", "Sampled position away from bot lane: mid lane (roam or rotation in progress).", "inferred"]],
      9: [
        [552, "combat", "Assisted killing Orianna in the mid lane."],
        [560, "vision", "Placed a stealth ward (ward #4 this game)."]
      ],
      10: [
        [620, "vision", "Placed a stealth ward (ward #5 this game)."],
        [635, "vision", "Cleared an enemy stealth ward."]
      ],
      11: [[694, "death", "Died to Ezreal (+1 assisting) in the bottom river (Dragon side)."]],
      13: [[790, "vision", "Placed a control ward (ward #7 this game)."]],
      14: [[850, "objective", "Your team took rift herald — you were credited on it."]],
      15: [[905, "reset", "Shopping trip: item purchases recorded this minute (reset inferred from purchase timing).", "inferred"]],
      16: [[1008, "vision", "Placed a control ward (ward #9 this game) — 33 seconds before the dragon spawn."]],
      17: [[1041, "objective", "Your team took ocean dragon — you were credited on it."]],
      18: [[1124, "death", "Died to Orianna (+2 assisting) in the mid lane while holding 800g unspent."]],
      19: [[1160, "reset", "Shopping trip: item purchases recorded this minute (reset inferred from purchase timing).", "inferred"]],
      20: [[1230, "vision", "Placed a stealth ward (ward #12 this game)."]],
      21: [[1290, "combat", "Assisted killing Lee Sin in the top river (Baron side)."]],
      22: [[1371, "death", "Died to Lee Sin (+1 assisting) in the enemy jungle (top side)."]],
      23: [[1390, "objective", "The enemy team took baron — your position at that moment is not recorded (dead)."]],
      24: [[1471, "general", "Game ended at 24:31 — defeat."]]
    },
    patterns: [
      {
        key: "trading",
        summary:
          "Laning-phase trade pressure (champion damage per minute, you vs lane opponent): you out-damaged them in 2 minutes (2, 3), they out-damaged you in 5 minutes (4, 5, 6, 7, 11). Worst trade minute: minute 4 (you 110 vs their 640 champion damage)."
      },
      {
        key: "deaths",
        summary:
          "4 deaths total, 2 before 14:00. 2 of them in catchable range of the enemy support's engage. 2 deaths while holding 600g+ unspent — item power sitting in your wallet instead of your build."
      },
      {
        key: "vision",
        summary:
          "14 wards placed, 4 control wards bought (3 placed). Longest stretch with no ward placed: 9:40–13:10 (3.5 minutes) — the window covering the second dragon spawn."
      },
      {
        key: "roams",
        summary:
          "2 sampled roam/rotation windows away from bot lane during the laning phase: 8:00 (no recorded outcome) and 9:00 (assist mid at 9:12)."
      },
      {
        key: "objectives",
        summary:
          "5 major objectives: your team took 2 (rift herald 14:10, ocean dragon 17:21 — you credited on both), the enemy took 3 (infernal dragon 7:53, mountain dragon 12:40, baron 23:10). Both team objectives followed a ward you placed within the prior 60 seconds; none of the conceded ones did."
      },
      {
        key: "resets",
        summary: "Shopping trips inferred at minutes 5, 10, 15, 19 — but two deaths (4:22, 18:44) happened above 600g before a planned reset."
      },
      {
        key: "kill_participation",
        summary: "You finished with 0 kills + 12 assists across 19 team kills — 63% kill participation."
      },
      {
        key: "plates",
        summary: "Turret plates: your team took 1, lost 3 — all three losses between 6:00 and 11:00 while the botlane gold diff was at its lowest."
      },
      {
        key: "vod_coverage",
        summary:
          "VOD review: 24 replay frames analyzed by vision, 31 visual observations merged across 14 minutes."
      },
      {
        key: "cs",
        summary: "CS checkpoints — 5 min: 6, 10 min: 11, 15 min: 17, 20 min: 22. CS is a secondary metric for a support; wave state facts matter more than raw CS here."
      }
    ]
  },
  known: [
    "All kill, death, ward, objective and plate timings above come from Riot timeline events.",
    "Unspent gold at each death comes from the end-of-minute scoreboard frames.",
    "Ward placement times and the 90-second pre-objective vision checks are computed from ward events."
  ],
  inferred: [
    "Roam windows and lane presence come from once-per-minute position samples, not continuous tracking.",
    "Trade-pressure minutes compare cumulative champion damage per minute and approximate who won the exchanges."
  ],
  unknown: [
    "Exact spacing, hook dodges, camera attention and click patterns require replay or VOD evidence.",
    "Why you moved where you moved — intent is never claimed from timeline data."
  ],
  contextNotes: [
    {
      noteType: "matchup",
      title: "Catch-support mirror",
      summary:
        "General guidance: in hook-vs-hook lanes, the support who lands the first grab controls the lane — but Thresh's lantern makes him the better late-game insurance, so surviving lane even is winning it.",
      supportLabel: "knowledge_based",
      known: [],
      inferred: [],
      unknown: ["Enemy intent is not claimed from timeline data."]
    },
    {
      noteType: "build",
      title: "Control ward economy",
      summary:
        "General guidance: 75g control wards before objective spawns are the highest-value purchase on a support at this band; one pre-placed pit ward routinely decides dragon fights.",
      supportLabel: "knowledge_based",
      known: [],
      inferred: [],
      unknown: ["Actual shop decisions beyond item events are not claimed."]
    }
  ],
  mistakeTimeline: [
    {
      windowType: "death",
      startMs: 240_000,
      endMs: 285_000,
      selectionReason: "First blood conceded to a hook in lane while holding unspent gold.",
      evidenceSummary: "Death event at 4:22 to Blitzcrank with 650g unspent at the nearest frame.",
      selected: false
    },
    {
      windowType: "objective_setup",
      startMs: 420_000,
      endMs: 480_000,
      selectionReason:
        "The first dragon at 7:53 was taken uncontested with no ward from you in the prior 90 seconds — the ward deadline before the spawn set the tone for every later objective.",
      evidenceSummary:
        "Enemy infernal dragon at 7:53; your sampled position bot lane; zero subject ward events between 6:23 and 7:53.",
      selected: true
    },
    {
      windowType: "death_before_objective",
      startMs: 1_330_000,
      endMs: 1_400_000,
      selectionReason: "A solo death in the enemy jungle 19 seconds before baron started.",
      evidenceSummary: "Death at 22:51; enemy baron at 23:10 with no allied contest events.",
      selected: false
    }
  ]
};

/* ===================================================================
   Other roles — same structure, leaner sheets.
   =================================================================== */

const jungleSeed: FixtureRoleSeed = {
  role: "jungle",
  matchId: fixtureMatchIdsByRole.jungle,
  champion: "Vi",
  win: false,
  durationSec: 1968,
  playedAt: "2026-06-25T20:41:00.000Z",
  queueId: 420,
  kills: 4,
  deaths: 3,
  assists: 7,
  cs: 177,
  rankBand: "gold_platinum_emerald",
  rankTier: "gold",
  coachingDepth: "moderate_role_pattern_specificity",
  roleTaxonomyKey: "jungle_objective_crossmap_farm_tradeoff",
  habitPatternKey: "jungle_reset_before_spawn_timer",
  windowType: "objective_setup",
  startMs: 1_170_000,
  endMs: 1_215_000,
  selectionReason:
    "The dragon spawn at 20:00 was the highest-swing objective window of the game, and the pathing decision at 19:30 decided whether smite pressure existed for it.",
  verdict:
    "Your clears were clean but your clock was not: starting raptors at 19:30 with dragon spawning at 20:00 meant the biggest fight of the game happened without your smite or your engage. Arrive early to objectives and this game flips.",
  gameSummary:
    "An even first-clear game drifted through a conceded first dragon at 8:04 and an untracked invade death at 13:37. The decisive pattern peaked at 19:30: raptors started as the dragon timer crossed 45 seconds, the fight began at 19:52, and your first contribution landed after the drake was gone. The 27:10 cross-map trade — two camps against three kills and a turret — ended the comeback window.",
  gameDecidingMoment: {
    timestamp: "19:30–20:15",
    title: "Raptors instead of the dragon entrance",
    whatHappened:
      "You started raptors at 19:30 with the dragon spawning at 20:00. The fight began near 19:52; your first damage event arrived after the enemy had secured it.",
    whyItMattered:
      "Objective trades at this band are decided by who arrives with tempo. Losing the drake uncontested also conceded river vision and two waves of mid pressure.",
    betterPlay:
      "Clear raptors before 19:00 or skip them: hold the river entrance from 19:20 with smite up and let the enemy jungler face-check into your team instead."
  },
  topPriorities: [
    {
      title: "Answer the objective timer one camp early",
      why:
        "The 19:30 raptor start before the 20:00 dragon is the clearest cost in this game, and the 8:04 first dragon shows the same pattern — no allied damage events on it at all.",
      howToPractice:
        "When the timer crosses 60 seconds, name your last camp out loud and path to the pit entrance. Bank everything else for after."
    },
    {
      title: "Price invades off tracked timers",
      why:
        "The 13:37 death in the enemy jungle happened with no allied proximity events — an untracked invade that handed over two camps and the next spawn.",
      howToPractice: "Invade only off a seen enemy cross-map play or a numbers ping from a laner; otherwise mirror and hold tempo."
    },
    {
      title: "Do cross-map math before farming away from a brewing fight",
      why:
        "At 27:10 the enemy took a turret and three kills bot side while topside camps were farmed — two camps never pay for that.",
      howToPractice: "When a fight is brewing on the far side, count what is on the table: kills + turret + objective vs your camp gold, then commit either way."
    }
  ],
  laningReview: {
    matchupDynamic:
      "Vi vs Lee Sin is tempo against scaling: Lee Sin clears faster, wins every early duel at levels 2–5, and wants to convert that into invades and gank pressure before your power arrives. Vi's first clear is slower but her level 6 flips the game — the ultimate is a point-and-click engage his early lead has no answer to. Every minute before 6 is his window; every coordinated fight after 6 is yours.",
    earlyGamePlan:
      "Plan the early game around never dueling him: mirror his start from the opposite side, contest the 3:15 scuttle only when your nearby lanes have priority (without it, back off — he simply wins the 1v1), and answer his ganks map-wide rather than jungle-wide: when he shows on one side, take the opposite camps or a plate instead of meeting him in the river. Track him from his first appearance and path opposite until 6 — then start forcing dragon and herald fights where your ultimate picks the first target.",
    howYouPlayedIt:
      "The opening was on plan: a mirrored first clear, the 3:10 scuttle taken with priority behind it, and the 5:45 topside gank converted without a death. It unraveled at the timers, not the duels — the 8:04 first dragon died to nobody (no allied damage events, nothing taken elsewhere in trade), the 13:37 death was an untracked invade into his jungle, and at 19:30 raptors were started as the second dragon's timer crossed 0:30, so the game's biggest fight began at 19:52 without your smite or your engage.",
    biggestLaningFix:
      "Fix the objective clock, not the fighting: when a dragon or herald timer crosses 60 seconds, the pit entrance IS your next camp — finish or drop what you are doing and arrive early with smite up. Arriving 30 seconds early with vision beats arriving 5 seconds late with two extra camps, and with Vi's ultimate in the kit, the early arrival usually decides the whole fight."
  },
  midLateReview:
    "The 13:37 invade death and the 19:30 raptor decision are the same mistake wearing two costumes: farming impulses beating map timers. The 24:00 herald-side pick you engaged shows what happens when Vi arrives early — instant tempo. The 27:10 cross-map trade ended it.",
  roleSpecificFocus: "Objective clock, tracked invades, cross-map trades",
  roleSpecificNotes: [
    "Set your personal timer 60 seconds ahead of every dragon/baron spawn: last camp, then entrance.",
    "Track the enemy jungler by his first appearance and mirror until proven ahead — invades without info are coin flips priced against you.",
    "Vi's engage wants fog and full cooldowns: arriving early is not optional, it is the champion's kit."
  ],
  matchupGuidance:
    "Against faster-clearing junglers, Vi generally wants to trade the third camp for early river presence rather than racing full clears she cannot win; her ganks are her income multiplier, not her camps.",
  buildGuidance:
    "General guidance: completing the first item before the second dragon matters less than hitting level 6 with smite advantage for it; an early control ward on the spawning pit out-values 300g of camp gold.",
  positiveNotes: [
    "First clear tracked the enemy start and stayed safe — the kill and camp timings show a clean, on-tempo opening.",
    "The 5:45 topside gank converted a lane lead without a death, and the 24:00 pick shows your engage timing works when you arrive early."
  ],
  improvementText:
    "Path toward the spawning objective one camp earlier and bank the last camp for after the setup resolves.",
  habitText:
    "For the next 3 ranked games as jungle: when the objective timer crosses 60 seconds, finish or skip the current camp and be at the pit entrance with smite pressure by 0:30.",
  habitCue: "The objective timer crosses 60 seconds and you are about to start a new camp.",
  knowledgeBasedNotes: [
    "A jungler who arrives 30 seconds early with vision beats one who arrives 5 seconds late with full camps.",
    "Objective tempo compounds: each secured dragon makes the next setup cheaper."
  ],
  minuteNotes: [
    {
      minute: 3,
      timestamp: "3:10",
      category: "combat",
      severity: "good",
      observation:
        "Scuttle trade at 3:10 went your way off the mirrored first clear, taken while your nearby lanes had shoved for priority.",
      whyItMatters:
        "Raw, Vi does not win the scuttle 1v1 against Lee Sin — you won this one because you arrived with lane priority behind you, which turns the crab from his stat check into your numbers check.",
      betterPlay:
        "Gate every scuttle contest on that priority check: lanes pushing your way, take it; lanes crashed against you, concede it and take the opposite crab or a camp instead.",
      expectedOutcome:
        "You keep collecting free tempo in a matchup that says you should lose it, without ever gifting Lee Sin the duel he is built for."
    },
    {
      minute: 5,
      timestamp: "5:45",
      category: "combat",
      severity: "good",
      observation:
        "Topside gank at 5:45 converted into a kill for your laner with no death taken.",
      whyItMatters:
        "Every precondition was checked before you committed: lane pushed toward you, level edge, full HP. That checklist is what separates a gank from a coin flip — and ganks are Vi's income multiplier, because her camps alone never out-farm Lee Sin's clear speed.",
      betterPlay:
        "Reuse the exact checklist on every gank: wave position, level edge, HP state — three yes answers or you keep farming toward 6.",
      expectedOutcome:
        "Your ganks keep converting at a high rate, which is precisely how a slower-clearing jungler beats a faster one."
    },
    {
      minute: 8,
      timestamp: "8:04",
      category: "objective",
      severity: "major",
      observation:
        "The enemy took the first dragon at 8:04 with zero allied damage events on it — and no trade taken anywhere else on the map in exchange.",
      whyItMatters:
        "Concessions are a legitimate tool; free concessions are not. A dragon given up while you gain nothing topside is a pure gift of stats and tempo — and dragon spawn times are visible from champion select, so being cross-map at the spawn is a planning failure a full minute in the making.",
      betterPlay:
        "If you choose to skip a dragon, invoice it: herald damage, plates, or an invade with numbers taken during the same 30 seconds. Otherwise path bot at timer-minus-60 and hold the entrance with smite even if no fight happens.",
      expectedOutcome:
        "Every objective becomes either contested or paid for — the enemy stops banking free stat leads off a clock you can read."
    },
    {
      minute: 13,
      timestamp: "13:37",
      category: "death",
      severity: "major",
      observation:
        "Died at 13:37 alone in the enemy jungle with no allied proximity events — an invade taken with no information on Lee Sin's position.",
      whyItMatters:
        "An untracked invade into a duelist's jungle is a coin flip priced against you: he wins the 1v1 if he is there, his laners collapse faster than yours in his own quadrant, and this one handed over two camps plus the setup for the next dragon. Information is what turns invades from gambles into collections.",
      betterPlay:
        "Invade only off knowledge: Lee Sin shown on the opposite side of the map, a numbers ping from a laner holding priority, or a ward line confirming the quadrant is empty.",
      expectedOutcome:
        "Your invades keep their upside and lose their downside — camps taken when the jungle is provably empty, and no more deaths gifted to a duel the matchup says you lose."
    },
    {
      minute: 19,
      timestamp: "19:30",
      category: "tempo",
      severity: "critical",
      observation:
        "Raptors started at 19:30 with the dragon spawning at 20:00; the fight began at 19:52 and your first damage event landed after the drake was secured.",
      whyItMatters:
        "This is the game-deciding decision. Objective fights at this rank are decided by who arrives first with cooldowns and smite — a Vi who arrives early picks the fight's first target with her ultimate; a Vi who arrives late does not exist in the fight at all. One camp of gold traded away smite pressure, your engage, and the drake.",
      betterPlay:
        "The 60-second rule: when the objective timer crosses 1:00, name your final camp out loud; by 0:30 be holding the pit entrance with smite up — and let THEM face-check YOUR team instead.",
      expectedOutcome:
        "The fight's starting conditions flip: 19:52 begins on your ultimate hitting their carry instead of ending before you arrive."
    },
    {
      minute: 24,
      timestamp: "24:00",
      category: "combat",
      severity: "good",
      observation:
        "Early arrival to the herald-side pick at 24:00 — your engage started the fight on your terms.",
      whyItMatters:
        "Proof of the pattern: when Vi arrives before the fight exists, her ultimate turns presence into a pick. Same champion, same map — the only variable that changed from 19:30 is when you left the camp.",
      betterPlay:
        "Treat this minute as the template for every remaining objective: arrive early, engage first, let the fight happen around your target selection.",
      expectedOutcome:
        "Fights repeatedly start five-on-four around your engage — the exact win condition Vi is picked for."
    },
    {
      minute: 27,
      timestamp: "27:10",
      category: "tempo",
      severity: "major",
      observation:
        "While topside camps were being farmed, the enemy took a turret and three kills bot side at 27:10.",
      whyItMatters:
        "Cross-map trades have a price sheet: two camps is roughly 180g and a little XP; three kills and a turret is over 1,500g plus map control. Farming through a brewing fight is not discipline — it is selling your team's fight at a tenth of its value.",
      betterPlay:
        "When a fight is brewing on the far side, do the arithmetic out loud — kills plus turret plus objective on their ledger versus your camps — then either start walking early or commit the other way for something equally large (their base, baron).",
      expectedOutcome:
        "You stop losing 1,500g trades for 180g, and 'farming while the game happens' leaves your play entirely."
    }
  ],
  notebook: {
    subjectChampion: "Vi",
    subjectRole: "jungle",
    laneOpponentChampion: "Lee Sin",
    durationSec: 1968,
    goldDiffAnchors: [
      [0, 0],
      [4, 80],
      [8, -60],
      [14, -450],
      [20, -900],
      [27, -1400],
      [33, -2100]
    ],
    csPerMinute: 5.4,
    factsByMinute: {
      3: [[190, "combat", "Killed the scuttle crab side skirmish trade — assisted killing Lee Sin's scuttle contest in the top river (Baron side)."]],
      5: [[345, "combat", "Assisted killing Renekton in the top lane."]],
      8: [[484, "objective", "The enemy team took infernal dragon — your sampled position was own jungle (top side)."]],
      13: [[817, "death", "Died to Lee Sin (solo kill for them) in the enemy jungle (bot side)."]],
      19: [[1187, "tempo", "Sampled position own jungle (bot side) as the dragon timer crossed 0:30.", "inferred"]],
      20: [[1192, "objective", "The enemy team took mountain dragon — your sampled position was own jungle (bot side)."]],
      24: [[1440, "combat", "Killed Orianna in the top river (Baron side) with 2 teammates."]],
      27: [[1630, "objective", "Your team lost a bot lane tower."]],
      32: [[1950, "general", "Game ended at 32:48 — defeat."]]
    },
    patterns: [
      {
        key: "deaths",
        summary: "3 deaths total, 1 before 14:00 — the untracked invade at 13:37 in the enemy jungle."
      },
      {
        key: "objectives",
        summary:
          "6 major objectives: your team took 2, the enemy took 4. You were credited on both team objectives; both conceded dragons (8:04, 20:00) show no allied damage events."
      },
      {
        key: "cs",
        summary: "CS checkpoints — 5 min: 24, 10 min: 52, 15 min: 84, 20 min: 118."
      },
      {
        key: "kill_participation",
        summary: "You finished with 4 kills + 7 assists across 16 team kills — 69% kill participation."
      }
    ]
  },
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
    }
  ],
  mistakeTimeline: [
    {
      windowType: "objective_setup",
      startMs: 465_000,
      endMs: 500_000,
      selectionReason: "First dragon spawned while the jungle path was topside.",
      evidenceSummary: "Dragon taken by the enemy team at 08:04 with no allied damage events on it.",
      selected: false
    },
    {
      windowType: "objective_setup",
      startMs: 1_170_000,
      endMs: 1_215_000,
      selectionReason:
        "The dragon spawn at 20:00 was the highest-swing objective window of the game, and the pathing decision at 19:30 decided whether smite pressure existed for it.",
      evidenceSummary:
        "Raptor camp start at 19:30 and dragon fight events beginning at 19:52 without your smite present.",
      selected: true
    }
  ]
};

const topSeed: FixtureRoleSeed = {
  role: "top",
  matchId: fixtureMatchIdsByRole.top,
  champion: "Malphite",
  win: true,
  durationSec: 1815,
  playedAt: "2026-06-24T19:12:00.000Z",
  queueId: 440,
  kills: 3,
  deaths: 2,
  assists: 9,
  cs: 194,
  rankBand: "iron_bronze_silver",
  rankTier: "silver",
  coachingDepth: "single_fundamental_plain_language",
  roleTaxonomyKey: "top_side_lane_pressure_objective_timing",
  habitPatternKey: "top_reset_or_hover_before_objective",
  windowType: "reset",
  startMs: 850_000,
  endMs: 895_000,
  selectionReason:
    "The recall at 14:10 was the last safe reset before the second Rift Herald spawn, and the Teleport decision inside it shaped the next two minutes.",
  verdict:
    "You won this game, and you can win it more comfortably: the trades and recalls were fine, but twice you walked back to lane with Teleport in your pocket while the map needed you. Decide walk-or-Teleport before every recall ends.",
  gameSummary:
    "An even lane with one avoidable death at 6:31 turned into a win through teamfighting. The pattern to fix sits in the middle: the 14:10 recall before Herald with Teleport unused, and the late arrival to the 24:34 mid fight. Both times the wave and the map asked different things and the wave won.",
  gameDecidingMoment: {
    timestamp: "14:10–14:55",
    title: "Reset without a Teleport plan before Herald",
    whatHappened:
      "You recalled at 14:10 after shoving the wave, walked back toward lane, and the Herald fight started at 14:41 with your Teleport still available.",
    whyItMattered:
      "Herald windows decide early top-side map pressure. Walking meant the team played the trade a member down while your wave died anyway.",
    betterPlay:
      "Finish the reset, hover the Herald side, and keep Teleport for the play or for catching the returning wave — whichever the timer demands."
  },
  topPriorities: [
    {
      title: "Decide walk-or-Teleport before the recall ends",
      why: "At 14:10 (Herald) and again at 24:10 (mid fight) you walked while holding Teleport; both fights started within 40 seconds of your recall.",
      howToPractice: "During every base after 14:00, hover the map before you leave the fountain and say the plan: walk, or hold TP for the fight."
    },
    {
      title: "Leave trades one auto earlier",
      why: "The 6:31 death came from the second extended trade in a row with no reset between — one auto less and you keep the freeze instead of gifting a plate.",
      howToPractice: "When your HP crosses half, finish the current exchange and step back — count the autos out loud if it helps."
    },
    {
      title: "Catch the wave after resets",
      why: "Two waves died at your tower between 10:12 and 10:39 during a base — a full component of gold at that stage.",
      howToPractice: "Time recalls right after you shove, and walk back on the path that meets the returning wave."
    }
  ],
  laningReview: {
    matchupDynamic:
      "Malphite vs Darius is a lane you survive before you win. Darius wins every extended trade from level 1 — five bleed stacks plus the healing on his Q means any exchange longer than a few seconds is mathematically his — and his pull turns small spacing errors into all-ins. Malphite's counter-pressure is ranged and patient: Q poke costs him nothing to answer, your passive shield and armor blunt his damage as components come in, and by one armor item plus level 9 the lane flips — he can no longer kill you, and every Q you land from then on is a free trade toward a teamfight ultimate he cannot match.",
    earlyGamePlan:
      "The plan is short trades and wave position. Trade in one motion — Q from max range, step back — and never exchange autos inside his pull range while he holds stacks. Keep the wave on your side of the lane: last-hit only through the first waves, let him push, and hold the wave just outside your tower where his pull threatens nothing, his overextension invites ganks, and your losing matchup quietly becomes a farming lane. Cap every exchange at two actions and leave one auto 'too early' every time — the bleed math punishes the third action. Spend Teleport on returning to a big wave or making a map play, never on repairing a death that spacing should have prevented.",
    howYouPlayedIt:
      "Your trade shape was on plan until 6:31 — that death came from taking a second extended exchange with no reset between, exactly the trade length five bleed stacks is built to win, and it cost the 7:05 plate and a −380g hole on top of the death itself. Recall timing was genuinely good all lane — you matched his resets and were never frozen out — but the 10:12–10:39 stretch shows the missing half of that skill: two waves died to your tower during the base because the return path did not meet the wave. From 14:00 the lane became about Teleport discipline, covered in the mid-game review.",
    biggestLaningFix:
      "Cap every trade at one exchange until his pull is down or your armor component is in: Q, step out, let the bleed fall off, repeat. One auto less per trade is the entire matchup — it keeps you above the all-in threshold, keeps his kill pressure theoretical, and keeps the wave sitting in the freeze spot outside your tower where he cannot punish you for existing."
  },
  midLateReview:
    "From 14:00 the game was about Teleport discipline. The 14:41 Herald fight and the 24:34 mid fight both started while you held TP and walked. Your front-lining in the fights you did reach won the game — arrive on time and they get easier.",
  roleSpecificFocus: "Wave-and-Teleport tempo",
  roleSpecificNotes: [
    "After 14:00, every recall is a Teleport decision: name the plan before leaving base.",
    "A held Teleport is map pressure even when never cast — but only if you hover where it threatens.",
    "Trade exits: leave one auto early when the wave is neutral; the freeze is worth more than the last hit."
  ],
  matchupGuidance:
    "Into short-trade bullies at this band, tanks like Malphite usually want to trade only when the wave protects them and to save sums for objective timers rather than lane duels.",
  buildGuidance:
    "Armor-first component timing matters more than a fast full item in this band; a Bramble or cloth-armor buy before a hard AD matchup smooths the exact reset window reviewed here.",
  positiveNotes: [
    "Recall timings matched the enemy resets all lane — you were never frozen out.",
    "Your front-line positioning in the fights you reached was the reason the game closed."
  ],
  improvementText:
    "Pick the Teleport plan before the recall finishes, not after the wave has already crashed into your tower.",
  habitText:
    "For the next 3 ranked games as top: before every recall after 14:00, decide first — walk back to lane, or hold Teleport for the objective side.",
  habitCue: "You just pressed B after shoving the top wave and an objective spawns within a minute.",
  knowledgeBasedNotes: [
    "One-item tanks turn objective fights with crowd control, not with side-lane damage.",
    "A held Teleport is map pressure even when it is never cast."
  ],
  minuteNotes: [
    {
      minute: 2,
      timestamp: "2:08",
      category: "level",
      severity: "info",
      observation:
        "Darius reached level 3 at 2:08 with the wave leaning his way — his bleed-stack trades come fully online here.",
      whyItMatters:
        "Quiet read, one adjustment: from level 3 his kill threat in extended exchanges is real, so this is the minute your one-motion trade rule starts paying rent.",
      betterPlay: "",
      expectedOutcome: ""
    },
    {
      minute: 6,
      timestamp: "6:31",
      category: "death",
      severity: "major",
      observation:
        "Died to Darius at 6:31 after taking two extended trades in a row with no reset between them — you entered the second exchange still carrying the first one's damage.",
      whyItMatters:
        "Extended trades are the one thing Malphite cannot take in this matchup: every second inside his range stacks the bleed, and five stacks plus his Q healing makes any long exchange mathematically his. Starting a second one before healing the first handed him the all-in his whole kit is designed around — and the death gifted him the wave, which became the 7:05 plate.",
      betterPlay:
        "Trade in one motion only: Q from max range, at most one auto if his pull is down, then step back and let the bleed fall off. When your HP crosses half, the exchange is over — leave one auto early, every time.",
      expectedOutcome:
        "You stay above the all-in threshold all lane, his kill pressure stays theoretical, and the wave keeps sitting in your freeze spot instead of bouncing off a death — the exact lane state this matchup is survived with."
    },
    {
      minute: 10,
      timestamp: "10:12",
      category: "wave",
      severity: "minor",
      observation:
        "Two waves died to your tower between 10:12 and 10:39 while you were basing.",
      whyItMatters:
        "A base timed against the wave costs more than the shop gains: two crashed waves is roughly a component of gold plus most of a level of XP at this stage — quietly a bigger loss than the 6:31 death.",
      betterPlay:
        "Shove the wave into his tower first, then recall — the wave walks back toward you while you shop — and return along the path that meets it instead of the straight lane walk.",
      expectedOutcome:
        "Resets become free: you come back with the item AND the wave, instead of paying for the shop a second time in minions."
    },
    {
      minute: 14,
      timestamp: "14:10",
      category: "tempo",
      severity: "critical",
      observation:
        "Recall at 14:10 after shoving, walk back toward lane, and the Herald fight started at 14:41 with your Teleport still available.",
      whyItMatters:
        "This is the map cost of an undecided recall: Herald windows decide early top-side pressure, and walking meant your team played the fight a member down while the wave you walked back for died anyway. A held Teleport is only map pressure if you stand somewhere it threatens.",
      betterPlay:
        "Before every recall ends after 14:00, say the plan out loud: 'walk' or 'hold TP for the play'. With an objective spawning inside the next minute, the answer is hover the objective side and keep Teleport for the fight or for catching the returning wave — whichever the timer demands.",
      expectedOutcome:
        "Your team fights Herald five-on-five with your frontline arriving on time — or you lose nothing and catch the wave by TP. Either branch beats walking."
    },
    {
      minute: 17,
      timestamp: "17:21",
      category: "objective",
      severity: "good",
      observation:
        "Your team took the cloud dragon at 17:21 while you held the top wave — the map trade worked without you leaving lane.",
      whyItMatters:
        "Side-lane pressure paying for an objective across the map is exactly how a winning top laner helps without walking: Darius could not leave you, so your team played 4v4 at the pit with the better setup.",
      betterPlay:
        "Keep pairing your strongest shove timings with your team's objective timers — push hard as the spawn approaches so the enemy top laner has to choose between the wave and the fight.",
      expectedOutcome:
        "Objectives keep falling on your side of the map trade while you bank a lane you were never supposed to win early."
    },
    {
      minute: 24,
      timestamp: "24:34",
      category: "positioning",
      severity: "major",
      observation:
        "The mid fight began at 24:34; your first combat event is at 24:58 — a 24-second late arrival from the side lane, again holding Teleport.",
      whyItMatters:
        "Twenty-four seconds is a whole teamfight at this stage, and Malphite's entire mid-game value is the opening ultimate: arriving after the fight starts converts your best tool into cleanup duty. The side wave you stayed for was worth a fraction of the fight it cost.",
      betterPlay:
        "Start walking when a fight becomes likely — both teams posturing on the same screen — not when it starts. Or spend the Teleport you are holding: a likely fight plus TP in pocket is exactly what the summoner exists for.",
      expectedOutcome:
        "Your ultimate opens the fight instead of missing it — and as 27:40 proved one engage later, that is the whole game with this champion."
    },
    {
      minute: 27,
      timestamp: "27:40",
      category: "combat",
      severity: "good",
      observation: "Your engage at 27:40 started the fight that broke the enemy base open.",
      whyItMatters:
        "This is the payoff pattern and the proof in the same game: on-time arrival plus first engage is what Malphite is picked for — the player who was 24 seconds late at 24:34 won the game here by being present when the window opened.",
      betterPlay:
        "Bottle the sequence: posturing starts, you are already walking, your ultimate picks the fight's shape. Repeat it at every remaining objective and siege.",
      expectedOutcome:
        "Fights keep starting on your terms with their carries clumped — the win condition you locked in at champion select."
    }
  ],
  notebook: {
    subjectChampion: "Malphite",
    subjectRole: "top",
    laneOpponentChampion: "Darius",
    durationSec: 1815,
    goldDiffAnchors: [
      [0, 0],
      [6, -80],
      [7, -380],
      [11, -520],
      [15, -300],
      [22, 150],
      [30, 900]
    ],
    csPerMinute: 6.4,
    factsByMinute: {
      2: [[128, "level", "Lane opponent (Darius) reached level 3."]],
      6: [[391, "death", "Died to Darius (solo kill for them) in the top lane."]],
      7: [[425, "wave", "Your team lost a top lane turret plate."]],
      10: [[612, "reset", "Shopping trip: item purchases recorded this minute (reset inferred from purchase timing).", "inferred"]],
      14: [
        [850, "reset", "Shopping trip: item purchases recorded this minute (reset inferred from purchase timing).", "inferred"],
        [881, "objective", "The enemy team took rift herald — your sampled position was top lane."]
      ],
      17: [[1041, "objective", "Your team took cloud dragon — your sampled position was top lane."]],
      24: [[1498, "combat", "Assisted killing Orianna in the mid lane."]],
      27: [[1660, "combat", "Killed Ezreal in the mid lane with 2 teammates."]],
      30: [[1815, "general", "Game ended at 30:15 — victory."]]
    },
    patterns: [
      { key: "deaths", summary: "2 deaths total, 1 before 14:00 — the extended-trade death at 6:31." },
      {
        key: "objectives",
        summary: "5 major objectives: your team took 3, the enemy took 2. Your sampled position was top lane for both conceded ones."
      },
      { key: "cs", summary: "CS checkpoints — 5 min: 34, 10 min: 62, 15 min: 96, 20 min: 128." },
      { key: "kill_participation", summary: "You finished with 3 kills + 9 assists across 21 team kills — 57% kill participation." }
    ]
  },
  known: [
    "Recall timing at 14:10 and the Herald fight start at 14:41 come from timeline events.",
    "Teleport stayed unused through the reviewed window."
  ],
  inferred: ["The wave likely crashed before you returned, based on lane event timing gaps."],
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
    }
  ],
  mistakeTimeline: [
    {
      windowType: "death",
      startMs: 372_000,
      endMs: 400_000,
      selectionReason: "First death of the lane came from an extended trade with no exit plan.",
      evidenceSummary: "Death event at 06:31 after two extended trades with no recall gap in between.",
      selected: false
    },
    {
      windowType: "reset",
      startMs: 850_000,
      endMs: 895_000,
      selectionReason:
        "The recall at 14:10 was the last safe reset before the second Rift Herald spawn, and the Teleport decision inside it shaped the next two minutes.",
      evidenceSummary:
        "Recall at 14:10, walk-back path events, and the Herald fight starting at 14:41 with Teleport unused.",
      selected: true
    }
  ]
};

const midSeed: FixtureRoleSeed = {
  role: "mid",
  matchId: fixtureMatchIdsByRole.mid,
  champion: "Ahri",
  win: true,
  durationSec: 2104,
  playedAt: "2026-06-26T18:22:00.000Z",
  queueId: 420,
  kills: 7,
  deaths: 3,
  assists: 8,
  cs: 284,
  rankBand: "diamond_master",
  rankTier: "diamond",
  coachingDepth: "high_precision_tempo_reasoning",
  roleTaxonomyKey: "mid_tempo_river_control",
  habitPatternKey: "mid_shove_before_roam",
  windowType: "major_swing",
  startMs: 1_080_000,
  endMs: 1_140_000,
  selectionReason:
    "The 18:00–19:00 minute shows a 1,900g team-gold swing against you that started from a roam taken on a frozen wave.",
  verdict:
    "High-tempo game with one expensive habit: roaming off wave states that don't pay for it. The 18:04 roam on a frozen wave cost the wave, the plates and a 1,900g swing. Shove first, then move — your picks at 9:41 and 21:15 show how well it works when the wave leads the way.",
  gameSummary:
    "You controlled lane and river through the first ten minutes, converting shoved waves into the 9:41 river pick. Mid game wobbled once — the 18:04 roam off a frozen wave fed a counter-push worth 1,900g — before your 21:15 pick and clean baron setup at 26:30 closed it.",
  gameDecidingMoment: {
    timestamp: "18:04–19:00",
    title: "Roam off a frozen wave",
    whatHappened:
      "You left lane at 18:04 with the wave frozen near your tower. The roam produced no kill or assist; the enemy mid shoved, took the plate, and the minute's team-gold swing hit −1,900g.",
    whyItMattered:
      "At this rank, roams are priced by wave state: a frozen wave means everything you leave behind is collected by the opponent — the swing was the largest of the game.",
    betterPlay:
      "Shove the freeze out first, even if it telegraphs the roam. A crashed wave turns the same roam from a gamble into a free look."
  },
  topPriorities: [
    {
      title: "Shove before every roam",
      why: "The 18:04 roam on a frozen wave produced the game's largest negative swing (−1,900g); the 9:41 and 21:15 picks — both after crashes — produced its largest positive ones.",
      howToPractice: "Rule for three games: no roam unless the wave is crashing or crashed. Track exceptions post-game."
    },
    {
      title: "Cover river vision on your own roam paths",
      why: "Your 12:20 death came in a river you had just walked without sweeping — the path you roam is the path they collapse through.",
      howToPractice: "Carry a control ward on the first mid-game reset and place it on your favorite roam path, not just the pit."
    }
  ],
  laningReview: {
    matchupDynamic:
      "Ahri vs Orianna is a pick champion against a control mage: Orianna wins the shove war and the sustained-poke minute — her ball damage through the wave costs her nothing — and her level-6 Shockwave out-bursts anything you have in a straight clumped exchange. Ahri wins moments instead: charm angles out of fog, level-6 pick threat, and any second Orianna stands without the ball between you. Neither side kills the other through a healthy lane; someone has to donate a spike window first.",
    earlyGamePlan:
      "Play the lane on wave tempo: match her shove from range with W+Q so she never banks free plates or roam priority, hit level 6 off a healthy wave, and manufacture your moments through fog — crash the wave first, THEN move to river or her flank with charm up, so every pick attempt is pre-paid by a wave she has to catch under tower. Respect her 6 window even from ahead: give a wave of space when she spikes first. Deny her free poke by standing outside the minion line her ball travels through.",
    howYouPlayedIt:
      "Dominant early execution: CS +10 by 10:00 while holding river priority, and the 9:41 river pick came directly off a crashed third wave — the exact crash-then-move template this matchup rewards. Two flags: the 5:30 minute (480 champion damage taken versus 130 dealt) was her level-6 window biting even from ahead, and the 12:20 death came from walking your own roam path without sweeping it. The expensive echo came at 18:04 — the roam taken off a frozen wave that fed a −1,900g minute.",
    biggestLaningFix:
      "Price every roam by the wave state before you take it: crashing or crashed, go; frozen or pushing toward you, shove first even if it telegraphs the move. Your own game is the proof — both picks (9:41 and 21:15) came off crashed waves, and the one frozen-wave roam produced the largest single swing against you in the match."
  },
  midLateReview:
    "Outside the 18:04 roam, your mid game was tempo-correct: the 21:15 pick reopened the map and the 26:30 baron setup — ward line first, fight second — was the cleanest sequence of the game. Keep late roams priced by wave state exactly like lane ones.",
  roleSpecificFocus: "Wave-first tempo and river control",
  roleSpecificNotes: [
    "Your roam license is the wave: crashing or crashed, never frozen.",
    "Sweep the river path you personally roam through — it is the collapse line aimed at you.",
    "Ahri's pick pattern works when charm starts from fog created by a shoved wave; the notebook's two best minutes both follow that shape."
  ],
  matchupGuidance:
    "Into control mages, Ahri generally wants to hit level 6 off a healthy wave and play pick-angles through fog rather than straight lane all-ins; respect their 6 window even from ahead.",
  buildGuidance:
    "General guidance: at this band, the first completed item timing decides the 14:00–18:00 roam windows — plan resets so component gold never sits idle past a spawn timer.",
  positiveNotes: [
    "The crash-then-move pattern produced both the 9:41 and 21:15 picks — that is the exact tempo this role wants.",
    "Baron setup at 26:30 was vision-first and clean.",
    "CS control: +10 at 10:00 while holding river priority."
  ],
  improvementText: "Shove the wave out before roaming — frozen-wave roams pay the opponent.",
  habitText:
    "For the next 3 ranked games as mid: before every roam, crash the wave (or confirm it is crashing) — no exceptions, and count each exception you catch yourself making.",
  habitCue: "You feel the roam impulse while the wave sits frozen near your tower.",
  knowledgeBasedNotes: [
    "Roams are purchases: the wave state is the price tag.",
    "River control decays in about 90 seconds — refresh vision on the same cadence as your roam timers."
  ],
  minuteNotes: [
    {
      minute: 5,
      timestamp: "5:30",
      category: "trading",
      severity: "minor",
      observation:
        "You took 480 champion damage in this minute while dealing 130, right as Orianna hit level 6 ahead of you.",
      whyItMatters:
        "Control mages convert their level 6 faster than pick champions: Shockwave plus ball poke through a clumped wave out-bursts anything Ahri holds at even items — the CS lead you had did not change that math, and the HP you gave up closed your own trade windows for the next two waves.",
      betterPlay:
        "When the enemy mid hits 6 first, buy the window off on purpose: farm with W+Q from range, hold charm as the defensive answer, and rejoin the trade war only at level parity or with your jungler nearby.",
      expectedOutcome:
        "Her strongest window passes without a dent in you, and your own 6 arrives with the HP to actually cash it in."
    },
    {
      minute: 9,
      timestamp: "9:41",
      category: "roam",
      severity: "good",
      observation:
        "River pick at 9:41 taken directly off a crashed third wave — kill credited, zero CS lost during the trip.",
      whyItMatters:
        "This is the crash-then-move template executed exactly: the crashed wave paid for your absence, fog paid for the charm angle, and Orianna's options were reduced to losing the wave under tower or losing the river two-versus-one.",
      betterPlay:
        "Keep this exact ordering for every pick attempt: crash, confirm the wave is walking to her tower, then move through fog with charm up.",
      expectedOutcome:
        "Every roam either lands a pick or costs nothing — the wave insurance removes the losing branch entirely."
    },
    {
      minute: 12,
      timestamp: "12:20",
      category: "death",
      severity: "major",
      observation:
        "Died at 12:20 in the top river, collapsed on through the exact path you had roamed twice — and never swept.",
      whyItMatters:
        "The paths you personally use are the paths the enemy wards first: your own roam pattern becomes the collapse line aimed back at you. Walking it dark turned your best habit — river presence — into their setup.",
      betterPlay:
        "Sweep or control-ward your own favorite roam path on the first mid-game reset, and vary the approach angle after any successful pick — the enemy adapts to the path that just killed them.",
      expectedOutcome:
        "Your roam game keeps its upside while the counter-pick the enemy is building around your habits never finds you."
    },
    {
      minute: 18,
      timestamp: "18:04",
      category: "roam",
      severity: "critical",
      observation:
        "Left lane at 18:04 with the wave frozen near your tower; the roam produced nothing, the enemy mid shoved and took the plate at 18:48, and the minute's team-gold swing hit −1,900g.",
      whyItMatters:
        "A frozen wave is the most expensive possible moment to roam: everything you leave behind — the frozen wave, the plate, the XP — is collected in full by the opponent, and this roam had no payoff to offset any of it. It was the largest single swing of the game, and its price was fixed before you took the first step.",
      betterPlay:
        "Shove the freeze out first, every time, even when it telegraphs the roam. A telegraphed roam off a crashed wave costs nothing; a surprise roam off a frozen wave costs exactly what this one cost.",
      expectedOutcome:
        "Your worst-case roam becomes 'nothing happened' instead of '−1,900g' — while the picks you do land keep their full value."
    },
    {
      minute: 21,
      timestamp: "21:15",
      category: "roam",
      severity: "good",
      observation: "Pick at 21:15 after crashing mid first — the map reopened off the back of it.",
      whyItMatters:
        "The 9:41 lesson running again in the mid game: wave crashed, fog approach, charm angle. Mid-game roams are priced by wave state exactly like laning ones — the pattern scales.",
      betterPlay:
        "Keep gating pick attempts on the crashed wave as sieges form; it is the same license check at every stage of the game.",
      expectedOutcome:
        "Picks keep reopening the map at zero wave cost — which is Ahri's entire mid-game job description."
    },
    {
      minute: 26,
      timestamp: "26:30",
      category: "objective",
      severity: "good",
      observation:
        "Baron secured at 26:30, set up vision-first: ward line placed, then the commit, uncontested finish.",
      whyItMatters:
        "Your cleanest macro sequence — the ordering is what made it uncontestable: with the vision line established first, the enemy's only options were face-checking into five people or conceding.",
      betterPlay:
        "Repeat the ordering at every buff and elder: establish the vision line first, commit second, never both at once.",
      expectedOutcome:
        "Objective attempts stop being coin flips on enemy arrival — they either fight into your vision or you take it free."
    }
  ],
  notebook: {
    subjectChampion: "Ahri",
    subjectRole: "mid",
    laneOpponentChampion: "Orianna",
    durationSec: 2104,
    goldDiffAnchors: [
      [0, 0],
      [5, 150],
      [10, 550],
      [14, 700],
      [18, 750],
      [19, 250],
      [22, 800],
      [30, 1600],
      [35, 2100]
    ],
    csPerMinute: 8.1,
    factsByMinute: {
      5: [[330, "trading", "Trade damage this minute: you 130, Orianna 480 — heavily against you.", "inferred"]],
      9: [[581, "combat", "Killed Orianna in the mid lane (solo) — river pick off a crashed wave."]],
      12: [[740, "death", "Died to Lee Sin (+1 assisting) in the top river (Baron side)."]],
      14: [[850, "objective", "Your team took rift herald — you were credited on it."]],
      18: [
        [1084, "roam", "Sampled position away from mid lane: bot lane (roam or rotation in progress).", "inferred"],
        [1128, "wave", "Your team lost a mid lane turret plate."]
      ],
      21: [[1275, "combat", "Killed Ezreal in the enemy jungle (bot side) with 1 teammate."]],
      26: [[1590, "objective", "Your team took baron — you were credited on it."]],
      35: [[2104, "general", "Game ended at 35:04 — victory."]]
    },
    patterns: [
      {
        key: "trading",
        summary:
          "Laning-phase trade pressure: you out-damaged Orianna in 6 minutes, she out-damaged you in 2. Worst trade minute: minute 5 (you 130 vs her 480)."
      },
      { key: "deaths", summary: "3 deaths total, 1 before 14:00 — the unswept river path at 12:20." },
      {
        key: "roams",
        summary:
          "4 sampled roam windows: 9:00 (kill), 18:00 (no outcome, −1,900g swing minute), 21:00 (kill), 24:00 (ward cover)."
      },
      { key: "cs", summary: "CS checkpoints — 5 min: 42, 10 min: 84, 15 min: 121, 20 min: 158." },
      { key: "kill_participation", summary: "You finished with 7 kills + 8 assists across 22 team kills — 68% kill participation." }
    ]
  },
  known: [
    "The 18:04 roam window, the plate loss and the −1,900g minute swing come from timeline frames and events.",
    "Both picks (9:41, 21:15) follow recorded wave-crash timings."
  ],
  inferred: ["Wave states are inferred from minion-death timing and position samples, not observed directly."],
  unknown: ["Exact wave counts and enemy vision lines require replay or VOD evidence."],
  contextNotes: [
    {
      noteType: "matchup",
      title: "Control-mage tempo",
      summary:
        "General guidance: pick champions beat control mages through fog angles off shoved waves, not through frozen-lane all-ins.",
      supportLabel: "knowledge_based",
      known: [],
      inferred: [],
      unknown: ["Enemy intent is not claimed from timeline data."]
    }
  ],
  mistakeTimeline: [
    {
      windowType: "major_swing",
      startMs: 1_080_000,
      endMs: 1_140_000,
      selectionReason:
        "The 18:00–19:00 minute shows a 1,900g team-gold swing against you that started from a roam taken on a frozen wave.",
      evidenceSummary: "Roam position sample at 18:04, plate loss at 18:48, −1,900g team-gold delta across the minute.",
      selected: true
    }
  ]
};

const adcSeed: FixtureRoleSeed = {
  role: "adc",
  matchId: fixtureMatchIdsByRole.adc,
  champion: "Jinx",
  win: false,
  durationSec: 1899,
  playedAt: "2026-06-27T22:03:00.000Z",
  queueId: 420,
  kills: 6,
  deaths: 4,
  assists: 5,
  cs: 272,
  rankBand: "gold_platinum_emerald",
  rankTier: "platinum",
  coachingDepth: "moderate_role_pattern_specificity",
  roleTaxonomyKey: "adc_income_reset_positioning",
  habitPatternKey: "adc_buy_before_forced_fight",
  windowType: "bad_reset",
  startMs: 1_235_000,
  endMs: 1_290_000,
  selectionReason:
    "You entered the 21:05 dragon fight holding 2,150g unspent — the largest single item-power gap of the game at its most important fight.",
  verdict:
    "Your laning income was fine; your income never became items at the right moments. Fighting the 21:05 dragon with 2,150g unspent is fighting at three-quarters strength. Reset before forced fights and this game likely flips.",
  gameSummary:
    "Even lane, small CS lead at 10:00, one positioning death at 8:12. The game turned on shopping: resets at 14:30 and 19:00 were skipped while sieging, so the 21:05 dragon fight — the game's hinge — was played 2,150g under-itemed and lost. The 26:40 fight repeated the shape with 1,400g. Base race ended it at 31:39.",
  gameDecidingMoment: {
    timestamp: "20:30–21:30",
    title: "Dragon fight with a full item in the wallet",
    whatHappened:
      "The dragon fight at 21:05 started with your unspent gold at 2,150g — enough for a completed item — after two skipped reset windows at 14:30 and 19:00.",
    whyItMattered:
      "ADC damage scales with completed items more than any role: 2,150g in the wallet is roughly a quarter of your damage output missing from the fight your team needed most.",
    betterPlay:
      "Reset in the 19:00 lull (the notebook shows 40 quiet seconds), buy, and arrive at 20:40 with the item. Late is better than under-itemed when the fight is forced."
  },
  topPriorities: [
    {
      title: "Convert gold to items before forced fights",
      why: "The 21:05 fight (2,150g unspent) and the 26:40 fight (1,400g) were both played far under your paid-for power; both were losses.",
      howToPractice: "At every objective-minus-90-seconds, check your gold: above a component's cost, base now. Track fights entered above 1,000g — target zero."
    },
    {
      title: "Hold your position line in fights that start ahead",
      why: "The 8:12 death came from stepping past your front line to chase a low target — the trade turned a won exchange into first blood against.",
      howToPractice: "In each fight, pick the ally you will not walk past. Chase only when the enemy threats on you are down and you can name them."
    }
  ],
  laningReview: {
    matchupDynamic:
      "Jinx vs Caitlyn is a range-and-scaling seesaw tilted against you early: Caitlyn out-ranges you, wins every level 1–8 poke exchange for free, and her trap-plus-net kit means all-ins into her rarely stick. Jinx wins the game after lane — each completed attack-speed item steps her damage curve past Caitlyn's, and switched-on rockets flip the range gap in teamfights. You do not need to win minutes 1 through 8; you need to exit them even.",
    earlyGamePlan:
      "Farm at rocket range and concede the push early: last-hit with Fishbones from outside her auto range, let her shove into your tower where her poke bleeds into tower aggro instead of your HP, and bank the safety into a clean CS ledger. Take trades only in her cooldown windows — net down, or her committed to a trap she has to defend. Time resets to component completions and objective timers, because Jinx's mid-game entrance is an item-timing event: arriving at the first dragons with completions banked is the entire purpose of the lane.",
    howYouPlayedIt:
      "The income half was executed well: CS +8 at 10:00 with even trade numbers into a losing-range matchup is a won lane by this matchup's standards. The 8:12 death — chasing past the wave into the returning gank — was the one aggression mispricing. The real failure came after lane: the 14:30 and 19:00 reset windows both passed unspent, so the 21:05 dragon fight, the game's hinge, was entered holding 2,150g — a full completed item of damage missing from exactly the fight your scaling was built to win.",
    biggestLaningFix:
      "Tie resets to the objective clock, not to the siege: at every spawn-minus-90-seconds, check your gold, and above a component's cost, base NOW and buy. A Jinx who converts 2,150g into a completed item before 21:05 is a different champion in that fight — arriving slightly late with the item beats arriving on time a quarter under-powered, every single time."
  },
  midLateReview:
    "Two skipped resets (14:30, 19:00) built the 2,150g wallet that lost the 21:05 dragon fight, and 26:40 repeated it at 1,400g. When your team sieges between objectives, that is your buy window — the siege can pause; the spawn timer cannot.",
  roleSpecificFocus: "Income → items → position",
  roleSpecificNotes: [
    "Objective minus 90 seconds is your reset alarm: buy first, walk with the team second.",
    "Unspent gold is unpaid damage: 1,000g in the wallet ≈ a component missing from every auto.",
    "Positioning rule of thumb at this band: never be the closest ally to the enemy team while your escape is down."
  ],
  matchupGuidance:
    "Into poke botlanes, Jinx generally wants to farm the early minutes at max rocket range, then punish with resets timed to her mid-game spikes — she out-scales; she does not need to win minutes 1–8.",
  buildGuidance:
    "General guidance: Jinx's damage curve jumps at each completed zeal-line item; those completions are worth interrupting almost anything for, and boots timing decides whether she survives the fights she wins.",
  positiveNotes: [
    "CS +8 at 10:00 with even trade numbers — the lane income was genuinely good.",
    "Your damage share in the fights you entered full-build-relative was top two on the team."
  ],
  improvementText: "Reset and spend before forced objective fights — arrive slightly late over badly under-itemed.",
  habitText:
    "For the next 3 ranked games as ADC: when the objective timer hits 1:30, check gold — above a component's cost, base and buy before walking to the pit.",
  habitCue: "The objective timer crosses 1:30 while you hold more than a component's cost.",
  knowledgeBasedNotes: [
    "ADC power lives in completed items; timing purchases to fight windows is worth more than 10 extra CS.",
    "The safest position in a fight is usually one step behind where you can deal full damage — not zero risk, priced risk."
  ],
  minuteNotes: [
    {
      minute: 8,
      timestamp: "8:12",
      category: "death",
      severity: "major",
      observation:
        "Died at 8:12 chasing past your wave with your escape down, as the returning gank collapsed onto you.",
      whyItMatters:
        "Chasing is a purchase, and the price is everything that can reach you while your escape is down. Into Caitlyn it is doubly mispriced — her net and traps mean the target you are chasing usually gets out anyway — and the death sold off exactly what this lane's plan protects: your income ledger and your scaling clock.",
      betterPlay:
        "Chase only when you can name the dead threats out loud: jungler shown elsewhere, support's engage used, her net down. Anything you cannot name is assumed alive and pointed at you.",
      expectedOutcome:
        "Won exchanges stay won instead of flipping into first blood against, and the CS lead — your actual win condition — keeps compounding untouched."
    },
    {
      minute: 10,
      timestamp: "10:00",
      category: "wave",
      severity: "good",
      observation: "CS +8 at 10:00 with even trade damage, into a range disadvantage.",
      whyItMatters:
        "This is the Jinx-into-Caitlyn lane won on its own terms: even trades plus a CS lead against a lane bully means the scaling plan is fully on schedule — the range gap never got to tax you.",
      betterPlay:
        "Keep pricing lane aggression exactly this way: income first, trades only inside her cooldown windows.",
      expectedOutcome:
        "You exit the phase Caitlyn is supposed to win holding a lead, and every minute after this one tilts further your way."
    },
    {
      minute: 14,
      timestamp: "14:30",
      category: "reset",
      severity: "minor",
      observation:
        "A quiet 40-second window at 14:30 passed without a reset while you held component-level gold.",
      whyItMatters:
        "Sieges pause; spawn timers do not. Gold in the wallet deals zero damage — a component bought now is worth more than the same component two fights later, because the fights in between are played without it.",
      betterPlay:
        "Treat every 30-second lull while holding a component's cost as a buy alarm: base, spend, return on the siege's rhythm.",
      expectedOutcome:
        "Your damage curve tracks your income curve in real time — which is the whole reason to win lane income in the first place."
    },
    {
      minute: 19,
      timestamp: "19:00",
      category: "reset",
      severity: "major",
      observation:
        "Second skipped reset window at 19:00; unspent gold climbing past 1,800g with the dragon spawning at 21:00.",
      whyItMatters:
        "This is the alarm minute: objective-minus-90 with nearly two thousand un-invested gold. Every second of delay past here guarantees the game's biggest fight is played under-itemed, because no later base fits before the spawn.",
      betterPlay:
        "Objective minus 90 seconds is the hard deadline: above a component's cost, base immediately — your team can hold a siege line for 25 seconds far more cheaply than it can fight a dragon fight a quarter of your damage short.",
      expectedOutcome:
        "You arrive at the pit at 20:40 with the item completed and the fight math flipped — the payoff the entire lane was played for."
    },
    {
      minute: 21,
      timestamp: "21:05",
      category: "objective",
      severity: "critical",
      observation:
        "The dragon fight at 21:05 was entered holding 2,150g — a full completed item of damage missing — and both the fight and the dragon were lost, with your death at 21:08.",
      whyItMatters:
        "ADC damage lives in completed items more than any other role's: 2,150g unspent is roughly a quarter of your output absent from the game's hinge fight. The fight was not lost at 21:05 — it was lost at the 14:30 and 19:00 shops that never happened.",
      betterPlay:
        "When a forced fight arrives and the gold is somehow still unspent, take the 20-second-late arrival with the item over the on-time arrival without it — late damage beats absent damage.",
      expectedOutcome:
        "The team's most important fight gets the damage you had already paid for — and 'hinge fight, under-itemed' disappears from your loss patterns."
    },
    {
      minute: 26,
      timestamp: "26:40",
      category: "objective",
      severity: "major",
      observation: "The 26:40 baron fight repeated the pattern at 1,400g unspent.",
      whyItMatters:
        "Same mechanism, second data point in one game — this is not a one-off, it is the habit the next three games exist to break. Two under-itemed forced fights is two fights your scaling never showed up to.",
      betterPlay:
        "Run the identical alarm at every objective type: spawn-minus-90, gold check, base above a component. Dragon, baron, elder — same routine.",
      expectedOutcome:
        "Forced fights consistently include your full build — which for Jinx is the difference between cleaning up the fight and watching it from the grey screen."
    }
  ],
  notebook: {
    subjectChampion: "Jinx",
    subjectRole: "adc",
    laneOpponentChampion: "Caitlyn",
    durationSec: 1899,
    goldDiffAnchors: [
      [0, 0],
      [8, 120],
      [9, -180],
      [12, 60],
      [16, 220],
      [21, -350],
      [27, -900],
      [32, -1500]
    ],
    csPerMinute: 8.6,
    factsByMinute: {
      8: [[492, "death", "Died to Lee Sin (+1 assisting) in the bot lane."]],
      10: [[600, "wave", "CS checkpoint: 86 at 10:00 — +8 vs lane opponent.", "inferred"]],
      14: [[870, "reset", "No purchases recorded this window despite component-level gold.", "inferred"]],
      19: [[1140, "reset", "Unspent gold at the 19:00 frame: 1,820g.", "inferred"]],
      21: [
        [1265, "objective", "The enemy team took infernal dragon — you were in the area (bottom river, sampled position)."],
        [1268, "death", "Died to Orianna (+2 assisting) in the bottom river (Dragon side) while holding 2,150g unspent."]
      ],
      26: [[1600, "objective", "The enemy team took baron — your sampled position was mid lane."]],
      31: [[1899, "general", "Game ended at 31:39 — defeat."]]
    },
    patterns: [
      { key: "trading", summary: "Laning-phase trade pressure: even — 3 minutes each way, no minute above a 250-damage gap." },
      {
        key: "deaths",
        summary: "4 deaths total, 1 before 14:00. 2 deaths while holding 1,400g+ unspent — item power sitting in your wallet at the two biggest fights."
      },
      { key: "resets", summary: "Shopping trips inferred at minutes 6, 11, 23, 28 — the 14:30 and 19:00 windows passed unspent." },
      { key: "cs", summary: "CS checkpoints — 5 min: 43, 10 min: 86, 15 min: 128, 20 min: 165." },
      { key: "kill_participation", summary: "You finished with 6 kills + 5 assists across 17 team kills — 65% kill participation." }
    ]
  },
  known: [
    "Unspent-gold figures at 19:00, 21:05 and 26:40 come from scoreboard frames nearest those fights.",
    "Both objective fights and their outcomes come from timeline events."
  ],
  inferred: ["Reset windows are inferred from purchase-event gaps and quiet event stretches."],
  unknown: ["Target selection and kiting quality require replay or VOD evidence."],
  contextNotes: [
    {
      noteType: "build",
      title: "Spike-window purchases",
      summary:
        "General guidance: marksman damage steps at completions, not components — time bases to finish items before forced fights.",
      supportLabel: "knowledge_based",
      known: [],
      inferred: [],
      unknown: ["Actual shop decisions beyond item events are not claimed."]
    }
  ],
  mistakeTimeline: [
    {
      windowType: "bad_reset",
      startMs: 1_235_000,
      endMs: 1_290_000,
      selectionReason:
        "You entered the 21:05 dragon fight holding 2,150g unspent — the largest single item-power gap of the game at its most important fight.",
      evidenceSummary: "Frame at 21:00 shows 2,150g unspent; death at 21:08 in the dragon fight.",
      selected: true
    }
  ]
};

const fixtureRoleSeeds: readonly FixtureRoleSeed[] = [
  topSeed,
  jungleSeed,
  midSeed,
  adcSeed,
  supportSeed
];

/* =================================================================== */

function fixtureMatchSummary(seed: FixtureRoleSeed): ReviewMatchSummary {
  return {
    riotMatchId: seed.matchId,
    champion: seed.champion,
    role: seed.role,
    win: seed.win,
    durationSec: seed.durationSec,
    playedAt: seed.playedAt,
    queueId: seed.queueId,
    kills: seed.kills,
    deaths: seed.deaths,
    assists: seed.assists,
    cs: seed.cs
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
    gameName: input.gameName || "FixturePlayer",
    tagLine: input.tagLine || "NA1",
    platform: input.platform,
    matches: fixtureRoleSeeds.map(fixtureMatchSummary)
  };
}

function buildSectionSupport(deep: boolean): Record<string, ReviewSectionSupport> {
  const sectionSupport: Record<string, ReviewSectionSupport> = {};
  for (const key of evidenceTiedSectionKeys) {
    sectionSupport[key] = {
      supportLabel: "timeline_supported",
      visibleLimits: [fixtureTimelineVisibleLimit, fixtureRankVisibleLimit]
    };
  }
  const adviceKeys = deep ? [...adviceSectionKeys, "replay_review"] : [...adviceSectionKeys];
  for (const key of adviceKeys) {
    sectionSupport[key] = {
      supportLabel: "knowledge_based",
      visibleLimits: [adviceSectionVisibleLimit]
    };
  }
  for (const key of knowledgeSectionKeys) {
    sectionSupport[key] = {
      supportLabel: "knowledge_based",
      visibleLimits: [knowledgeSectionVisibleLimit]
    };
  }
  return sectionSupport;
}

// Deep-tier fixture: the moments the coach "watched on the replay" for the
// flagship support game. Subject-centric by construction — Thresh is the
// protagonist of every entry.
const supportReplayReview: ReviewReplayMoment[] = [
  {
    timestamp: "7:51",
    title: "The dragon spawns into a river you left dark",
    whatTheReplayShows:
      "Four enemy icons converge on the dragon pit on the minimap while you hold the bot wave — no allied vision shows in the river between you and them.",
    whyItMatters:
      "This is the frame where the game's deciding pattern is visible: you are full HP, the wave is neutral, and the walk to the pit entrance is open — the ward deadline had every precondition and was skipped.",
    betterPlay:
      "At the 1:00 dragon timer, finish the wave action and walk the river line the replay shows open at 7:20 — control ward on the pit entrance, then back off.",
    expectedOutcome:
      "The 7:53 dragon becomes contested or traded instead of free, and the river stops being their hunting ground for the 11:34 pick."
  },
  {
    timestamp: "16:48",
    title: "Your best sequence, on camera",
    whatTheReplayShows:
      "You place the control ward on the pit entrance with your jungler visible one screen away and the enemy botlane still shown bot on the minimap.",
    whyItMatters:
      "Proof the routine works when you run it: vision down 33 seconds early, numbers nearby, escape path open — the ocean dragon at 17:21 follows directly.",
    betterPlay:
      "Repeat exactly this sequence at every spawn timer: wave first, ward by 0:45, entry with a teammate's body between you and the fog.",
    expectedOutcome:
      "Objective setups keep converting the way this one did — secured, with nothing traded away."
  },
  {
    timestamp: "22:51",
    title: "The face-check that opened baron",
    whatTheReplayShows:
      "You cross into the enemy jungle entrance alone; the minimap shows all four teammates bot side and no allied ward ahead of your path.",
    whyItMatters:
      "The replay shows the decision, not just the death event: you were the vision line, walking first into fog with baron live and your team a full map quadrant away.",
    betterPlay:
      "Past 20 minutes, ward only inside body-block range of teammates — on this frame that means waiting the eight seconds for your team to rotate up before entering.",
    expectedOutcome:
      "You stay alive, the sweeper keeps baron lit, and the enemy has to win a real 5v5 instead of ending off one catch."
  }
];

const replayReviewBySeedMatchId: Record<string, ReviewReplayMoment[]> = {
  [fixtureMatchIdsByRole.support]: supportReplayReview
};

function fixtureModelSynthesis(
  seed: FixtureRoleSeed,
  depth: ReviewAnalysisDepth
): ReviewModelSynthesisView {
  const deep = depth === "deep";
  return {
    synthesisSchemaVersion: deep ? "coach-card-synthesis-v6" : "coach-card-synthesis-v5",
    promptVersion: deep ? "coach-card-synthesis-prompt-v10" : "coach-card-synthesis-prompt-v9",
    providerKind: "fixture",
    sections: {
      minuteNotes: seed.minuteNotes,
      gameDecidingMoment: seed.gameDecidingMoment,
      coachVerdict: seed.verdict,
      gameSummary: seed.gameSummary,
      topPriorities: seed.topPriorities.map((priority) => ({
        title: priority.title,
        why: priority.why,
        howToPractice: priority.howToPractice
      })),
      laningReview: seed.laningReview,
      midLateReview: seed.midLateReview,
      roleSpecificReview: {
        focus: seed.roleSpecificFocus,
        notes: seed.roleSpecificNotes
      },
      matchupGuidance: seed.matchupGuidance,
      buildGuidance: seed.buildGuidance,
      positiveNotes: seed.positiveNotes,
      primaryImprovement: seed.improvementText,
      nextGameHabit: seed.habitText,
      knowledgeBasedNotes: seed.knowledgeBasedNotes,
      evidenceRefs: [`evidence-${seed.role}-timeline-0001`, `evidence-${seed.role}-notebook-0002`],
      replayReview: deep ? (replayReviewBySeedMatchId[seed.matchId] ?? []) : []
    },
    sectionSupport: buildSectionSupport(deep)
  };
}

// The general tier shows the report without the VOD review: vod_frame facts
// and the vod_coverage pattern are stripped from the notebook.
function stripVodEvidence(notebook: ReviewMinuteNotebook): ReviewMinuteNotebook {
  return {
    ...notebook,
    minutes: notebook.minutes.map((minute) => ({
      ...minute,
      facts: minute.facts.filter((fact) => fact.basis !== "vod_frame")
    })),
    patterns: notebook.patterns.filter((pattern) => pattern.key !== "vod_coverage")
  };
}

function fixtureMistakeTimeline(seed: FixtureRoleSeed): ReviewTimelineEntry[] {
  return seed.mistakeTimeline.map((entry, index) => ({
    entryId: `${seed.matchId}-window-${index + 1}`,
    timestamp: `${clock(entry.startMs)}-${clock(entry.endMs)}`,
    startMs: entry.startMs,
    endMs: entry.endMs,
    windowType: entry.windowType,
    selectionReason: entry.selectionReason,
    evidenceSummary: entry.evidenceSummary,
    supportLabel: "timeline_supported",
    selectedReviewedMoment: entry.selected
  }));
}

export function fixtureReviewReport(input: {
  puuid: string;
  platform: ReviewPlatformRoute;
  matchId: string;
  depth?: ReviewAnalysisDepth;
}): ReviewReportView | null {
  const depth: ReviewAnalysisDepth = input.depth ?? "auto";
  if (input.matchId === fixtureBlockedMatchId) {
    return {
      mode: "fixture",
      status: "coach_card_blocked",
      coachCardPublished: false,
      modelSynthesisStatus: "model_skipped_claims_blocked",
      modelSynthesisFallbackReason: "insufficient_timeline_evidence",
      qualityChecks: [
        {
          checkId: "T-L2-IT-820",
          gateClass: "timeline_evidence",
          status: "failed",
          errorCode: "insufficient_timeline_evidence",
          reason:
            "The imported timeline did not contain enough usable events to support an honest reviewed moment.",
          blocking: true
        },
        {
          checkId: "T-L2-IT-901",
          gateClass: "positive_evidence",
          status: "failed",
          errorCode: "positive_behavior_limited_data",
          reason:
            "No evidenced same-match positive behavior was available; the card stays limited_data rather than inventing praise.",
          blocking: true
        }
      ],
      retryActions: ["reimport_match_timeline", "pick_a_different_match"],
      match: {
        riotMatchId: fixtureBlockedMatchId,
        champion: "Zilean",
        role: "support",
        win: false,
        durationSec: 1204,
        playedAt: "2026-06-23T17:40:00.000Z",
        queueId: 420,
        kills: null,
        deaths: null,
        assists: null,
        cs: null
      },
      puuid: input.puuid,
      platform: input.platform,
      analysisDepth: depth,
      vodEvidenceUsed: false,
      report: null
    };
  }

  const seed = fixtureRoleSeeds.find((row) => row.matchId === input.matchId);
  if (seed === undefined) {
    return null;
  }

  const notebook = buildFixtureNotebook(seed.notebook);
  const hasVodFacts = notebook.minutes.some((minute) =>
    minute.facts.some((fact) => fact.basis === "vod_frame")
  );

  return {
    mode: "fixture",
    status: "coach_card_published",
    coachCardPublished: true,
    modelSynthesisStatus: "model_synthesized",
    modelSynthesisFallbackReason: null,
    qualityChecks: [],
    retryActions: [],
    match: fixtureMatchSummary(seed),
    puuid: input.puuid,
    platform: input.platform,
    analysisDepth: depth,
    vodEvidenceUsed: depth !== "general" && hasVodFacts,
    report: {
      role: seed.role,
      rankBand: seed.rankBand,
      rankTier: seed.rankTier,
      rankContextSource: "test_fixture",
      coachingDepth: seed.coachingDepth,
      roleTaxonomyKey: seed.roleTaxonomyKey,
      habitPatternKey: seed.habitPatternKey,
      visibleLimits: [fixtureRankVisibleLimit, fixtureTimelineVisibleLimit],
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
        evidenceRefIds: [`evidence-${seed.role}-timeline-0001`]
      },
      positiveBehavior: {
        text: seed.positiveNotes[0] ?? null,
        supportLabel: "timeline_supported",
        confidence: 0.71,
        evidenceRefIds: [`evidence-${seed.role}-timeline-0001`]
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
        evidenceUsed: [
          `evidence-${seed.role}-timeline-0001`,
          `evidence-${seed.role}-notebook-0002`
        ],
        evidenceMissing: ["uploaded_player_pov_vod"],
        limitations: seed.unknown,
        visibleLimits: [fixtureRankVisibleLimit, fixtureTimelineVisibleLimit],
        rankContextSource: "test_fixture"
      },
      contextNotes: seed.contextNotes,
      modelSynthesis: fixtureModelSynthesis(seed, depth),
      minuteNotebook: depth === "general" ? stripVodEvidence(notebook) : notebook
    }
  };
}
