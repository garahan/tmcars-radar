/* TmCars Real Estate Radar — iPhone Pro Native PWA & Desktop Dashboard (EN / RU / TM) */

const I18N = {
  en: {
    logoSub: "Real Estate · Jaýlar",
    connecting: "Connecting…",
    scanAllShort: "Scan All",
    newRadar: "+ New Radar",
    tabRadars: "Radars",
    tabFeed: "Live Feed",
    tabPulse: "Market Pulse",
    tabSaved: "Saved",
    tabSettings: "Settings & Health",
    navFeed: "Feed",
    navPulse: "Pulse",
    navRadars: "Radars",
    navAdd: "New",
    navSaved: "Saved",
    navSetup: "Setup",
    clearDistrict: "✕ All Districts",
    pulseDistrictsTitle: "🏙️ District Price Leaderboard",
    pulseDistrictsSub: "Tap any district to open its listings in the Feed.",
    sortPerM2: "$/m²",
    sortMedian: "Price",
    sortCount: "Ads",
    pulseDealsTitle: "🏆 Top Below-Median Deals",
    pulseDropsTitle: "📉 Recent Price Drops",
    pulseSittingTitle: "⏳ Longest on Market (Negotiate!)",
    pulseSittingSub: "Listings sitting longest unsold often have the most room to negotiate.",
    usdRateLabel: "USD → TMT Rate (for Market Pulse)",
    displayCurrencyLabel: "Pulse Default Currency",
    kpiTracked: "Tracked Ads",
    kpiMedianPrice: "Median Price",
    kpiMedianPerM2: "Median / m²",
    kpiHotDeals: "A+ Deals & Photo Shield",
    kpiPricedSub: "{n} priced · {a} with m²",
    kpiDealsSub: "📸 {conflicts} same-photo · avg {dom}d",
    noPulseData: "Scan at least 1 radar to unlock Market Pulse charts & district leaderboards.",
    noDealsYet: "No below-median bargains yet (needs ≥ 5 priced ads in a radar).",
    noDropsYet: "No price drops recorded yet — every 30-min scan tracks price changes automatically.",
    noSittingYet: "No listings older than 3 days tracked yet.",
    daysOnMarket: "⏳ {d}d on market",
    adsCount: "{n} ads",
    mapTitle: "🗺️ Ashgabat Live 2D Radar Map",
    mapSubtitle: "Tap any district pin to inspect prices or arm a 1-tap neighborhood radar.",
    mapModeHeat: "🔥 Heat",
    mapModeTags: "🏷️ Tags",
    mapModeAll: "📍 All",
    legendLow: "Best Value",
    legendHigh: "Premium",
    loginSubtitle: "Enter your personal access password to open your Real Estate Radar.",
    loginPlaceholder: "Access password",
    loginButton: "Unlock Dashboard",
    invalidPassword: "Invalid password",
    ephemeralWarning: "⚠️ Running on Vercel without persistent storage — attach Private Vercel Blob or Postgres so your radars persist.",
    radarsTitle: "Your Real Estate Radars",
    radarsSubtitle: "First scan indexes existing listings silently. Every new listing after that alerts your Telegram.",
    savedTitle: "Saved Shortlist",
    savedSubtitle: "Properties you bookmarked to compare, call, or visit later.",
    allRadars: "All Radars",
    pillAllActive: "All",
    pillUnread: "Unread",
    pillDrops: "📉 Price Drops",
    pillBaseline: "All + Baseline",
    pillHidden: "🙈 Hidden",
    refresh: "↻ Refresh",
    iosInstallTitle: "Add to iPhone Home Screen",
    iosInstallDesc: "In Safari, tap <strong>Share (⬆️)</strong> → <strong>Add to Home Screen</strong> to launch TmCars Radar full-screen like a native iOS app.",
    tgCardTitle: "✈️ Telegram Bot Alerts",
    tgCardDesc: "Pre-wired to <strong>your Telegram bot</strong> (Chat ID: <code>123456789</code>). Ready to alert your phone.",
    tgEnableLabel: "Enable Telegram Alerts & Bot Commands",
    tgAdvancedCreds: "🔑 Bot Token & Chat ID (Pre-configured)",
    openBot: "Open Bot ↗",
    tgTokenLabel: "Bot Token",
    tgChatIdLabel: "Chat ID",
    saveSettings: "Save Credentials",
    sendTestAlert: "✈️ Send Test Alert",
    registerWebhook: "🔗 Sync Webhook",
    dndCardTitle: "🌙 Quiet Hours (DND) & Health",
    dndCardDesc: "Scans run silently overnight and deliver one clean <strong>Morning Digest</strong> when DND ends.",
    dndEnableLabel: "Enable Quiet Hours + Morning Digest",
    dndStartLabel: "Quiet Start",
    dndEndLabel: "Quiet End / Digest",
    timezoneLabel: "Timezone",
    healthThresholdLabel: "Alert After N Failures",
    saveSchedule: "Save Schedule",
    flushDigest: "☀️ Flush Digest",
    recentRunsTitle: "🩺 Recent Scan Runs",
    colTime: "Time",
    colRadar: "Radar",
    colStatus: "Status",
    colLatency: "Speed",
    colFetched: "Ads",
    colNew: "New",
    colDrops: "Drops",
    colDetails: "Info",
    modalNewTitle: "New Real Estate Radar",
    modalEditTitle: "Edit Radar #{id}",
    quickPresetsLabel: "Quick Shortcuts ($40k – $55k)",
    preset30mkr: "🎯 30 mkr ($40k–$55k)",
    preset30Nearby: "🧭 30 mkr + Nearby",
    presetAshBudget: "🏢 Ashgabat $40k–$55k",
    presetHouses: "🏡 Plan Jaý ($40k–$55k)",
    fNameLabel: "Radar Name *",
    fNamePlaceholder: "e.g. Ashgabat 2-3r Elitka Owners",
    fIntervalLabel: "Scan Every",
    int15m: "15 minutes",
    int30m: "30 minutes (recommended)",
    int1h: "1 hour",
    int2h: "2 hours",
    int6h: "6 hours",
    fSubcatLabel: "Real Estate Subcategory",
    fCityLabel: "Region / City",
    fDistrictsLabel: "Neighborhoods / Districts",
    subCitySearchPlaceholder: "Search Mir, 11 mkr, 15…",
    fPriceStartLabel: "Price From",
    fPriceEndLabel: "Price To",
    fSellerLabel: "Seller Type",
    sellerAll: "All (Owners + Agencies)",
    sellerOwner: "Owner Only",
    sellerBusiness: "Business / Agency Only",
    fPubRangeLabel: "TmCars Published Window",
    pubAny: "Any time (All active listings)",
    pub1h: "Last 1 hour",
    pub5h: "Last 5 hours",
    pub1d: "Last 1 day",
    pub3d: "Last 3 days",
    fSortLabel: "Sort Order",
    sortDefault: "Default (Newest first)",
    sortPriceAsc: "Price: Low → High",
    sortPriceDesc: "Price: High → Low",
    toggleUnpriced: "🛟 Blank-Price Rescue (keep unpriced ads & extract text price)",
    togglePhoto: "📷 With Photos Only",
    toggleIgnoreVip: "🚫 Ignore VIP Ads",
    urlPreviewLabel: "Generated TmCars URL",
    openOnTmCars: "Open on TmCars ↗",
    cancel: "Cancel",
    saveArmRadar: "Save & Arm Radar",
    savingScanning: "Saving & Scanning…",
    // Dynamic strings
    modeVercel: "☁️ Cloud",
    modeLocal: "💻 Local",
    dbBlob: "Blob DB",
    stActive: "● 30m Auto",
    stStopped: "● Stopped",
    stTgReady: "✈️ Telegram ON",
    stTgNotSet: "✈️ Telegram Off",
    stQuietHours: "🌙 Quiet ({n} queued)",
    stUnhealthy: "⚠️ {n} Error",
    allRealEstate: "All Real Estate (Emläk)",
    allTurkmenistan: "All Turkmenistan",
    allRegions: "All Regions",
    subSelected: "({n} selected)",
    subOptional: "(optional)",
    noRadarsTitle: "Start Your First Radar",
    noRadarsDesc: "Pick a 1-tap template below or tap <strong>＋</strong> to customize every TmCars filter.",
    noSavedTitle: "No Saved Properties Yet",
    noSavedDesc: "Tap <strong>☆ Save</strong> on any listing in the Feed to build your personal shortlist here.",
    lastScan: "Scanned",
    never: "never",
    baselinePending: "· Arming",
    watching: "● Every {m}m",
    paused: "⏸ Paused",
    errCount: "⚠️ Error ({n}x)",
    onTmCars: "On TmCars",
    foundMatches: "New Found",
    radarMedian: "Median",
    newShort: "new",
    scanNow: "↻ Scan",
    btnPause: "⏸ Pause",
    btnResume: "▶ Resume",
    btnEdit: "✏️ Edit",
    btnFeed: "🏠 Feed",
    pillOwner: "Owner",
    pillAgency: "Agency",
    pillRescue: "🛟 Unpriced",
    pillNoVip: "No VIP",
    pillDistricts: "{n} area(s)",
    pillAttrs: "{n} filter(s)",
    noMatchesTitle: "No Matches Yet",
    noMatchesDesc: "New TmCars listings & price drops will show up here automatically.<br/>Tip: Tap <strong>All + Baseline</strong> above to browse currently indexed properties right now.",
    priceNotListed: "Price not listed",
    priceFromText: "(text)",
    belowMedian: "💚 {pct}% below median{basis}",
    aboveMedian: "🔴 +{pct}% vs median{basis}",
    priceDropped: "📉 <strong>Price Dropped {pct}%</strong>",
    badgeNew: "NEW",
    badgeBaseline: "Baseline",
    noPhoto: "No Photo",
    btnSaved: "★ Saved",
    btnSave: "☆ Save",
    btnSeen: "✓ Seen",
    btnShare: "📤",
    btnOpen: "TmCars ↗",
    noScansYet: "No scans executed yet.",
    deleteConfirm: "Delete radar \"{name}\" and its match history?",
    toastBaselineArmed: "Baseline armed ({n} ads indexed silently)",
    toastScanOk: "Scan OK: {new} new listing(s)",
    toastScanFail: "Scan failed: {err}",
    toastResumed: "Radar resumed",
    toastPaused: "Radar paused",
    toastDeleted: "Radar deleted",
    toastUpdated: "Radar updated!",
    toastCreatedArmed: "Radar live! Indexed {n} baseline ads ({total} on TmCars).",
    toastCreated: "Radar created!",
    toastCreatedScanRetry: "Radar saved! TmCars connection hiccup — tap ↻ Scan to retry.",
    zoneAll: "✅ All",
    zoneClear: "✕ Clear",
    zoneOther: "Other",
    sortNewest: "🕒 Newest",
    sortBestScore: "⚡ Best Score",
    sortPriceLow: "⬆️ Price: Low → High",
    sortPriceHigh: "⬇️ Price: High → Low",
    sortPpm2: "📐 Best $/m²",
    sortBestDeal: "🔥 Best Deals",
    sortAreaBig: "📏 Largest m²",
    sortSotokBig: "🌿 Largest Plot",
    sortOldest: "⏳ Longest on Market",
    feedSearchPlaceholder: "Search title, district, sotok, owner…",
    feedPriceMinPh: "Min $",
    feedPriceMaxPh: "Max $",
    feedTypeLabel: "Type:",
    typeAll: "All",
    typeHouse: "🏡 Houses",
    typeFlat: "🏢 Flats",
    typeElitka: "✨ Elitka",
    feedRoomsLabel: "Rooms:",
    roomsAny: "Any",
    sigOwner: "👤 Owner",
    sigUrgent: "🔥 Urgent",
    sigPhoto: "📷 Photo",
    sigPriced: "💰 Priced",
    sigHideVip: "🚫 No VIP",
    sigHideRisks: "🛡️ No Ipoteka/Snos",
    resetFilters: "✕ Reset",
    showingCount: "Showing {shown} of {total}",
    badgeHouse: "🏡 House",
    badgeDacha: "🌿 Daça",
    badgeElitka: "✨ Elitka",
    badgeOwnerText: "👤 Owner",
    badgeUrgent: "🔥 Urgent",
    badgeDocs: "📄 Docs Ready",
    badgeIpoteka: "🏦 Ipoteka",
    badgeKarobka: "🧱 Karobka",
    badgeDemolition: "⚠️ Pod Snos",
    sotokShort: "sot",
    roomsShort: "r",
    jumpOpp: "⚡ Call First",
    jumpMap: "🗺️ 2D Map",
    jumpCharts: "📈 Charts",
    jumpRooms: "🚪 Rooms",
    jumpSignals: "🛡️ Signals",
    jumpDistricts: "🏙️ Districts",
    oppBoardTitle: "⚡ Opportunity Board — Call These First",
    oppBoardSub: "Scored 0–99 by discount vs median, direct owner, urgency, docs, negotiation days & risk checks.",
    histTitle: "📊 Price Distribution & Sweet Spot",
    histSub: "Emerald bars = your $40k–$55k target zone. Tap any bar to open those listings in Feed.",
    scatterTitle: "🎯 Value Map — Price vs Size (m²)",
    scatterSub: "Dots below the dashed Fair-Value line give more m² for your money. Tap any dot to inspect.",
    roomsMatrixTitle: "🚪 Price by Room Count",
    roomsMatrixSub: "Tap any row to filter your Live Feed by room count.",
    typeMatrixTitle: "🏡 Houses vs Flats vs Elitkas",
    typeMatrixSub: "Instant market comparison across property types.",
    signalsTitle: "🛡️ Buyer Signals & Risk Radar",
    signalsSub: "Spot direct owners & urgent sales — and see hidden ipoteka or demolition risks.",
    activityTitle: "📅 Supply Flow (Tracked per Day)",
    activitySub: "New listings indexed across your active radars over recent days.",
    compareTitle: "⚖️ Side-by-Side Decision Matrix",
    compareSub: "Best price, best $/m², largest size & top score highlighted in green.",
    qBargain: "P25 Bargain",
    qMedian: "P50 Median",
    qHigh: "P75 High",
    fairValueLine: "Fair Value",
    noScatterData: "Need at least 2 listings with both price and m² to draw the Value Map.",
    noMatrixData: "No room/type breakdown data yet.",
    bench30VsCity: "🎯 30 mkr vs Rest of Ashgabat",
    benchCheaper: "💚 {pct}% cheaper than city avg",
    benchPricier: "🔴 +{pct}% above city avg",
    rsnDeepDiscount: "🔥 Deep bargain",
    rsnBelowMedian: "💚 Below median",
    rsnGoodValue: "💚 Good value",
    rsnPriceDrop: "📉 Price drop",
    rsnOwner: "👤 Owner",
    rsnUrgent: "🔥 Urgent",
    rsnDocs: "📄 Docs",
    rsnNegLong: "⏳ 14d+ negotiate",
    rsnNeg: "⏳ 7d+ negotiate",
    rsnIpoteka: "🏦 Ipoteka",
    rsnDemolition: "⚠️ Pod Snos",
    rsnKarobka: "🧱 Karobka",
    rsnOverpriced: "🔴 High price",
    cmpMetric: "Metric",
    cmpScore: "⚡ Score",
    cmpPrice: "💰 Price",
    cmpArea: "📐 Size",
    cmpPpm2: "📊 $/m²",
    cmpDistrict: "📍 Area",
    cmpDom: "⏳ Days",
    cmpSignals: "🛡️ Signals",
    pviewOverview: "⚡ Briefing",
    pviewMap: "🗺️ Map & Areas",
    pviewAnalytics: "📈 Market Data",
    quickLaunchLbl: "Quick Arm:",
    sysStatusTitle: "⚡ System & Cloud Status",
    camCore: "🎯 Core City",
    cam30mkr: "⭐ 30 mkr",
    camMir: "🏙️ Mir & 1–11",
    camHouses: "🏡 Houses N/W",
    camMetro: "🌐 Full Metro",
    viewList: "📋 List",
    viewCards: "🃏 Cards",
    grpFlat: "↕️ All",
    grpArea: "📍 Area",
    grpTier: "💰 Price",
    btnNote: "📝 Note",
    notePrompt: "Add a personal note for this property (leave empty to clear):",
    noteSaved: "Note saved!",
    fromPrice: "from {p}",
    tierUnpriced: "Unpriced / Call",
    cmpNote: "📝 Note",
    alertModeLabel: "Alert Quality Mode",
    modeSmart: "🎯 Smart Deals + 30 mkr (Best)",
    modeDeals: "🔥 A+ Bargains Only",
    modeAll: "📢 All New (Bundled)",
    alertScoreLabel: "Min Score (⚡)",
    alertPrioLabel: "Priority Area (Always Alert Clean Matches)",
    alertBundleLabel: "📦 Bundle 2+ matches into 1 clean message",
    alertSkipVipLabel: "🚫 Skip VIP / agency re-pins",
    alertSkipRisksLabel: "🛡️ Skip Ipoteka & Pod Snos traps",
    saveAlertRules: "Save Alert Rules",
    scopeMarket: "🌍 Full Market",
    scopeRadars: "📡 My Radars",
    zonesMatrixTitle: "🧭 Ashgabat 5-Zone True Price Comparison",
    zonesMatrixSub: "True full-market median price, $/m² & $40k–$55k availability across all 5 zones.",
    scopeBannerMarket: "Independent TmCars census: {total} Ashgabat listings · {dists} districts · {sampled} verified (outlier & ipoteka cleaned)",
    scopeBannerRadars: "Showing live analytics from your active radars only.",
    toastScannedAll: "Scanned {n} active radar(s)",
    toastSettingsSaved: "Settings saved!",
    toastTestSent: "Test alert sent to Telegram! ✈️",
    toastWebhookOk: "Telegram webhook registered!",
    toastDigestSent: "Sent Morning Digest ({n} events)",
    toastNoQueued: "No queued events to flush",
    toastLinkCopied: "Listing link copied!",
    toastPresetLoaded: "Template applied — customize or tap Save & Arm!",
    histTrendTitle: "📈 District Price History & Trends",
    histTrendSub: "Daily snapshots tracked automatically across all 58 Ashgabat districts.",
    histCityAll: "🌍 All Ashgabat (City Median)",
    btnUpdateCensus: "🔄 Refresh Census",
    sendWeeklyMacro: "📈 Macro Briefing",
    toastMacroSent: "Weekly Macro Briefing sent to Telegram! 📈",
    toastCensusDone: "Updated {n} districts ({rem} remaining today)",
    pipeAll: "All",
    pipeWatching: "👀 Watching",
    pipeCalled: "📞 Called",
    pipeVisited: "🏠 Visited",
    pipeNegotiating: "🤝 Negotiating",
    pipeRejected: "❌ Rejected",
    fairValueLbl: "Fair Value (AVM)",
    negotiationLbl: "Negotiation Power",
    turnkeyLbl: "Turnkey All-In & ROI",
    dupClusterLbl: "Possible Duplicate / Agency Copies",
    roiAsIs: "As-is",
    roiCosmetic: "Cosmetic",
    roiFull: "Full Repair",
    inspectTitle: "🏠 Viewing Checklist & Score",
    chkDocs: "Docs & Propiska OK",
    chkStructure: "Not Corner / Roof OK",
    chkUtilities: "Water & Heating OK",
    chkBuilding: "Elevator & Entry OK",
    chkYard: "Parking & Yard OK",
    chkDebt: "No Hidden Debt",
    cmpFair: "Fair Value Δ",
    cmpAllIn: "All-In Cost",
    cmpYield: "Est. Rent ROI",
    cmpStage: "Stage",
    cmpInspect: "Inspection",
    toastSavedPipe: "Deal stage updated",
    toastSavedInspect: "Inspection checklist saved",
    themeTitle: "🎨 Appearance & Theme",
    themeSubtitle: "Choose a color theme — applies instantly and syncs across your devices.",
    themeMidnight: "Midnight",
    themeVscode: "VS Code Dark+",
    themeKarakum: "Karakum Gold",
    themeNord: "Nord Frost",
    themeLight: "VS Light+",
    aiCardTitle: "✨ Gemini AI Advisor (Free Tier)",
    aiCardSub: "On-demand Deal Audits, Photo Truth-Check, Negotiation Scripts & Smart Radar Builder. Cached forever at $0.",
    aiEnableLabel: "Enable Gemini AI Tools (0 background scan calls)",
    aiKeyLabel: "Gemini API Key (Free AI Studio)",
    aiLimitLabel: "Daily Free-Tier Cap",
    btnSaveAi: "Save AI Settings",
    btnTestAi: "✨ Test Key",
    btnGetFreeKey: "Get Free Key ↗",
    aiRadarLabel: "✨ AI Filter Builder (Describe in TM / RU / EN)",
    aiRadarPh: "e.g. 30 mkr 2 rooms owner $45k-$52k, no karobka",
    btnAiFill: "✨ Fill",
    btnAiCompare: "🤖 AI Pick Winner",
    btnAiAudit: "🧠 AI Audit",
    btnAiPhoto: "📸 Photo Check",
    btnAiScript: "💬 Script",
    aiThinking: "Analyzing…",
    aiCopyScript: "📋 Copy Message",
    toastScriptCopied: "Negotiation message copied!",
    toastAiSaved: "AI settings saved!",
    toastAiTestOk: "Gemini connected ({model})! ✨",
    aiBriefTitle: "🧭 AI Buyer Co-Pilot — Daily Briefing",
    aiBriefSub: "Highlights today's must-call deals, hidden traps to avoid, and your smartest next move (1 cached call / 6h).",
    btnAiBriefing: "✨ Run Briefing",
    aiBriefEmpty: "Tap \"✨ Run Briefing\" to analyze your live matches & Ashgabat market for today's best calls and traps to avoid.",
    mktHistTitle: "📈 Market & Regional Price Trend",
    mktHistSub: "City & regional median price trend over the past month and year.",
    range1M: "1M",
    range3M: "3M",
    range1Y: "1Y",
    btnFullHistory: "All Areas ↗",
    photoConflictsTitle: "📸 Same Photo, Different Prices",
    photoConflictsSub: "Catches agency markups & secret re-posts using identical photos at different prices.",
    btnScanPhotos: "🔄 Scan Photos",
    noPhotoConflictsYet: "No same-photo price conflicts detected right now — tap \"Scan Photos\" to fingerprint listing photos.",
    samePhotoSave: "Save ${s}",
    samePhotoBadge: "📸 Same Photo",
    samePhotoDiffTitle: "📸 Same Photo — Different Prices!",
    toastPhotosHashed: "Fingerprinted {n} listing photos ({rem} remaining)",
    cohortsLabel: "Observed listing-date monthly medians:",
    historyWindowNote: "{d}d window · {n} daily snapshot(s)",
    presetIdeal3r: "🎯 3r · $45k–$55k (30mkr/Center/Mir)",
    sigIdeal: "🎯 Ideal 3r ($45–55k)",
    modeSniper: "🎯 Ideal Match Sniper (Zero Spam)",
    idealRoomsLbl: "🎯 Target Rooms",
    idealMinLbl: "Min $",
    idealMaxLbl: "Max $",
    idealAreasLbl: "🎯 Target Areas (for Sniper)",
    alertMaxScanLbl: "Max Alerts / Scan",
    decoderTitle: "🧠 Smart Listing Decoder (Plain Meaning)",
    idealPerfectPill: "🎯 Ideal Match",
    idealNearPill: "👀 Near Match",
    photoAuthReal: "✓ Real Photo",
    photoAuthWide: "📐 Wide-Angle Lens",
    photoAuthRender: "⚠️ Render / Stock",
    photoAuthExt: "🏢 Exterior Only",
    photoWhatMeans: "What this photo really means for you:",
    photoAskLbl: "📞 Ask on the phone",
    photoGreenLbl: "✅ Good signs in photo",
    photoRedLbl: "🚩 Hidden risks in photo",
    photoIncludedLbl: "🛋️ Seen in photo",
    boxPlotTitle: "📦 District Price Range (P25 — Median — P75)",
    boxPlotSub: "Shaded band = $40k–$55k budget zone. See instantly where typical market prices actually sit.",
    quadTitle: "🎯 Value vs. Availability Quadrant",
    quadSub: "Top-left green quadrant = lowest $/m² + most $40k–$55k choices. Bubble size = supply. Tap any bubble.",
    yieldBoardTitle: "💹 Top Districts by Estimated Rental Yield (ROI)",
    yieldBoardSub: "Estimated annual gross rent return & payback years for a typical 2-room flat (capital protection check).",
    tabTopPicks: "AI Top 3",
    topPicksTitle: "🏆 AI Top 3 Best Buys — Ashgabat, Outskirts & Änew",
    topPicksSub: "Independent of your radars & filters. Scans live 3–4+ room flats & houses across every district, suburb & Änew city up to your budget.",
    btnTopPicksRefresh: "✨ Scan & Rank Live",
    tpCatAll: "🏆 All 4 Categories",
    tpScanning: "Scanning live TmCars across all Ashgabat districts, outskirts & Änew + ranking Top 3…",
    tpEmpty: "No qualifying 3–4+ room listings found right now. Try Refresh or increasing Max Budget.",
    tpCatBudget: "💚 Budget Value (≤ ${max}k)",
    tpCatMid: "💙 Smart Mid-Range (${min}k–${max}k)",
    tpCatPrime: "🏆 Prime Sweet Spot (${min}k–${max}k)",
    tpCatAnew: "🌿 Änew City Spotlight (≤ ${max}k)",
    tpOffer: "Offer ~${p}",
    tpWatchOut: "⚠️ Check:",
    tpWhyPick: "✨ Why Top 3:",
    tpOpenAd: "Open on TmCars ↗",
    tpScannedMeta: "Scanned {raw} live ads → {qual} clean buyable options (Ashgabat + Outskirts + Änew)",
    tpCachedBadge: "✨ Gemini AI · 6h cache ($0)",
    tpLiveBadge: "✨ Gemini AI · Live",
    tpSmartMathBadge: "⚡ Smart Math Mode",
    tpNoInTier: "No clean buyable listings in this price bracket right now.",
    tpCandidatesCount: "{n} options evaluated",
    tpTypeHouse: "🏡 House",
    tpTypeFlat: "🏢 Flat",
    tpTypeElitka: "✨ Elitka",
    tpTypeDacha: "🌿 Dacha",
    tpConvertedWarn: "⚠️ Converted {a}→{b}",
    tpOwnerTag: "👤 Owner",
    tpPropiskaTag: "✅ Clean Docs/Propiska",
    tpFurnishedTag: "🛋️ Furnished",
    tpEuroTag: "✨ Euro Remont",
    tpKarobkaTag: "🧱 Karobka",
    tpUrgentTag: "🔥 Urgent",
  },
  ru: {
    logoSub: "Недвижимость · Jaýlar",
    connecting: "Подключение…",
    scanAllShort: "Сканировать",
    newRadar: "+ Новый радар",
    tabRadars: "Радары",
    tabFeed: "Лента",
    tabPulse: "Пульс рынка",
    tabSaved: "Избранное",
    tabSettings: "Настройки",
    navFeed: "Лента",
    navPulse: "Пульс",
    navRadars: "Радары",
    navAdd: "Новый",
    navSaved: "Избр.",
    navSetup: "Настр.",
    clearDistrict: "✕ Все районы",
    pulseDistrictsTitle: "🏙️ Рейтинг районов по цене",
    pulseDistrictsSub: "Нажмите на район, чтобы открыть его объявления в ленте.",
    sortPerM2: "$/м²",
    sortMedian: "Цена",
    sortCount: "Кол-во",
    pulseDealsTitle: "🏆 Топ выгодных предложений",
    pulseDropsTitle: "📉 Недавние снижения цен",
    pulseSittingTitle: "⏳ Дольше всех в продаже (Торг!)",
    pulseSittingSub: "Объявления, которые долго не продаются — лучший повод поторговаться.",
    usdRateLabel: "Курс USD → TMT (для Пульса)",
    displayCurrencyLabel: "Валюта Пульса по умолч.",
    kpiTracked: "Отслеживается",
    kpiMedianPrice: "Медиана цены",
    kpiMedianPerM2: "Медиана / м²",
    kpiHotDeals: "Топ-сделки и фото-щит",
    kpiPricedSub: "{n} с ценой · {a} с м²",
    kpiDealsSub: "📸 {conflicts} дубль-фото · ср. {dom} дн.",
    noPulseData: "Запустите хотя бы 1 радар, чтобы увидеть графики и рейтинг районов.",
    noDealsYet: "Пока нет выгодных ниже медианы (нужно от 5 объявлений с ценой в радаре).",
    noDropsYet: "Снижений цены пока не зафиксировано — сканер проверяет цены каждые 30 мин.",
    noSittingYet: "Пока нет объявлений старше 3 дней.",
    daysOnMarket: "⏳ {d} дн. в продаже",
    adsCount: "{n} объявл.",
    mapTitle: "🗺️ Цифровая 2D-карта Ашхабада",
    mapSubtitle: "Нажмите на любой район, чтобы посмотреть цены или создать радар в 1 клик.",
    mapModeHeat: "🔥 Тепло",
    mapModeTags: "🏷️ Цены",
    mapModeAll: "📍 Все",
    legendLow: "Выгоднее",
    legendHigh: "Дороже",
    loginSubtitle: "Введите ваш личный пароль, чтобы открыть радар недвижимости.",
    loginPlaceholder: "Пароль доступа",
    loginButton: "Войти",
    invalidPassword: "Неверный пароль",
    ephemeralWarning: "⚠️ Запущено на Vercel без постоянного хранилища — подключите Private Vercel Blob или Postgres.",
    radarsTitle: "Ваши радары недвижимости",
    radarsSubtitle: "Первое сканирование тихо запоминает базу без спама. Новые объявления сразу приходят в Telegram.",
    savedTitle: "Избранные варианты",
    savedSubtitle: "Квартиры и дома, которые вы сохранили для звонка или просмотра.",
    allRadars: "Все радары",
    pillAllActive: "Все",
    pillUnread: "Новые",
    pillDrops: "📉 Скидки",
    pillBaseline: "Все + База",
    pillHidden: "🙈 Скрытые",
    refresh: "↻ Обновить",
    iosInstallTitle: "Добавить на экран «Домой» iPhone",
    iosInstallDesc: "В Safari нажмите <strong>Поделиться (⬆️)</strong> → <strong>На экран «Домой»</strong>, чтобы открывать TmCars Radar как нативное iOS-приложение.",
    tgCardTitle: "✈️ Уведомления Telegram-бота",
    tgCardDesc: "Уже подключено к <strong>your Telegram bot</strong> (Chat ID: <code>123456789</code>). Готово к работе.",
    tgEnableLabel: "Включить уведомления и команды Telegram",
    tgAdvancedCreds: "🔑 Токен бота и Chat ID (настроено)",
    openBot: "Открыть бота ↗",
    tgTokenLabel: "Токен бота (Bot Token)",
    tgChatIdLabel: "Chat ID",
    saveSettings: "Сохранить ключи",
    sendTestAlert: "✈️ Тест в Telegram",
    registerWebhook: "🔗 Обновить Webhook",
    dndCardTitle: "🌙 Тихие часы (DND) и статус",
    dndCardDesc: "Ночью сканер работает тихо, а утром присылает один аккуратный <strong>Утренний дайджест</strong>.",
    dndEnableLabel: "Включить тихие часы + Утренний дайджест",
    dndStartLabel: "Начало тихих часов",
    dndEndLabel: "Конец / Дайджест",
    timezoneLabel: "Часовой пояс",
    healthThresholdLabel: "Тревога после N ошибок",
    saveSchedule: "Сохранить",
    flushDigest: "☀️ Отправить сейчас",
    recentRunsTitle: "🩺 История сканирований",
    colTime: "Время",
    colRadar: "Радар",
    colStatus: "Статус",
    colLatency: "Скор.",
    colFetched: "Объявл.",
    colNew: "Нов.",
    colDrops: "Скид.",
    colDetails: "Инфо",
    modalNewTitle: "Новый радар недвижимости",
    modalEditTitle: "Изменить радар #{id}",
    quickPresetsLabel: "Быстрые фильтры ($40k – $55k)",
    preset30mkr: "🎯 30 мкр ($40k–$55k)",
    preset30Nearby: "🧭 30 мкр + рядом",
    presetAshBudget: "🏢 Ашхабад $40k–$55k",
    presetHouses: "🏡 План дом ($40k–$55k)",
    fNameLabel: "Название радара *",
    fNamePlaceholder: "Напр. Ашхабад 2-3 комн Элитка",
    fIntervalLabel: "Интервал проверки",
    int15m: "Каждые 15 минут",
    int30m: "Каждые 30 минут (рекомендуется)",
    int1h: "Каждый 1 час",
    int2h: "Каждые 2 часа",
    int6h: "Каждые 6 часов",
    fSubcatLabel: "Подкатегория недвижимости",
    fCityLabel: "Регион / Город",
    fDistrictsLabel: "Районы / Микрорайоны",
    subCitySearchPlaceholder: "Поиск: Мир, 11 мкр, 15…",
    fPriceStartLabel: "Цена от",
    fPriceEndLabel: "Цена до",
    fSellerLabel: "Тип продавца",
    sellerAll: "Все (Владельцы + Агентства)",
    sellerOwner: "Только владелец",
    sellerBusiness: "Только магазин / агентство",
    fPubRangeLabel: "Период публикации на TmCars",
    pubAny: "За всё время (все активные)",
    pub1h: "Последний 1 час",
    pub5h: "Последние 5 часов",
    pub1d: "Последний 1 день",
    pub3d: "Последние 3 дня",
    fSortLabel: "Сортировка",
    sortDefault: "По умолчанию (сначала новые)",
    sortPriceAsc: "Цена: по возрастанию",
    sortPriceDesc: "Цена: по убыванию",
    toggleUnpriced: "🛟 Спасение без цены (показывать без цены и искать цену в тексте)",
    togglePhoto: "📷 Только с фото",
    toggleIgnoreVip: "🚫 Скрыть VIP-объявления",
    urlPreviewLabel: "Ссылка TmCars",
    openOnTmCars: "Открыть на TmCars ↗",
    cancel: "Отмена",
    saveArmRadar: "Сохранить и запустить",
    savingScanning: "Сохранение и скан…",
    // Dynamic strings
    modeVercel: "☁️ Облако",
    modeLocal: "💻 Локально",
    dbBlob: "Blob БД",
    stActive: "● Авто 30м",
    stStopped: "● Остановлен",
    stTgReady: "✈️ Telegram ВКЛ",
    stTgNotSet: "✈️ Telegram Выкл",
    stQuietHours: "🌙 Тихие ({n} в оч.)",
    stUnhealthy: "⚠️ Ошибок: {n}",
    allRealEstate: "Вся недвижимость (Emläk)",
    allTurkmenistan: "Весь Туркменистан",
    allRegions: "Все регионы",
    subSelected: "(выбрано: {n})",
    subOptional: "(необязательно)",
    noRadarsTitle: "Создайте первый радар",
    noRadarsDesc: "Выберите быстрый шаблон ниже или нажмите <strong>＋</strong> для настройки всех фильтров TmCars.",
    noSavedTitle: "В избранном пока пусто",
    noSavedDesc: "Нажмите <strong>☆ Сохранить</strong> на любом объявлении в ленте, чтобы добавить его сюда.",
    lastScan: "Скан",
    never: "не было",
    baselinePending: "· Запуск",
    watching: "● Каждые {m}м",
    paused: "⏸ Пауза",
    errCount: "⚠️ Ошибка ({n}x)",
    onTmCars: "На TmCars",
    foundMatches: "Новых",
    radarMedian: "Медиана",
    newShort: "нов.",
    scanNow: "↻ Скан",
    btnPause: "⏸ Пауза",
    btnResume: "▶ Пуск",
    btnEdit: "✏️ Изм.",
    btnFeed: "🏠 Лента",
    pillOwner: "Владелец",
    pillAgency: "Агентство",
    pillRescue: "🛟 Без цены",
    pillNoVip: "Без VIP",
    pillDistricts: "Районов: {n}",
    pillAttrs: "Фильтров: {n}",
    noMatchesTitle: "Совпадений пока нет",
    noMatchesDesc: "Новые объявления и скидки появятся здесь автоматически.<br/>Подсказка: нажмите <strong>Все + База</strong> сверху, чтобы посмотреть уже собранные объявления.",
    priceNotListed: "Цена не указана",
    priceFromText: "(текст)",
    belowMedian: "💚 -{pct}% от медианы{basis}",
    aboveMedian: "🔴 +{pct}% к медиане{basis}",
    priceDropped: "📉 <strong>Цена снизилась на {pct}%</strong>",
    badgeNew: "НОВОЕ",
    badgeBaseline: "База",
    noPhoto: "Нет фото",
    btnSaved: "★ Сохр.",
    btnSave: "☆ Сохр.",
    btnSeen: "✓ Просм.",
    btnShare: "📤",
    btnOpen: "TmCars ↗",
    noScansYet: "Сканирований пока не было.",
    deleteConfirm: "Удалить радар «{name}» и историю его совпадений?",
    toastBaselineArmed: "База собрана ({n} объявлений запомнено тихо)",
    toastScanOk: "Скан ОК: {new} новых",
    toastScanFail: "Ошибка скана: {err}",
    toastResumed: "Радар запущен",
    toastPaused: "Радар на паузе",
    toastDeleted: "Радар удалён",
    toastUpdated: "Радар обновлён!",
    toastCreatedArmed: "Радар запущен! База: {n} объявл. (на TmCars: {total}).",
    toastCreated: "Радар создан!",
    toastCreatedScanRetry: "Радар сохранён! Сбой связи с TmCars — нажмите ↻ Скан.",
    zoneAll: "✅ Все",
    zoneClear: "✕ Сброс",
    zoneOther: "Другие",
    sortNewest: "🕒 Сначала новые",
    sortBestScore: "⚡ Лучший рейтинг",
    sortPriceLow: "⬆️ Цена: дешевле",
    sortPriceHigh: "⬇️ Цена: дороже",
    sortPpm2: "📐 Лучшая $/м²",
    sortBestDeal: "🔥 Лучшие скидки",
    sortAreaBig: "📏 Больше м²",
    sortSotokBig: "🌿 Больше соток",
    sortOldest: "⏳ Дольше в продаже",
    feedSearchPlaceholder: "Поиск: район, 30 мкр, сотки, хозяин…",
    feedPriceMinPh: "От $",
    feedPriceMaxPh: "До $",
    feedTypeLabel: "Тип:",
    typeAll: "Все",
    typeHouse: "🏡 Дома",
    typeFlat: "🏢 Кварт.",
    typeElitka: "✨ Элитки",
    feedRoomsLabel: "Комн:",
    roomsAny: "Любые",
    sigOwner: "👤 Хозяин",
    sigUrgent: "🔥 Срочно",
    sigPhoto: "📷 С фото",
    sigPriced: "💰 С ценой",
    sigHideVip: "🚫 Без VIP",
    sigHideRisks: "🛡️ Без ипотеки/сноса",
    resetFilters: "✕ Сброс",
    showingCount: "Показано {shown} из {total}",
    badgeHouse: "🏡 Дом",
    badgeDacha: "🌿 Дача",
    badgeElitka: "✨ Элитка",
    badgeOwnerText: "👤 Хозяин",
    badgeUrgent: "🔥 Срочно",
    badgeDocs: "📄 Док. готовы",
    badgeIpoteka: "🏦 Ипотека",
    badgeKarobka: "🧱 Коробка",
    badgeDemolition: "⚠️ Под снос",
    sotokShort: "сот",
    roomsShort: "к",
    jumpOpp: "⚡ Звонить",
    jumpMap: "🗺️ Карта",
    jumpCharts: "📈 Графики",
    jumpRooms: "🚪 Комнаты",
    jumpSignals: "🛡️ Сигналы",
    jumpDistricts: "🏙️ Районы",
    oppBoardTitle: "⚡ Топ-доска возможностей — Звонить первыми",
    oppBoardSub: "Оценка 0–99: скидка от медианы, от хозяина, срочность, документы, дни в продаже и риски.",
    histTitle: "📊 Распределение цен и ваш бюджет",
    histSub: "Зелёные столбцы = ваш бюджет $40k–$55k. Нажмите на столбец, чтобы открыть в ленте.",
    scatterTitle: "🎯 Карта выгоды — Цена vs Площадь (м²)",
    scatterSub: "Точки ниже пунктирной линии дают больше м² за меньшие деньги. Нажмите на точку.",
    roomsMatrixTitle: "🚪 Цены по числу комнат",
    roomsMatrixSub: "Нажмите на строку, чтобы отфильтровать ленту по комнатам.",
    typeMatrixTitle: "🏡 Дома vs Квартиры vs Элитки",
    typeMatrixSub: "Сравнение рынка по типам недвижимости.",
    signalsTitle: "🛡️ Сигналы рынка и риски",
    signalsSub: "Находите хозяев и срочные продажи — и сразу видите риски ипотеки или сноса.",
    activityTitle: "📅 Поток объявлений по дням",
    activitySub: "Сколько новых объявлений собрали ваши радары за последние дни.",
    compareTitle: "⚖️ Сравнение избранных вариантов",
    compareSub: "Лучшая цена, $/м², площадь и рейтинг выделены зелёным.",
    qBargain: "P25 Выгодно",
    qMedian: "P50 Медиана",
    qHigh: "P75 Дорого",
    fairValueLine: "Рыночная",
    noScatterData: "Нужно минимум 2 объявления с ценой и м² для графика.",
    noMatrixData: "Пока недостаточно данных.",
    bench30VsCity: "🎯 30 мкр vs Остальной Ашхабад",
    benchCheaper: "💚 на {pct}% дешевле города",
    benchPricier: "🔴 на +{pct}% дороже города",
    rsnDeepDiscount: "🔥 Супер-цена",
    rsnBelowMedian: "💚 Ниже медианы",
    rsnGoodValue: "💚 Выгодно",
    rsnPriceDrop: "📉 Скидка",
    rsnOwner: "👤 Хозяин",
    rsnUrgent: "🔥 Срочно",
    rsnDocs: "📄 Док.",
    rsnNegLong: "⏳ 14+ дн. торг",
    rsnNeg: "⏳ 7+ дн. торг",
    rsnIpoteka: "🏦 Ипотека",
    rsnDemolition: "⚠️ Под снос",
    rsnKarobka: "🧱 Коробка",
    rsnOverpriced: "🔴 Дорого",
    cmpMetric: "Параметр",
    cmpScore: "⚡ Рейтинг",
    cmpPrice: "💰 Цена",
    cmpArea: "📐 Площадь",
    cmpPpm2: "📊 $/м²",
    cmpDistrict: "📍 Район",
    cmpDom: "⏳ Дней",
    cmpSignals: "🛡️ Сигналы",
    pviewOverview: "⚡ Обзор",
    pviewMap: "🗺️ Карта",
    pviewAnalytics: "📈 Аналитика",
    quickLaunchLbl: "Быстрый запуск:",
    sysStatusTitle: "⚡ Статус системы и облака",
    camCore: "🎯 Центр",
    cam30mkr: "⭐ 30 мкр",
    camMir: "🏙️ Мир и 1–11",
    camHouses: "🏡 Дома С/З",
    camMetro: "🌐 Весь город",
    viewList: "📋 Список",
    viewCards: "🃏 Карточки",
    grpFlat: "↕️ Все",
    grpArea: "📍 Район",
    grpTier: "💰 Цена",
    btnNote: "📝 Заметка",
    notePrompt: "Личная заметка по объекту (оставьте пустым, чтобы удалить):",
    noteSaved: "Заметка сохранена!",
    fromPrice: "от {p}",
    tierUnpriced: "Без цены",
    cmpNote: "📝 Заметка",
    alertModeLabel: "Режим уведомлений",
    modeSmart: "🎯 Умный: выгодные + 30 мкр",
    modeDeals: "🔥 Только A+ сделки",
    modeAll: "📢 Все новые (одним списком)",
    alertScoreLabel: "Мин. рейтинг (⚡)",
    alertPrioLabel: "Приоритетный район (всегда слать)",
    alertBundleLabel: "📦 Объединять 2+ объявл. в 1 сообщение",
    alertSkipVipLabel: "🚫 Не слать VIP-объявления",
    alertSkipRisksLabel: "🛡️ Скрывать Ипотеку и Под снос",
    saveAlertRules: "Сохранить правила",
    scopeMarket: "🌍 Весь рынок",
    scopeRadars: "📡 Мои радары",
    zonesMatrixTitle: "🧭 Сравнение 5 зон Ашхабада (весь рынок)",
    zonesMatrixSub: "Реальная рыночная медиана цены, $/м² и доля вариантов в $40k–$55k по 5 зонам.",
    scopeBannerMarket: "Независимый срез TmCars: {total} объявл. по Ашхабаду · {dists} районов · {sampled} проверено (без выбросов и ипотек)",
    scopeBannerRadars: "Показана статистика только по вашим активным радарам.",
    toastScannedAll: "Просканировано радаров: {n}",
    toastSettingsSaved: "Настройки сохранены!",
    toastTestSent: "Тест отправлен в Telegram! ✈️",
    toastWebhookOk: "Telegram Webhook подключён!",
    toastDigestSent: "Утренний дайджест отправлен ({n})",
    toastNoQueued: "Очередь пуста",
    toastLinkCopied: "Ссылка скопирована!",
    toastPresetLoaded: "Шаблон загружен — настройте или нажмите Сохранить!",
    histTrendTitle: "📈 История цен и тренды по районам",
    histTrendSub: "Ежедневные срезы автоматически собираются по всем 58 районам Ашхабада.",
    histCityAll: "🌍 Весь Ашхабад (медиана)",
    btnUpdateCensus: "🔄 Обновить срез",
    sendWeeklyMacro: "📈 Макро-сводка",
    toastMacroSent: "Макро-сводка отправлена в Telegram! 📈",
    toastCensusDone: "Обновлено районов: {n} (осталось на сегодня: {rem})",
    pipeAll: "Все",
    pipeWatching: "👀 Смотрю",
    pipeCalled: "📞 Звонил",
    pipeVisited: "🏠 Осмотрел",
    pipeNegotiating: "🤝 Торг",
    pipeRejected: "❌ Отсев",
    fairValueLbl: "Справедливая цена (AVM)",
    negotiationLbl: "Потенциал торга",
    turnkeyLbl: "Под ключ и доходность",
    dupClusterLbl: "Возможные дубли / копии у маклеров",
    roiAsIs: "Без ремонта",
    roiCosmetic: "Косметика",
    roiFull: "Капремонт",
    inspectTitle: "🏠 Чек-лист осмотра и оценка",
    chkDocs: "Документы / прописка",
    chkStructure: "Не угловая / крыша",
    chkUtilities: "Вода и отопление",
    chkBuilding: "Лифт и подъезд",
    chkYard: "Двор и парковка",
    chkDebt: "Без долгов/обременений",
    cmpFair: "От справедл.",
    cmpAllIn: "Под ключ",
    cmpYield: "Аренда ROI",
    cmpStage: "Этап",
    cmpInspect: "Осмотр",
    toastSavedPipe: "Этап сделки обновлён",
    toastSavedInspect: "Чек-лист осмотра сохранён",
    themeTitle: "🎨 Тема оформления",
    themeSubtitle: "Выберите цветовую схему — применяется мгновенно и синхронизируется.",
    themeMidnight: "Midnight",
    themeVscode: "VS Code Dark+",
    themeKarakum: "Каракум Золото",
    themeNord: "Nord Frost",
    themeLight: "VS Light+",
    aiCardTitle: "✨ ИИ-советник Gemini (Бесплатный тариф)",
    aiCardSub: "Аудит объявлений, проверка фото, скрипт торга и умный конструктор радаров. Кэшируется навсегда ($0).",
    aiEnableLabel: "Включить ИИ-инструменты Gemini (0 вызовов в фоне)",
    aiKeyLabel: "Ключ Gemini API (бесплатно в AI Studio)",
    aiLimitLabel: "Дневной лимит (защита квоты)",
    btnSaveAi: "Сохранить ИИ",
    btnTestAi: "✨ Проверить",
    btnGetFreeKey: "Получить ключ ↗",
    aiRadarLabel: "✨ ИИ-конструктор фильтров (пишите на RU / TM / EN)",
    aiRadarPh: "напр. 30 мкр 2 комн от хозяина $45k-$52k, не коробка",
    btnAiFill: "✨ Заполнить",
    btnAiCompare: "🤖 ИИ выбор лучшего",
    btnAiAudit: "🧠 ИИ-аудит",
    btnAiPhoto: "📸 Проверка фото",
    btnAiScript: "💬 Скрипт торга",
    aiThinking: "Анализирую…",
    aiCopyScript: "📋 Скопировать текст",
    toastScriptCopied: "Текст для переговоров скопирован!",
    toastAiSaved: "Настройки ИИ сохранены!",
    toastAiTestOk: "Gemini подключён ({model})! ✨",
    aiBriefTitle: "🧭 ИИ-штурман покупателя — Сводка дня",
    aiBriefSub: "Показывает кому звонить в первую очередь, какие ловушки обойти и лучший шаг сегодня (кэш 6ч).",
    btnAiBriefing: "✨ Запустить сводку",
    aiBriefEmpty: "Нажмите «✨ Запустить сводку» — ИИ проверит ваши объявления и рынок Ашхабада, выделив лучшие шансы и ловушки.",
    mktHistTitle: "📈 Тренд цен рынка и районов",
    mktHistSub: "Динамика медианных цен города и районов за месяц и год.",
    range1M: "1М",
    range3M: "3М",
    range1Y: "1Г",
    btnFullHistory: "Все районы ↗",
    photoConflictsTitle: "📸 Одинаковые фото — разные цены",
    photoConflictsSub: "Ловит наценки маклеров и скрытые перепубликации с тем же фото по другой цене.",
    btnScanPhotos: "🔄 Проверить фото",
    noPhotoConflictsYet: "Конфликтов цен по одинаковым фото пока не найдено — нажмите «Проверить фото» для сканирования.",
    samePhotoSave: "Экономия ${s}",
    samePhotoBadge: "📸 То же фото",
    samePhotoDiffTitle: "📸 Одинаковое фото — разные цены!",
    toastPhotosHashed: "Проверено {n} фото объявлений (осталось {rem})",
    cohortsLabel: "Наблюдаемые медианы по месяцам публикации:",
    historyWindowNote: "Окно {d} дн. · {n} срезов",
    presetIdeal3r: "🎯 3к · $45k–$55k (30мкр/Центр/Мир)",
    sigIdeal: "🎯 Идеал 3к ($45–55k)",
    modeSniper: "🎯 Снайпер идеала (Без спама)",
    idealRoomsLbl: "🎯 Комнат",
    idealMinLbl: "От $",
    idealMaxLbl: "До $",
    idealAreasLbl: "🎯 Целевые районы (Снайпер)",
    alertMaxScanLbl: "Макс. алертов / скан",
    decoderTitle: "🧠 Расшифровка объявления (простым языком)",
    idealPerfectPill: "🎯 Идеальный вариант",
    idealNearPill: "👀 Близко к цели",
    photoAuthReal: "✓ Реальное фото",
    photoAuthWide: "📐 Широкий угол",
    photoAuthRender: "⚠️ Рендер / Сток",
    photoAuthExt: "🏢 Только фасад",
    photoWhatMeans: "Что это фото реально значит для вас:",
    photoAskLbl: "📞 Что спросить по телефону",
    photoGreenLbl: "✅ Плюсы на фото",
    photoRedLbl: "🚩 Скрытые риски на фото",
    photoIncludedLbl: "🛋️ Видно на фото",
    boxPlotTitle: "📦 Разброс цен по районам (P25 — Медиана — P75)",
    boxPlotSub: "Зелёная полоса = ваш бюджет $40k–$55k. Сразу видно, где реальный рынок попадает в цель.",
    quadTitle: "🎯 Квадрант: Выгода ($/м²) vs Выбор ($40k–$55k)",
    quadSub: "Верхний левый угол = самый низкий $/м² и больше всего вариантов в бюджете. Нажмите на круг.",
    yieldBoardTitle: "💹 Рейтинг районов по арендной доходности (ROI)",
    yieldBoardSub: "Ориентировочная годовая доходность и окупаемость типовой 2-комнатной квартиры (защита капитала).",
    tabTopPicks: "ИИ Топ-3",
    topPicksTitle: "🏆 ИИ Топ-3 лучших вариантов — Ашхабад, окраины и Аннау",
    topPicksSub: "Независимо от радаров и фильтров. Живой поиск 3–4+ комн. квартир и домов по всем районам, окраинам и г. Аннау в вашем бюджете.",
    btnTopPicksRefresh: "✨ Обновить Топ-3",
    tpCatAll: "🏆 Все 4 категории",
    tpScanning: "Сканирую живой TmCars по всему Ашхабаду, окраинам и г. Аннау и выбираю Топ-3…",
    tpEmpty: "Подходящих 3–4+ комн. вариантов сейчас не найдено. Нажмите «Обновить» или увеличьте бюджет.",
    tpCatBudget: "💚 Бюджетный выбор (до ${max}k)",
    tpCatMid: "💙 Золотая середина (${min}k–${max}k)",
    tpCatPrime: "🏆 Лучшее в бюджете (${min}k–${max}k)",
    tpCatAnew: "🌿 Город Аннау — Топ-3 (до ${max}k)",
    tpOffer: "Торг ~${p}",
    tpWatchOut: "⚠️ Проверить:",
    tpWhyPick: "✨ Почему в Топ-3:",
    tpOpenAd: "Открыть на TmCars ↗",
    tpScannedMeta: "Проверено {raw} живых объявлений → {qual} чистых вариантов (Ашхабад + окраины + Аннау)",
    tpCachedBadge: "✨ Gemini ИИ · кэш 6ч ($0)",
    tpLiveBadge: "✨ Gemini ИИ · свежий скан",
    tpSmartMathBadge: "⚡ Умный расчёт",
    tpNoInTier: "В этой ценовой категории сейчас нет чистых вариантов.",
    tpCandidatesCount: "оценено {n} вар.",
    tpTypeHouse: "🏡 Дом",
    tpTypeFlat: "🏢 Квартира",
    tpTypeElitka: "✨ Элитка",
    tpTypeDacha: "🌿 Дача",
    tpConvertedWarn: "⚠️ Переделка {a}→{b}",
    tpOwnerTag: "👤 Хозяин",
    tpPropiskaTag: "✅ Документы/Прописка",
    tpFurnishedTag: "🛋️ С мебелью",
    tpEuroTag: "✨ Евроремонт",
    tpKarobkaTag: "🧱 Коробка",
    tpUrgentTag: "🔥 Срочно",
  },
  tm: {
    logoSub: "Emläk · Jaýlar",
    connecting: "Birikdirilýär…",
    scanAllShort: "Ählisini barla",
    newRadar: "+ Täze radar",
    tabRadars: "Radarlar",
    tabFeed: "Lenta",
    tabPulse: "Bazar pulsy",
    tabSaved: "Saýlananlar",
    tabSettings: "Sazlamalar",
    navFeed: "Lenta",
    navPulse: "Puls",
    navRadars: "Radarlar",
    navAdd: "Täze",
    navSaved: "Saýl.",
    navSetup: "Sazl.",
    clearDistrict: "✕ Ähli etraplar",
    pulseDistrictsTitle: "🏙️ Etraplaryň baha reýtingi",
    pulseDistrictsSub: "Lentada bildirişlerini görmek üçin islendik etraba basyň.",
    sortPerM2: "$/m²",
    sortMedian: "Baha",
    sortCount: "Sany",
    pulseDealsTitle: "🏆 Ortaçadan arzan iň gowy teklipler",
    pulseDropsTitle: "📉 Soňky arzanlamalar",
    pulseSittingTitle: "⏳ Bazarda iň uzak duranlar (Söwda ediň!)",
    pulseSittingSub: "Uzak wagt satylman duran jaýlarda bahadan has gowy düşürmek bolýar.",
    usdRateLabel: "USD → TMT hümmeti (Bazar pulsy üçin)",
    displayCurrencyLabel: "Pulsyň esasy pul birligi",
    kpiTracked: "Jemi bildiriş",
    kpiMedianPrice: "Ortaça baha",
    kpiMedianPerM2: "Ortaça / m²",
    kpiHotDeals: "A+ teklipler we surat galkany",
    kpiPricedSub: "{n} bahaly · {a} m² görkezilen",
    kpiDealsSub: "📸 {conflicts} meňzeş surat · ort. {dom}g",
    noPulseData: "Bazar pulsy we etraplaryň grafigi üçin azyndan 1 radary işlediň.",
    noDealsYet: "Häzirlikçe ortaça bahadan arzan teklip ýok (azyndan 5 bahaly bildiriş gerek).",
    noDropsYet: "Häzirlikçe arzanlama ýok — her 30 minutlyk barlag bahalary awtomatiki yzarlaýar.",
    noSittingYet: "3 günden köp duran bildiriş heniz ýok.",
    daysOnMarket: "⏳ {d}g bazarda",
    adsCount: "{n} bild.",
    mapTitle: "🗺️ Aşgabadyň 2D Radar Kartasy",
    mapSubtitle: "Bahalary görmek ýa-da 1 basyşda radar açmak üçin islendik etraba basyň.",
    mapModeHeat: "🔥 Ýylylyk",
    mapModeTags: "🏷️ Bahalar",
    mapModeAll: "📍 Ählisi",
    legendLow: "Arzan",
    legendHigh: "Gymmat",
    loginSubtitle: "Emläk Radaryny açmak üçin giriş parolyny giriziň.",
    loginPlaceholder: "Giriş paroly",
    loginButton: "Içeri gir",
    invalidPassword: "Parol nädogry",
    ephemeralWarning: "⚠️ Vercel-de hemişelik bazasyz işleýär — maglumatlar saklanar ýaly Private Blob ýa-da Postgres birikdiriň.",
    radarsTitle: "Siziň Emläk Radarlaryňyz",
    radarsSubtitle: "Ilkinji barlag bar bolan bildirişleri sessiz ýazýar. Ondan soň her täze jaý Telegram-a gelýär.",
    savedTitle: "Saýlanan jaýlar",
    savedSubtitle: "Deňeşdirmek, jaň etmek ýa-da görmek üçin saýlap alan jaýlaryňyz.",
    allRadars: "Ähli radarlar",
    pillAllActive: "Ählisi",
    pillUnread: "Täze",
    pillDrops: "📉 Arzanlamalar",
    pillBaseline: "Ählisi + Baza",
    pillHidden: "🙈 Gizlenen",
    refresh: "↻ Täzele",
    iosInstallTitle: "iPhone baş ekranyna goşuň",
    iosInstallDesc: "Safari-de <strong>Paýlaş (⬆️)</strong> → <strong>Baş ekrana goş</strong> basyň — TmCars Radar edil programma ýaly doly ekranda açylar.",
    tgCardTitle: "✈️ Telegram-bot habarnamalary",
    tgCardDesc: "<strong>your Telegram bot</strong> bilen birikdirilen (Chat ID: <code>123456789</code>). Habarnama ugratmaga taýyn.",
    tgEnableLabel: "Telegram habarnamalaryny we buýruklaryny aç",
    tgAdvancedCreds: "🔑 Bot Token we Chat ID (sazlanan)",
    openBot: "Boty aç ↗",
    tgTokenLabel: "Bot Token",
    tgChatIdLabel: "Chat ID",
    saveSettings: "Açarlary ýatda sakla",
    sendTestAlert: "✈️ Telegram-a synag ugrat",
    registerWebhook: "🔗 Webhook täzele",
    dndCardTitle: "🌙 Ümsüm sagatlar (DND) we ýagdaý",
    dndCardDesc: "Gije skaner sessiz işleýär, ertir bolsa bir tertipli <strong>Ertirki jemleme</strong> ugradýar.",
    dndEnableLabel: "Ümsüm sagatlary + Ertirki jemlemäni aç",
    dndStartLabel: "Başlanýan wagty",
    dndEndLabel: "Gutarýan / Jemleme",
    timezoneLabel: "Wagt zolagy",
    healthThresholdLabel: "N näsazlykdan soň duýduryş",
    saveSchedule: "Tertibi sakla",
    flushDigest: "☀️ Häzir ugrat",
    recentRunsTitle: "🩺 Soňky barlag taryhy",
    colTime: "Wagt",
    colRadar: "Radar",
    colStatus: "Ýagdaý",
    colLatency: "Tizlik",
    colFetched: "Bild.",
    colNew: "Täze",
    colDrops: "Arzan.",
    colDetails: "Maglumat",
    modalNewTitle: "Täze Emläk Radary",
    modalEditTitle: "Radary üýtget #{id}",
    quickPresetsLabel: "Taýyn şablonlar ($40k – $55k)",
    preset30mkr: "🎯 30 mkr ($40k–$55k)",
    preset30Nearby: "🧭 30 mkr + golaýy",
    presetAshBudget: "🏢 Aşgabat $40k–$55k",
    presetHouses: "🏡 Plan jaý ($40k–$55k)",
    fNameLabel: "Radaryň ady *",
    fNamePlaceholder: "mysal: Aşgabat 2-3 otag Eýesinden",
    fIntervalLabel: "Barlag aralygy",
    int15m: "Her 15 minut",
    int30m: "Her 30 minut (maslahat)",
    int1h: "Her 1 sagat",
    int2h: "Her 2 sagat",
    int6h: "Her 6 sagat",
    fSubcatLabel: "Emläk bölümi",
    fCityLabel: "Welaýat / Şäher",
    fDistrictsLabel: "Etraplar / Mikroraýonlar",
    subCitySearchPlaceholder: "Gözle: Parahat, 30 mkr, 11 mkr…",
    fPriceStartLabel: "Bahasy (başlap)",
    fPriceEndLabel: "Bahasy (çenli)",
    fSellerLabel: "Satyjy görnüşi",
    sellerAll: "Ählisi (Eýesi + Rieltor)",
    sellerOwner: "Diňe eýesinden",
    sellerBusiness: "Diňe biznes / rieltor",
    fPubRangeLabel: "TmCars goýlan wagty",
    pubAny: "Islendik wagt (Ähli işjeň bildirişler)",
    pub1h: "Soňky 1 sagat",
    pub5h: "Soňky 5 sagat",
    pub1d: "Soňky 1 gün",
    pub3d: "Soňky 3 gün",
    fSortLabel: "Tertip",
    sortDefault: "Adaty (Täzeler öňde)",
    sortPriceAsc: "Baha: Arzan → Gymmat",
    sortPriceDesc: "Baha: Gymmat → Arzan",
    toggleUnpriced: "🛟 Bahasyz bildirişleri hem sakla (tekstden bahany oka)",
    togglePhoto: "📷 Diňe suratly",
    toggleIgnoreVip: "🚫 VIP bildirişleri görkezme",
    urlPreviewLabel: "Taýýar TmCars salgysy",
    openOnTmCars: "TmCars-da aç ↗",
    cancel: "Ýatyr",
    saveArmRadar: "Sakla we işlet",
    savingScanning: "Saklanýar we barlanýar…",
    modeVercel: "☁️ Bulut",
    modeLocal: "💻 Lokal",
    dbBlob: "Blob Baza",
    stActive: "● 30m Awto",
    stStopped: "● Duruzylan",
    stTgReady: "✈️ Telegram AÇYK",
    stTgNotSet: "✈️ Telegram ýapyk",
    stQuietHours: "🌙 Ümsüm ({n} nobatda)",
    stUnhealthy: "⚠️ {n} näsazlyk",
    allRealEstate: "Ähli emläk (Jaýlar)",
    allTurkmenistan: "Ähli Türkmenistan",
    allRegions: "Ähli welaýatlar",
    subSelected: "({n} saýlanan)",
    subOptional: "(hökmany däl)",
    noRadarsTitle: "Ilkinji radaryňyzy açyň",
    noRadarsDesc: "Aşakdaky taýyn şablonlardan saýlaň ýa-da <strong>＋</strong> basyp TmCars süzgüçlerini sazlaň.",
    noSavedTitle: "Saýlanan jaý heniz ýok",
    noSavedDesc: "Lentada islendik jaýyň ýanyndaky <strong>☆ Sakla</strong> düwmesine basyň.",
    lastScan: "Barlandy",
    never: "entek ýok",
    baselinePending: "· Taýýarlanýar",
    watching: "● Her {m}m",
    paused: "⏸ Duruzylan",
    errCount: "⚠️ Ýalňyş ({n}x)",
    onTmCars: "TmCars-da",
    foundMatches: "Täze tapylan",
    radarMedian: "Ortaça",
    newShort: "täze",
    scanNow: "↻ Barla",
    btnPause: "⏸ Duruz",
    btnResume: "▶ Dowam et",
    btnEdit: "✏️ Üýtget",
    btnFeed: "🏠 Lenta",
    pillOwner: "Eýesi",
    pillAgency: "Rieltor",
    pillRescue: "🛟 Bahasyz",
    pillNoVip: "VIP-siz",
    pillDistricts: "{n} etrap",
    pillAttrs: "{n} süzgüç",
    noMatchesTitle: "Täze bildiriş heniz ýok",
    noMatchesDesc: "Täze TmCars bildirişleri we arzanlamalar şu ýerde awtomatiki peýda bolar.<br/>Maslahat: Häzir bar bolan jaýlary görmek üçin ýokarda <strong>Ählisi + Baza</strong> basyň.",
    priceNotListed: "Bahasy görkezilmedik",
    priceFromText: "(tekstden)",
    belowMedian: "💚 ortaça bahadan {pct}% arzan{basis}",
    aboveMedian: "🔴 ortaça bahadan +{pct}%{basis}",
    priceDropped: "📉 <strong>Baha düşdi {pct}%</strong>",
    badgeNew: "TÄZE",
    badgeBaseline: "Baza",
    noPhoto: "Suratsyz",
    btnSaved: "★ Saýlanan",
    btnSave: "☆ Sakla",
    btnSeen: "✓ Görüldi",
    btnShare: "📤",
    btnOpen: "TmCars ↗",
    noScansYet: "Heniz barlag geçirilmedi.",
    deleteConfirm: "\"{name}\" radaryny we taryhyny öçürmelimi?",
    toastBaselineArmed: "Baza ýygnaldy ({n} bildiriş sessiz ýazyldy)",
    toastScanOk: "Barlag OK: {new} täze",
    toastScanFail: "Barlag şowsuz: {err}",
    toastResumed: "Radar işledildi",
    toastPaused: "Radar duruzyldy",
    toastDeleted: "Radar öçürildi",
    toastUpdated: "Radar täzelendi!",
    toastCreatedArmed: "Radar işledi! {n} bildiriş ýazyldy (TmCars-da {total}).",
    toastCreated: "Radar döredildi!",
    toastCreatedScanRetry: "Radar saklandy! TmCars birikmesi wagtlaýyn kesildi — ↻ Barla basyň.",
    zoneAll: "✅ Ählisi",
    zoneClear: "✕ Arassala",
    zoneOther: "Başga",
    sortNewest: "🕒 Iň täze",
    sortBestScore: "⚡ Iň ýokary bal",
    sortPriceLow: "⬆️ Baha: Arzan → Gymmat",
    sortPriceHigh: "⬇️ Baha: Gymmat → Arzan",
    sortPpm2: "📐 Iň amatly $/m²",
    sortBestDeal: "🔥 Iň peýdaly",
    sortAreaBig: "📏 Iň uly m²",
    sortSotokBig: "🌿 Iň uly ýer (sot)",
    sortOldest: "⏳ Iň uzak duran",
    feedSearchPlaceholder: "Gözle: etrap, sotok, eýesinden, otag…",
    feedPriceMinPh: "Min $",
    feedPriceMaxPh: "Maks $",
    feedTypeLabel: "Görnüş:",
    typeAll: "Ählisi",
    typeHouse: "🏡 Plan jaýlar",
    typeFlat: "🏢 Kwartira",
    typeElitka: "✨ Elitka",
    feedRoomsLabel: "Otag:",
    roomsAny: "Islendik",
    sigOwner: "👤 Eýesinden",
    sigUrgent: "🔥 Gyssagly",
    sigPhoto: "📷 Suratly",
    sigPriced: "💰 Bahaly",
    sigHideVip: "🚫 VIP-siz",
    sigHideRisks: "🛡️ Ipoteka/Snos-syz",
    resetFilters: "✕ Arassala",
    showingCount: "Görkezilýär: {shown} / {total}",
    badgeHouse: "🏡 Plan jaý",
    badgeDacha: "🌿 Daça",
    badgeElitka: "✨ Elitka",
    badgeOwnerText: "👤 Eýesi",
    badgeUrgent: "🔥 Gyssagly",
    badgeDocs: "📄 Dokument taýyn",
    badgeIpoteka: "🏦 Ipoteka",
    badgeKarobka: "🧱 Karobka",
    badgeDemolition: "⚠️ Döwülmeli",
    sotokShort: "sot",
    roomsShort: "ot",
    jumpOpp: "⚡ Ilki jaň et",
    jumpMap: "🗺️ 2D Karta",
    jumpCharts: "📈 Grafik",
    jumpRooms: "🚪 Otaglar",
    jumpSignals: "🛡️ Signallar",
    jumpDistricts: "🏙️ Etraplar",
    oppBoardTitle: "⚡ Iň gowy mümkinçilikler — Ilki jaň ediň",
    oppBoardSub: "Ortaça bahadan arzanlygy, eýesi, gyssaglylygy, dokumenti we töwekgelçilikleri boýunça 0–99 bal.",
    histTitle: "📊 Bahalaryň paýlanyşy we maksat zolagy",
    histSub: "Ýaşyl sütünler = $40k–$55k maksat zolagy. Lentada görmek üçin sütünlere basyň.",
    scatterTitle: "🎯 Baha vs Meýdan (m²) kartasy",
    scatterSub: "Çyzykdan aşakdaky nokatlar — puluňyza has köp m². Barlamak üçin nokada basyň.",
    roomsMatrixTitle: "🚪 Otag sanyna görä bahalar",
    roomsMatrixSub: "Otag sany boýunça süzmek üçin setire basyň.",
    typeMatrixTitle: "🏡 Plan jaý vs Kwartira vs Elitka",
    typeMatrixSub: "Emläk görnüşleri boýunça bazar deňeşdirmesi.",
    signalsTitle: "🛡️ Alyjy signallary we töwekgelçilikler",
    signalsSub: "Eýesinden we gyssagly teklipleri tapyň, ipoteka we döwülmeli jaýlary öňünden görüň.",
    activityTitle: "📅 Günlik täze bildiriş akymy",
    activitySub: "Soňky günlerde radarlaryňyzda tapylan täze bildirişleriň sany.",
    compareTitle: "⚖️ Finalistleri deňeşdirmek tablisasy",
    compareSub: "Iň arzan baha, iň gowy $/m², iň uly meýdan we iň ýokary bal ýaşyl reňkde.",
    qBargain: "P25 Arzan",
    qMedian: "P50 Ortaça",
    qHigh: "P75 Ýokary",
    fairValueLine: "Adalatly baha",
    noScatterData: "Kartany çyzmak üçin bahasy we m² görkezilen azyndan 2 bildiriş gerek.",
    noMatrixData: "Otag/görnüş boýunça maglumat heniz ýok.",
    bench30VsCity: "🎯 30 mkr vs Aşgabat ortaça",
    benchCheaper: "💚 şäher ortaça bahasyndan {pct}% arzan",
    benchPricier: "🔴 şäher ortaça bahasyndan +{pct}% gymmat",
    rsnDeepDiscount: "🔥 Örän arzan",
    rsnBelowMedian: "💚 Ortaçadan arzan",
    rsnGoodValue: "💚 Amatly baha",
    rsnPriceDrop: "📉 Baha düşdi",
    rsnOwner: "👤 Eýesi",
    rsnUrgent: "🔥 Gyssagly",
    rsnDocs: "📄 Dokument",
    rsnNegLong: "⏳ 14g+ söwda",
    rsnNeg: "⏳ 7g+ söwda",
    rsnIpoteka: "🏦 Ipoteka",
    rsnDemolition: "⚠️ Döwülmeli",
    rsnKarobka: "🧱 Karobka",
    rsnOverpriced: "🔴 Gymmat",
    cmpMetric: "Görkeziji",
    cmpScore: "⚡ Bal",
    cmpPrice: "💰 Baha",
    cmpArea: "📐 Meýdan",
    cmpPpm2: "📊 $/m²",
    cmpDistrict: "📍 Etrap",
    cmpDom: "⏳ Gün",
    cmpSignals: "🛡️ Signallar",
    pviewOverview: "⚡ Gysgaça",
    pviewMap: "🗺️ Karta we Etrap",
    pviewAnalytics: "📈 Bazar magl.",
    quickLaunchLbl: "Çalt aç:",
    sysStatusTitle: "⚡ Ulgam we bulut ýagdaýy",
    camCore: "🎯 Merkez",
    cam30mkr: "⭐ 30 mkr",
    camMir: "🏙️ Parahat 1–8",
    camHouses: "🏡 Plan jaýlar",
    camMetro: "🌐 Ähli Aşgabat",
    viewList: "📋 Sanaw",
    viewCards: "🃏 Kartoçka",
    grpFlat: "↕️ Ählisi",
    grpArea: "📍 Etrap",
    grpTier: "💰 Baha",
    btnNote: "📝 Bellik",
    notePrompt: "Bu jaý üçin şahsy bellik ýazyň (boş goýsaňyz öçüriler):",
    noteSaved: "Bellik saklandy!",
    fromPrice: "{p}-dan",
    tierUnpriced: "Bahasyz / Jaň etmeli",
    cmpNote: "📝 Bellik",
    alertModeLabel: "Habarnama hili (Spam-syz)",
    modeSmart: "🎯 Akylly: gowy + 30 mkr",
    modeDeals: "🔥 Diňe A+ teklipler",
    modeAll: "📢 Ähli täzeler (birleşdirilen)",
    alertScoreLabel: "Min bal (⚡)",
    alertPrioLabel: "Esasy etrap (arassa teklipler hökman gelsin)",
    alertBundleLabel: "📦 2+ täze jaýy 1 habara birleşdir",
    alertSkipVipLabel: "🚫 VIP / rieltor gaýtalanmalaryny geç",
    alertSkipRisksLabel: "🛡️ Ipoteka we döwülmeli jaýlary geç",
    saveAlertRules: "Düzgünleri sakla",
    scopeMarket: "🌍 Ähli bazar",
    scopeRadars: "📡 Radarlarym",
    zonesMatrixTitle: "🧭 Aşgabadyň 5 zolagynyň baha deňeşdirmesi",
    zonesMatrixSub: "5 zolak boýunça hakyky ortaça baha, $/m² we $40k–$55k aralygyndaky paýy.",
    scopeBannerMarket: "Garaşsyz TmCars seljermesi: Aşgabatda {total} bildiriş · {dists} etrap · {sampled} barlandy (ipotekasyz)",
    scopeBannerRadars: "Diňe işjeň radarlaryňyzyň statistikasy görkezilýär.",
    toastScannedAll: "Barlanan radar sany: {n}",
    toastSettingsSaved: "Sazlamalar saklandy!",
    toastTestSent: "Synag habary Telegram-a ugradyldy! ✈️",
    toastWebhookOk: "Telegram Webhook birikdirildi!",
    toastDigestSent: "Ertirki jemleme ugradyldy ({n})",
    toastNoQueued: "Nobatda habar ýok",
    toastLinkCopied: "Salgy göçürildi!",
    toastPresetLoaded: "Şablon ýüklendi — üýtgediň ýa-da Sakla basyň!",
    histTrendTitle: "📈 Etraplar boýunça baha taryhy we trendler",
    histTrendSub: "Aşgabadyň ähli 58 etraby boýunça gündelik baha maglumatlary awtomatiki ýygnalýar.",
    histCityAll: "🌍 Ähli Aşgabat (ortaça)",
    btnUpdateCensus: "🔄 Maglumaty täzele",
    sendWeeklyMacro: "📈 Makro-hasabat",
    toastMacroSent: "Hepdelik makro-hasabat Telegram-a ugradyldy! 📈",
    toastCensusDone: "Täzelenen etrap: {n} (şu gün galan: {rem})",
    pipeAll: "Ählisi",
    pipeWatching: "👀 Seredýän",
    pipeCalled: "📞 Jaň etdim",
    pipeVisited: "🏠 Gördüm",
    pipeNegotiating: "🤝 Söwda",
    pipeRejected: "❌ Aýyrdym",
    fairValueLbl: "Adalatly baha (AVM)",
    negotiationLbl: "Söwda güýji",
    turnkeyLbl: "Taýýar baha we ROI",
    dupClusterLbl: "Meňzeş / rieltor nusgalary",
    roiAsIs: "Remontsyz",
    roiCosmetic: "Kosmetika",
    roiFull: "Doly remont",
    inspectTitle: "🏠 Jaý barlag sanawy we baha",
    chkDocs: "Dokument / propiska",
    chkStructure: "Burç däl / üçek gowy",
    chkUtilities: "Suw we ýyladyş gowy",
    chkBuilding: "Lift we girelge arassa",
    chkYard: "Howly we awtoduralga",
    chkDebt: "Bergisiz / arassa",
    cmpFair: "Adalatlydan Δ",
    cmpAllIn: "Jemi (remontly)",
    cmpYield: "Kireýine ROI",
    cmpStage: "Tapgyr",
    cmpInspect: "Barlag",
    toastSavedPipe: "Geleşik tapgyry täzelendi",
    toastSavedInspect: "Barlag sanawy saklandy",
    themeTitle: "🎨 Reňk temasy",
    themeSubtitle: "Reňk temasyny saýlaň — derrew ulanylýar we enjamlarda saklanýar.",
    themeMidnight: "Midnight",
    themeVscode: "VS Code Dark+",
    themeKarakum: "Garagum Altyn",
    themeNord: "Nord Frost",
    themeLight: "VS Light+",
    aiCardTitle: "✨ Gemini AI Maslahatçy (Mugt tarif)",
    aiCardSub: "Jaý barlagy, surat hakykaty, söwda haty we akylly radar dörediji. Hemişelik keşde saklanýar ($0).",
    aiEnableLabel: "Gemini AI gurallaryny aç (fon barlagynda 0 çagyryş)",
    aiKeyLabel: "Gemini API Açary (AI Studio-da mugt)",
    aiLimitLabel: "Gündelik çäk (kwota goragy)",
    btnSaveAi: "AI sakla",
    btnTestAi: "✨ Barla",
    btnGetFreeKey: "Mugt açar al ↗",
    aiRadarLabel: "✨ AI Süzgüç Dörediji (TM / RU / EN ýazyň)",
    aiRadarPh: "mysal: 30 mkr 2 otag eýesinden $45k-$52k, karobka däl",
    btnAiFill: "✨ Doldur",
    btnAiCompare: "🤖 AI iň gowusyny saýla",
    btnAiAudit: "🧠 AI Barlag",
    btnAiPhoto: "📸 Surat barlagy",
    btnAiScript: "💬 Söwda haty",
    aiThinking: "Seljerilýär…",
    aiCopyScript: "📋 Haty göçür",
    toastScriptCopied: "Söwda haty göçürildi!",
    toastAiSaved: "AI sazlamalary saklandy!",
    toastAiTestOk: "Gemini birikdirildi ({model})! ✨",
    aiBriefTitle: "🧭 AI Alyjy Ýolbeledi — Günlik Jemleme",
    aiBriefSub: "Şu gün ilki kime jaň etmelidigini, haýsy duzaklardan gaçmalydygyny we iň akylly ädimi görkezýär (6s keş).",
    btnAiBriefing: "✨ Jemlemäni döret",
    aiBriefEmpty: "«✨ Jemlemäni döret» basyň — AI siziň bildirişleriňizi we Aşgabat bazaryny seljerip iň gowy mümkinçilikleri görkezer.",
    mktHistTitle: "📈 Bazar we etrap baha trendi",
    mktHistSub: "Şäher we etraplar boýunça soňky aý we ýyl baha dinamikasy.",
    range1M: "1A",
    range3M: "3A",
    range1Y: "1Ý",
    btnFullHistory: "Ähli etraplar ↗",
    photoConflictsTitle: "📸 Şol bir surat — dürli bahalar",
    photoConflictsSub: "Şol bir suraty dürli bahadan goýan maklerleri we gaýtalanmalary tapýar.",
    btnScanPhotos: "🔄 Suratlary barla",
    noPhotoConflictsYet: "Häzirlikçe şol bir suratda dürli baha tapylmady — bildiriş suratlaryny barlamak üçin «Suratlary barla» basyň.",
    samePhotoSave: "${s} tygşytla",
    samePhotoBadge: "📸 Şol bir surat",
    samePhotoDiffTitle: "📸 Şol bir surat — dürli bahalar!",
    toastPhotosHashed: "{n} bildiriş suraty barlandy ({rem} galdy)",
    cohortsLabel: "Goýlan aýy boýunça hakyky ortaça bahalar:",
    historyWindowNote: "{d} gün · {n} gündelik bellik",
    presetIdeal3r: "🎯 3ot · $45k–$55k (30mkr/Merkez/Parahat)",
    sigIdeal: "🎯 Ideal 3ot ($45–55k)",
    modeSniper: "🎯 Ideal Snaýper (Spamsyz)",
    idealRoomsLbl: "🎯 Otag sany",
    idealMinLbl: "Min $",
    idealMaxLbl: "Max $",
    idealAreasLbl: "🎯 Maksat etraplar (Snaýper)",
    alertMaxScanLbl: "Max habar / barlag",
    decoderTitle: "🧠 Bildirişiň akylly düşündirişi (ýönekeý dilde)",
    idealPerfectPill: "🎯 Ideal laýyklyk",
    idealNearPill: "👀 Ýakyn teklip",
    photoAuthReal: "✓ Hakyky surat",
    photoAuthWide: "📐 Giň burçly surat",
    photoAuthRender: "⚠️ Render / Stok",
    photoAuthExt: "🏢 Diňe daşy",
    photoWhatMeans: "Bu surat siziň üçin hakykatda näme aňladýar:",
    photoAskLbl: "📞 Telefonda soraň",
    photoGreenLbl: "✅ Suratdaky gowy taraplar",
    photoRedLbl: "🚩 Suratdaky gizlin töwekgelçilikler",
    photoIncludedLbl: "🛋️ Suratda görünýän zatlar",
    boxPlotTitle: "📦 Etraplaryň baha aralygy (P25 — Ortaça — P75)",
    boxPlotSub: "Ýaşyl zolak = $40k–$55k býujet zolagy. Hakyky bazar bahalarynyň nirede ýerleşýändigini görüň.",
    quadTitle: "🎯 Peýda ($/m²) vs Saýlaw ($40k–$55k) kwadranty",
    quadSub: "Ýokarky çep burç = iň arzan $/m² we $40k–$55k-da iň köp saýlaw. Islendik nokada basyň.",
    yieldBoardTitle: "💹 Kireýine girdeji (ROI) boýunça iň gowy etraplar",
    yieldBoardSub: "Adaty 2 otagly kwartira üçin çaklanylýan ýyllyk girdeji we öwezini dolma möhleti.",
    tabTopPicks: "AI Top-3",
    topPicksTitle: "🏆 AI Top-3 iň gowy wariantlar — Aşgabat, daş-töwerekler we Änew",
    topPicksSub: "Radarlaryňyza we süzgüçlere bagly däl. Ähli etraplar, daş-töwerekler we Änew şäheri boýunça 3–4+ otagly kwartira we plan jaýlary göni seljerýär.",
    btnTopPicksRefresh: "✨ Täzele we saýla",
    tpCatAll: "🏆 Ähli 4 topar",
    tpScanning: "Bütin Aşgabat, daş-töwerekler we Änew boýunça TmCars göni barlanýar we Top-3 saýlanýar…",
    tpEmpty: "Häzir laýyk 3–4+ otagly wariant tapylmady. Täzeläň ýa-da býujeti artdyryň.",
    tpCatBudget: "💚 Arzan wariantlar (${max}k çenli)",
    tpCatMid: "💙 Orta baha (${min}k–${max}k)",
    tpCatPrime: "🏆 Iň gowy saýlaw (${min}k–${max}k)",
    tpCatAnew: "🌿 Änew şäheri — Top-3 (${max}k çenli)",
    tpOffer: "Teklip ~${p}",
    tpWatchOut: "⚠️ Barlaň:",
    tpWhyPick: "✨ Näme üçin Top-3:",
    tpOpenAd: "TmCars-da aç ↗",
    tpScannedMeta: "{raw} göni bildiriş barlandy → {qual} arassa wariant (Aşgabat + daş-töwerek + Änew)",
    tpCachedBadge: "✨ Gemini AI · 6s keş ($0)",
    tpLiveBadge: "✨ Gemini AI · göni",
    tpSmartMathBadge: "⚡ Akylly hasap",
    tpNoInTier: "Bu baha toparynda häzir arassa wariant ýok.",
    tpCandidatesCount: "{n} wariant seljerildi",
    tpTypeHouse: "🏡 Plan jaý",
    tpTypeFlat: "🏢 Kwartira",
    tpTypeElitka: "✨ Elitka",
    tpTypeDacha: "🌿 Daça",
    tpConvertedWarn: "⚠️ Üýtgedilen {a}→{b}",
    tpOwnerTag: "👤 Eýesi",
    tpPropiskaTag: "✅ Dokument/Propiska",
    tpFurnishedTag: "🛋️ Mebelli",
    tpEuroTag: "✨ Ýewro remont",
    tpKarobkaTag: "🧱 Karobka",
    tpUrgentTag: "🔥 Gyssagly",
  },
};

// All 68 Ashgabat TmCars subCityIds grouped into 5 intuitive 1-tap geographic zones
const ASHGABAT_ZONES = [
  {
    id: "center",
    labelEn: "🏛️ Center",
    labelRu: "🏛️ Центр",
    labelTm: "🏛️ Merkez",
    ids: [
      "2497626275", // 30 mkr
      "2497626265", // 1 mkr
      "2497626266", // 2 mkr
      "2497626267", // 3 mkr
      "2497626268", // 4 mkr
      "2497626270", // 5 mkr
      "2497626269", // 6 mkr
      "2497626271", // 8 mkr
      "2497626272", // 9 mkr
      "2497626273", // 10 mkr
      "2497626274", // 11 mkr
      "2497626293", // Kim raýon
      "2497626260", // Podwoýski (Bitarap Türkmenistan)
      "2497626279", // Türkmenbaşy (Lenina)
      "2497626286", // Sowetskiý (Garaşsyzlyk)
      "2497626280", // Aýtakow (Oguzhan)
      "3518041469", // Çehow (A.Nyýazow)
    ],
  },
  {
    id: "south",
    labelEn: "✨ South",
    labelRu: "✨ Юг (Элитки)",
    labelTm: "✨ Günorta (Elitka)",
    ids: [
      "2497626276", // Howdan A
      "2497626277", // Howdan B
      "2497626278", // Howdan W
      "3518042741", // 13-nji tapgyr
      "2497626281", // 14-nji tapgyr
      "2497626282", // 15-nji tapgyr
      "2868820848", // 16-njy tapgyr
      "2497626285", // Olimpiýa şäherçesi
      "2497626253", // Atatürk köç.
      "2497626255", // Arçabil şaýoly
      "2497626263", // Çandybil şaýoly
      "2497626257", // Berzeňňi
      "2497626294", // Köpetdag şaýoly
      "2497626264", // WDNH Söwda Merkezi
      "2497626311", // Garaşsyzlygyň 15 ýyllygy SM
    ],
  },
  {
    id: "east",
    labelEn: "🏙️ East (Mir)",
    labelRu: "🏙️ Восток (Мир)",
    labelTm: "🏙️ Gündogar (Parahat)",
    ids: [
      "2497626296", // Parahat 1 / Мир 1
      "2497626297", // Parahat 2 / Мир 2
      "2497626299", // Parahat 3 / Мир 3
      "2497626300", // Parahat 4 / Мир 4
      "2497626303", // Parahat 5 / Мир 5
      "2497626301", // Parahat 6 / Мир 6
      "2497626304", // Parahat 7 / Мир 7
      "2497626305", // Parahat 8 / Мир 8
      "2497626310", // Berkarar SDAM
      "2497626283", // Moskowskiý (10 ýyl abadançylyk)
      "2497626284", // Nebitgaz (Andalib-Ankara)
      "2497626259", // Bedew
      "2497626316", // Ýalkym
    ],
  },
  {
    id: "west",
    labelEn: "🌅 West",
    labelRu: "🌅 Запад",
    labelTm: "🌅 Günbatar",
    ids: [
      "2497626295", // Köşi
      "2497626292", // Dosaaf
      "2497626291", // Gurtly
      "2497626289", // Gökje
      "2497626261", // Büzmeýin
      "2497626262", // Büzmeýin GRES
      "2497626256", // Bagyr
      "2497626258", // Bekrewe
      "2497626307", // Gypjak
      "2497626308", // Ruhabat
      "2497626314", // Herrikgala
      "2497626317", // Ýanbaş
    ],
  },
  {
    id: "north",
    labelEn: "🧭 North",
    labelRu: "🧭 Север",
    labelTm: "🧭 Demirgazyk",
    ids: [
      "2497626312", // Çoganly
      "2497626313", // Hitrowka
      "2497626306", // Gagarin / Aeroport
      "2497626287", // Garadamak
      "2497626288", // Garadamak Şor
      "2497626315", // Şor daça
      "2497626290", // G.Kuliýew (Obýezdnoý)
      "2497626254", // Altyn Asyr (Jygyllyk)
      "2497626252", // Arzuw
      "2497626309", // Täze zaman
      "4421811108", // Täze zaman 2-nji tapgyr
    ],
  },
];

const QUICK_PRESETS = {
  ideal_3r_target: {
    nameEn: "🎯 3r · $45k–$55k (30mkr / Center / Mir)",
    nameRu: "🎯 3к · $45k–$55k (30мкр / Центр / Мир)",
    nameTm: "🎯 3ot · $45k–$55k (30mkr / Merkez / Parahat)",
    subcategory_id: "1446384988",
    city: "AG",
    // 30 mkr + Center (1-11 mkr, Kim, Podwoýski, Sowetskiý, Türkmenbaşy) + Mir 1-8
    subCityIds: [
      "2497626275",
      "2497626265", "2497626266", "2497626267", "2497626268", "2497626270",
      "2497626269", "2497626271", "2497626272", "2497626273", "2497626274",
      "2497626293", "2497626260", "2497626286", "2497626279",
      "2497626296", "2497626297", "2497626299", "2497626300",
      "2497626303", "2497626301", "2497626304", "2497626305",
    ],
    opts: { otagsany: ["ks3"] },
    priceStart: 45000,
    priceEnd: 55000,
    businessAd: "",
    includeUnpriced: true,
    includePhoto: true,
    ignoreVip: true,
  },
  mkr30_budget: {
    nameEn: "30 mkr · $40k–$55k",
    nameRu: "30 мкр · $40k–$55k",
    nameTm: "30 mkr · $40k–$55k",
    subcategory_id: "1446384988",
    city: "AG",
    subCityIds: ["2497626275"], // 30 mkr
    opts: {},
    priceStart: 40000,
    priceEnd: 55000,
    businessAd: "",
    includeUnpriced: true,
    includePhoto: false,
    ignoreVip: false,
  },
  mkr30_nearby: {
    nameEn: "30 mkr + Nearby · $40k–$55k",
    nameRu: "30 мкр + рядом · $40k–$55k",
    nameTm: "30 mkr + golaýy · $40k–$55k",
    subcategory_id: "1446384988",
    city: "AG",
    // 30 mkr, 8 mkr, 9 mkr, 4 mkr, Kim, Köşi, Dosaaf
    subCityIds: ["2497626275", "2497626271", "2497626272", "2497626268", "2497626293", "2497626295", "2497626292"],
    opts: {},
    priceStart: 40000,
    priceEnd: 55000,
    businessAd: "",
    includeUnpriced: false,
    includePhoto: false,
    ignoreVip: false,
  },
  ashgabat_budget_owners: {
    nameEn: "Ashgabat $40k–$55k (Owners)",
    nameRu: "Ашхабад $40k–$55k (Владелец)",
    nameTm: "Aşgabat $40k–$55k (Eýesinden)",
    subcategory_id: "1446384988",
    city: "AG",
    subCityIds: [],
    opts: {},
    priceStart: 40000,
    priceEnd: 55000,
    businessAd: "false",
    includeUnpriced: false,
    includePhoto: true,
    ignoreVip: false,
  },
  houses_budget: {
    nameEn: "Plan Jaý / House · $40k–$55k",
    nameRu: "План дом / Коттедж · $40k–$55k",
    nameTm: "Plan jaý / Kottež · $40k–$55k",
    subcategory_id: "1446384988",
    city: "AG",
    subCityIds: [],
    opts: { emlakgornush: ["planjay", "dacha"] },
    priceStart: 40000,
    priceEnd: 55000,
    businessAd: "",
    includeUnpriced: false,
    includePhoto: false,
    ignoreVip: false,
  },
};

const _savedLang = localStorage.getItem("tmcars_radar_lang");
const state = {
  lang: _savedLang === "ru" || _savedLang === "tm" ? _savedLang : "en",
  activeTab: "radars",
  pulseScope: localStorage.getItem("tmcars_pulse_scope") || "market", // market | radars
  pulseSubView: localStorage.getItem("tmcars_pulse_subview") || "overview",
  feedMode: "baseline", // always show all active + baseline listings cleanly
  feedSort: localStorage.getItem("tmcars_feed_sort") || "price_asc",
  feedView: localStorage.getItem("tmcars_feed_view") || "list", // list | cards
  feedGroup: localStorage.getItem("tmcars_feed_group") || "none", // none | district | tier
  savedSort: "price_asc",
  savedView: localStorage.getItem("tmcars_saved_view") || "list", // list | cards
  savedPipelineStage: "all",
  historyTarget: "__CITY__",
  historyMetric: "median_usd",
  historyDays: Number(localStorage.getItem("tmcars_hist_days") || 30),
  inspHistoryDays: 30,
  marketHistory: null,
  marketHistoryByDays: {},
  districtHistoryCache: new Map(),
  roiTierOverrides: {},
  aiStatus: null,
  aiResults: {},
  aiLoading: new Set(),
  topPicks: null,
  topPicksLoading: false,
  topPicksCategoryFilter: "all",
  expandedMatchIds: new Set(),
  feedFilters: {
    q: "",
    minPrice: null,
    maxPrice: null,
    ptype: "all", // all | house | flat | elitka
    rooms: "all", // all | 1 | 2 | 3 | 4
    onlyIdeal: false,
    onlyOwner: false,
    onlyUrgent: false,
    onlyPhoto: false,
    onlyPriced: false,
    hideVip: false,
    hideRisks: false,
  },
  activeDistrict: "",
  pulseCurrency: localStorage.getItem("tmcars_pulse_curr") === "TMT" ? "TMT" : "USD",
  districtSort: "ppm2", // ppm2 | price | count
  catalog: null,
  radars: [],
  matches: [],
  savedMatches: [],
  pulse: null,
  health: null,
  settings: null,
  selectedSubCities: new Set(),
  selectedOpts: {},
};

const $ = (id) => document.getElementById(id);

function t(key, vars = {}) {
  const dict = I18N[state.lang] || I18N.en;
  let s = dict[key] ?? I18N.en[key] ?? key;
  for (const [k, v] of Object.entries(vars)) {
    s = s.replaceAll(`{${k}}`, String(v));
  }
  return s;
}

function applyStaticTranslations() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-html]").forEach((el) => {
    el.innerHTML = t(el.dataset.i18nHtml);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === state.lang);
  });
}

function setLanguage(lang) {
  state.lang = lang === "ru" || lang === "tm" ? lang : "en";
  localStorage.setItem("tmcars_radar_lang", state.lang);
  applyStaticTranslations();
  if (state.catalog) {
    const prevSub = $("fSubcategory").value;
    const prevCity = $("fCity").value;
    populateModalCatalogSelectors();
    if (prevSub) $("fSubcategory").value = prevSub;
    if (prevCity) $("fCity").value = prevCity;
    renderSubCities();
    renderDynamicOptions();
  }
  renderStatusStrip();
  renderRadars();
  syncFeedRadarDropdown();
  renderFeedView();
  renderSavedView();
  renderPulse();
  renderHealthTable();
  if (state.activeTab === "top-picks") {
    loadTopPicks(false);
  } else if (state.topPicks) {
    renderTopPicks();
  }
}

document.querySelectorAll(".lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => setLanguage(btn.dataset.lang));
});

function fmtNum(n) {
  if (n === null || n === undefined) return "—";
  return Number(n).toLocaleString("ru-RU");
}

function esc(str) {
  return String(str ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function escJsAttr(str) {
  return esc(
    String(str ?? "")
      .replaceAll("\\", "\\\\")
      .replaceAll("'", "\\'")
      .replaceAll("\n", " ")
      .replaceAll("\r", " ")
  );
}

function relTime(iso) {
  if (!iso) return t("never");
  const dt = new Date(iso);
  const diffSec = Math.max(0, Math.floor((Date.now() - dt.getTime()) / 1000));
  if (state.lang === "ru") {
    if (diffSec < 60) return `${diffSec}с назад`;
    if (diffSec < 3600) return `${Math.floor(diffSec / 60)}м назад`;
    if (diffSec < 86400) return `${Math.floor(diffSec / 3600)}ч назад`;
    return dt.toLocaleDateString("ru-RU");
  }
  if (state.lang === "tm") {
    if (diffSec < 60) return `${diffSec}s öň`;
    if (diffSec < 3600) return `${Math.floor(diffSec / 60)}m öň`;
    if (diffSec < 86400) return `${Math.floor(diffSec / 3600)}s öň`;
    return dt.toLocaleDateString("ru-RU");
  }
  if (diffSec < 60) return `${diffSec}s ago`;
  if (diffSec < 3600) return `${Math.floor(diffSec / 60)}m ago`;
  if (diffSec < 86400) return `${Math.floor(diffSec / 3600)}h ago`;
  return dt.toLocaleDateString();
}

function toast(msg, kind = "ok") {
  const el = document.createElement("div");
  el.className = `toast ${kind}`;
  el.textContent = msg;
  $("toastContainer").appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

async function api(path, opts = {}) {
  const method = String(opts.method || "GET").toUpperCase();
  const isLongOp = /\/(scan|scan-all|top-picks|ai\/|census\/tick|hash-photos)/.test(path);
  const timeoutMs = Number(opts.timeoutMs || (isLongOp ? 58000 : 22000));
  const maxAttempts = method === "GET" ? 2 : 1;

  for (let attempt = 0; attempt < maxAttempts; attempt++) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const { timeoutMs: _ignore, ...fetchOpts } = opts;
      const res = await fetch(path, {
        credentials: "same-origin",
        signal: controller.signal,
        headers: { "Content-Type": "application/json", ...(fetchOpts.headers || {}) },
        ...fetchOpts,
      });
      const data = await res.json().catch(() => ({}));
      if (res.status === 401 && !path.startsWith("/api/auth/")) {
        $("loginScreen").classList.remove("hidden");
        throw new Error("Please unlock your dashboard");
      }
      if ((res.status === 502 || res.status === 503 || res.status === 504) && attempt < maxAttempts - 1) {
        await new Promise((r) => setTimeout(r, 800));
        continue;
      }
      if (!res.ok) {
        throw new Error(data.detail || `HTTP ${res.status}`);
      }
      return data;
    } catch (err) {
      if (err && err.name === "AbortError") {
        if (attempt < maxAttempts - 1) continue;
        throw new Error("Request timed out — please tap Refresh.");
      }
      if (attempt < maxAttempts - 1 && method === "GET" && /Failed to fetch|NetworkError|Load failed/i.test(String(err?.message || ""))) {
        await new Promise((r) => setTimeout(r, 800));
        continue;
      }
      throw err;
    } finally {
      clearTimeout(timer);
    }
  }
}

window.addEventListener("offline", () => {
  toast(state.lang === "ru" ? "Нет интернета — ожидание сети…" : state.lang === "tm" ? "Internet kesildi…" : "Connection lost — waiting for network…", "err");
});
window.addEventListener("online", () => {
  toast(state.lang === "ru" ? "Сеть восстановлена ✓" : state.lang === "tm" ? "Internet dikeldildi ✓" : "Back online ✓", "ok");
});

// ---------- Unified Navigation (Desktop Tabs + iOS Bottom Tab Bar) ----------
function switchTab(tabName) {
  state.activeTab = tabName;
  document.querySelectorAll(".tab, .bnav-item").forEach((el) => {
    el.classList.toggle("active", el.dataset.tab === tabName);
  });
  const topSetBtn = $("btnOpenSettingsTop");
  if (topSetBtn) topSetBtn.classList.toggle("active-tab", tabName === "settings");
  const topPicksBtn = $("btnOpenTopPicksTop");
  if (topPicksBtn) topPicksBtn.classList.toggle("active-tab", tabName === "top-picks");
  document.querySelectorAll(".tab-panel").forEach((p) => {
    p.classList.toggle("active", p.id === `panel-${tabName}`);
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (tabName === "feed") loadMatches();
  if (tabName === "top-picks") {
    if (!state.topPicks && !state.topPicksLoading) loadTopPicks(false);
    else renderTopPicks();
  }
  if (tabName === "pulse") {
    switchPulseView(state.pulseSubView, false);
    loadPulse();
  }
  if (tabName === "saved") loadSaved();
  if (tabName === "settings") {
    loadSettings();
    loadHealth();
  }
}

function switchPulseView(viewName, scrollTop = false) {
  const valid = ["overview", "map", "analytics"].includes(viewName) ? viewName : "overview";
  state.pulseSubView = valid;
  localStorage.setItem("tmcars_pulse_subview", valid);
  document.querySelectorAll("#pulseSubNav .seg-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.pview === valid);
  });
  document.querySelectorAll(".pulse-subview").forEach((v) => {
    v.classList.toggle("active", v.id === `pview-${valid}`);
  });
  if (valid === "map" && window.AshgabatMap) {
    window.AshgabatMap.render(getMapRenderOpts());
  }
  if (scrollTop) window.scrollTo({ top: 0, behavior: "smooth" });
}

document.querySelectorAll(".tab, .bnav-item").forEach((btn) => {
  btn.addEventListener("click", () => {
    if (btn.dataset.tab) switchTab(btn.dataset.tab);
  });
});
$("btnOpenSettingsTop").addEventListener("click", () => switchTab("settings"));
$("btnOpenTopPicksTop")?.addEventListener("click", () => switchTab("top-picks"));

// Detect iOS Safari non-standalone to show helpful Install card in Setup
function checkIosInstallHint() {
  const isStandalone =
    window.navigator.standalone === true ||
    window.matchMedia("(display-mode: standalone)").matches;
  const isIos = /iPhone|iPad|iPod/i.test(navigator.userAgent);
  if (!isStandalone && (isIos || window.innerWidth <= 768)) {
    $("iosInstallCard").classList.remove("hidden");
  }
}

// ---------- Boot & Auth ----------
let dashboardBooted = false;
const SWR_CACHE_KEY = "tmcars_radar_swr_v1";
const CATALOG_CACHE_KEY = "tmcars_radar_catalog_v1";

function saveSwrSnapshot(data) {
  try {
    const lean = {
      ts: Date.now(),
      radars: data.radars,
      matches: (data.matches || []).slice(0, 80),
      saved_matches: (data.saved_matches || []).slice(0, 60),
      pulse: data.pulse,
      market_history: data.market_history,
      health: data.health,
      settings: data.settings,
    };
    localStorage.setItem(SWR_CACHE_KEY, JSON.stringify(lean));
  } catch {
    // Ignore quota errors in private browsing
  }
}

function applyBootstrapPayload(data, { isInitial = false } = {}) {
  if (!data) return;
  if (Array.isArray(data.radars)) state.radars = data.radars;
  if (Array.isArray(data.matches)) state.matches = data.matches;
  if (Array.isArray(data.saved_matches)) state.savedMatches = data.saved_matches;
  if (data.pulse) state.pulse = data.pulse;
  if (data.market_history) {
    state.marketHistory = data.market_history;
    state.marketHistoryByDays[Number(data.market_history.days || 365)] = data.market_history;
  }
  if (data.health) state.health = data.health;
  if (data.settings) applySettingsToUi(data.settings);
  if (data.ai_status) {
    state.aiStatus = data.ai_status;
    renderAiStatus();
  }

  updateBadges();
  renderRadars();
  syncFeedRadarDropdown();
  renderStatusStrip();
  renderHealthTable();
  renderFeedView();
  renderSavedView();
  if (data.pulse) renderPulse();

  if (isInitial && state.radars.length > 0 && state.activeTab === "radars") {
    switchTab("feed");
  }
}

async function loadCatalogCached() {
  try {
    const raw = localStorage.getItem(CATALOG_CACHE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw);
      if (parsed && parsed.ts && Date.now() - parsed.ts < 86400 * 1000 && parsed.data) {
        state.catalog = parsed.data;
        populateModalCatalogSelectors();
        return;
      }
    }
  } catch {}
  state.catalog = await api("/api/catalog");
  populateModalCatalogSelectors();
  try {
    localStorage.setItem(CATALOG_CACHE_KEY, JSON.stringify({ ts: Date.now(), data: state.catalog }));
  } catch {}
}

async function bootDashboard() {
  if (dashboardBooted) return;
  dashboardBooted = true;
  checkIosInstallHint();

  // Register lightweight PWA Service Worker for instant offline-capable shell boot
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("/sw.js").catch(() => {});
  }

  // 1. Instant 0ms Stale-While-Revalidate paint from localStorage cache (zero blank screen!)
  let hydratedFromCache = false;
  try {
    const raw = localStorage.getItem(SWR_CACHE_KEY);
    if (raw) {
      const cached = JSON.parse(raw);
      if (cached && cached.ts && Date.now() - cached.ts < 6 * 3600 * 1000) {
        applyBootstrapPayload(cached, { isInitial: true });
        hydratedFromCache = true;
      }
    }
  } catch {}

  // 2. Single-request live bootstrap + cached catalog in parallel (replaces 7 separate API calls!)
  const [, bootData] = await Promise.all([
    loadCatalogCached(),
    api(`/api/bootstrap?scope=${encodeURIComponent(state.pulseScope || "market")}`),
  ]);
  applyBootstrapPayload(bootData, { isInitial: !hydratedFromCache });
  saveSwrSnapshot(bootData);

  // 3. Lightweight background sync every 3 minutes (1 single lite call instead of 4 calls / 45s!)
  setInterval(() => {
    if (document.hidden || !$("loginScreen").classList.contains("hidden")) return;
    api("/api/bootstrap?lite=1")
      .then((liteData) => {
        applyBootstrapPayload(liteData, { isInitial: false });
      })
      .catch(() => {});
  }, 180000);
}

async function init() {
  applyStaticTranslations();
  const auth = await api("/api/auth/status");
  if (auth.password_enabled) {
    $("btnLogout").classList.remove("hidden");
  }
  if (auth.password_enabled && !auth.authenticated) {
    $("loginScreen").classList.remove("hidden");
    return;
  }
  $("loginScreen").classList.add("hidden");
  await bootDashboard();
}

$("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const errEl = $("loginError");
  errEl.classList.add("hidden");
  try {
    await api("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ password: $("loginPassword").value }),
    });
    $("loginPassword").value = "";
    $("loginScreen").classList.add("hidden");
    await bootDashboard();
  } catch {
    errEl.textContent = t("invalidPassword");
    errEl.classList.remove("hidden");
  }
});

$("btnLogout").addEventListener("click", async () => {
  await api("/api/auth/logout", { method: "POST" });
  $("loginScreen").classList.remove("hidden");
});

// ---------- Loaders ----------
function updateBadges() {
  const rCount = state.radars.length;
  const unreadCount = state.radars.reduce((acc, r) => acc + (r.unread_count || 0), 0);
  const savedCount = state.savedMatches.length;

  $("badgeRadarsDesktop").textContent = rCount;
  $("badgeFeedDesktop").textContent = unreadCount;
  $("badgeSavedDesktop").textContent = savedCount;

  const bmR = $("badgeRadarsMobile");
  bmR.textContent = rCount;
  bmR.classList.toggle("hidden", rCount === 0);

  const bmF = $("badgeFeedMobile");
  bmF.textContent = unreadCount > 99 ? "99+" : unreadCount;
  bmF.classList.toggle("hidden", unreadCount === 0);

  const bmS = $("badgeSavedMobile");
  bmS.textContent = savedCount;
  bmS.classList.toggle("hidden", savedCount === 0);
}

async function loadRadars() {
  const data = await api("/api/radars");
  state.radars = data.radars || [];
  updateBadges();
  renderRadars();
  syncFeedRadarDropdown();
}

async function loadMatches() {
  const params = new URLSearchParams();
  const rid = $("feedRadarFilter").value;
  if (rid) params.set("radar_id", rid);
  if (state.activeDistrict) {
    params.set("district", state.activeDistrict);
    params.set("include_baseline", "true");
    $("activeDistrictChip").classList.remove("hidden");
    $("activeDistrictLabel").textContent = `📍 ${state.activeDistrict}`;
  } else {
    $("activeDistrictChip").classList.add("hidden");
  }

  if (state.feedMode === "new") {
    params.set("status", "new");
  } else if (state.feedMode === "drops") {
    params.set("status", "all");
    params.set("include_baseline", "true");
    params.set("price_drops_only", "true");
  } else if (state.feedMode === "baseline") {
    params.set("status", "all");
    params.set("include_baseline", "true");
  } else if (state.feedMode === "hidden") {
    params.set("status", "hidden");
    params.set("include_baseline", "true");
  } else {
    params.set("status", "all");
  }
  params.set("limit", "120");

  const data = await api(`/api/matches?${params.toString()}`);
  state.matches = data.matches || [];
  updateBadges();
  renderFeedView();
}

async function loadPulse() {
  const params = new URLSearchParams();
  params.set("scope", state.pulseScope);
  if (state.pulseScope === "radars") {
    const rid = $("pulseRadarFilter").value;
    if (rid) params.set("radar_id", rid);
  }
  state.pulse = await api(`/api/market-pulse?${params.toString()}`);
  renderPulse();
}

async function loadSaved() {
  const data = await api("/api/matches?status=saved&include_baseline=true&limit=150");
  state.savedMatches = data.matches || [];
  updateBadges();
  renderSavedView();
}

async function loadHealth() {
  state.health = await api("/api/health");
  renderStatusStrip();
  renderHealthTable();
}

function applySettingsToUi(settingsObj) {
  state.settings = settingsObj || {};
  const tgEnabled = state.settings.telegram_enabled === "true";
  const tgChat = state.settings.telegram_chat_id || "";
  $("setTelegramEnabled").checked = tgEnabled;
  $("setTelegramToken").value = state.settings.telegram_bot_token || "";
  $("setTelegramChatId").value = tgChat;
  $("setAlertMode").value = state.settings.alert_mode || "sniper";
  $("setAlertMinScore").value = String(state.settings.alert_min_score || "70");
  $("setAlertPriorityDistrict").value = state.settings.alert_priority_district ?? "30 mkr";
  if ($("setIdealRooms")) $("setIdealRooms").value = state.settings.ideal_rooms || "3";
  if ($("setIdealMinUsd")) $("setIdealMinUsd").value = String(state.settings.ideal_min_usd || "45000");
  if ($("setIdealMaxUsd")) $("setIdealMaxUsd").value = String(state.settings.ideal_max_usd || "55000");
  if ($("setIdealAreas")) $("setIdealAreas").value = state.settings.ideal_areas || "30 mkr,center,mir";
  if ($("setAlertMaxPerScan")) $("setAlertMaxPerScan").value = String(state.settings.alert_max_per_scan || "2");
  $("setAlertBundleMulti").checked = (state.settings.alert_bundle_multi ?? "true") === "true";
  $("setAlertSkipVip").checked = (state.settings.alert_skip_vip ?? "true") === "true";
  $("setAlertSkipRisks").checked = (state.settings.alert_skip_risks ?? "true") === "true";
  const tgBadge = $("tgConnectedBadge");
  if (tgBadge) {
    if (tgEnabled && tgChat) {
      tgBadge.className = "pill pill-green";
      tgBadge.textContent = state.lang === "ru" ? "● Подключено" : state.lang === "tm" ? "● Birikdirilen" : "● Connected";
    } else {
      tgBadge.className = "pill pill-muted";
      tgBadge.textContent = state.lang === "ru" ? "○ Выключено" : state.lang === "tm" ? "○ Öçük" : "○ Off";
    }
  }
  $("setDndEnabled").checked = state.settings.dnd_enabled === "true";
  $("setDndStart").value = state.settings.dnd_start || "23:00";
  $("setDndEnd").value = state.settings.dnd_end || "08:00";
  $("setTimezone").value = state.settings.timezone || "Asia/Ashgabat";
  $("setHealthThreshold").value = state.settings.health_alert_threshold || "5";
  $("setUsdRate").value = state.settings.usd_to_tmt_rate || "19.5";
  $("setDisplayCurrency").value = state.settings.display_currency === "TMT" ? "TMT" : "USD";
  if (!localStorage.getItem("tmcars_pulse_curr") && state.settings.display_currency) {
    state.pulseCurrency = state.settings.display_currency === "TMT" ? "TMT" : "USD";
    syncCurrencyButtons();
  }
  if ($("setAiEnabled")) $("setAiEnabled").checked = (state.settings.ai_enabled ?? "true") === "true";
  if ($("setGeminiApiKey")) $("setGeminiApiKey").value = state.settings.gemini_api_key || "";
  if ($("setAiDailyLimit")) $("setAiDailyLimit").value = String(state.settings.ai_daily_limit || "25");
  if (!localStorage.getItem("tmcars_radar_theme") && state.settings.ui_theme) {
    applyTheme(state.settings.ui_theme, { persistCloud: false });
  } else {
    syncThemeButtons();
  }
}

async function loadSettings() {
  const data = await api("/api/settings");
  applySettingsToUi(data.settings || {});
}

// ---------- Rendering: Status Strip & Live Dot ----------
function renderStatusStrip() {
  const h = state.health;
  if (!h) return;
  $("ephemeralDbBanner").classList.toggle("hidden", !h.ephemeral_db_warning);

  const dot = $("liveDot");
  dot.classList.remove("warn", "err");
  if (h.radars_unhealthy > 0) dot.classList.add("err");
  else if (h.quiet_hours_active) dot.classList.add("warn");

  // Compact 1-line status directly under app title (frees vertical iPhone space!)
  const subEl = $("topbarSubline");
  if (subEl) {
    const parts = [];
    if (h.radars_unhealthy > 0) {
      parts.push(t("stUnhealthy", { n: h.radars_unhealthy }));
    } else if (h.quiet_hours_active) {
      parts.push(t("stQuietHours", { n: h.queued_notifications }));
    } else {
      parts.push(`${h.radars_enabled}/${h.radars_total} ${state.lang === "ru" ? "актив." : state.lang === "tm" ? "işjeň" : "active"}`);
    }
    if (h.telegram_configured) parts.push("✈️ Telegram");
    subEl.textContent = parts.join(" · ");
  }

  const pills = [];
  const modeLabel = h.deployment_mode === "vercel" ? t("modeVercel") : t("modeLocal");
  const dbLabel = h.db_backend === "postgres" ? "Postgres" : h.db_backend === "sqlite+blob" ? t("dbBlob") : "SQLite";
  pills.push(`<span class="pill pill-muted">${modeLabel} · ${dbLabel}</span>`);
  pills.push(
    h.scanner_running
      ? `<span class="pill pill-green">${t("stActive")} (${h.radars_enabled}/${h.radars_total})</span>`
      : `<span class="pill pill-red">${t("stStopped")}</span>`
  );
  pills.push(
    h.telegram_configured
      ? `<span class="pill pill-blue">${t("stTgReady")}</span>`
      : `<span class="pill pill-muted">${t("stTgNotSet")}</span>`
  );
  if (h.quiet_hours_active) {
    pills.push(`<span class="pill pill-amber">${t("stQuietHours", { n: h.queued_notifications })}</span>`);
  }
  if (h.radars_unhealthy > 0) {
    pills.push(`<span class="pill pill-red">${t("stUnhealthy", { n: h.radars_unhealthy })}</span>`);
  }
  const stripEl = $("statusStrip");
  if (stripEl) stripEl.innerHTML = pills.join("");
  $("queuedCount").textContent = h.queued_notifications || 0;
}

// ---------- Rendering: Radars ----------
function getSubcatName(id) {
  if (!id || !state.catalog) return t("allRealEstate");
  const sub = state.catalog.realEstate.subCategories.find((s) => Number(s.id) === Number(id));
  if (!sub) return `#${id}`;
  return state.lang === "ru" ? sub.categoryNameRu : `${sub.categoryName}`;
}

function getRegionName(code) {
  if (!code || code === "all" || !state.catalog) return t("allRegions");
  const r = state.catalog.regions.find((x) => x.code === code);
  if (!r) return code;
  return state.lang === "ru" ? r.name_ru : r.name;
}

function summarizeRadarPills(radar) {
  const f = radar.filters || {};
  const pills = [];
  pills.push(`<span class="pill pill-blue">${esc(getSubcatName(radar.subcategory_id))}</span>`);
  pills.push(`<span class="pill pill-muted">📍 ${esc(getRegionName(f.city))}</span>`);
  if ((f.subCityIds || []).length > 0) {
    pills.push(`<span class="pill pill-muted">${t("pillDistricts", { n: f.subCityIds.length })}</span>`);
  }
  if (f.priceStart || f.priceEnd) {
    pills.push(`<span class="pill pill-muted">💰 ${f.priceStart || "0"}–${f.priceEnd || "∞"}</span>`);
  }
  if (f.businessAd === "false") pills.push(`<span class="pill pill-green">${t("pillOwner")}</span>`);
  if (f.businessAd === "true") pills.push(`<span class="pill pill-muted">${t("pillAgency")}</span>`);
  if (f.includeUnpriced) pills.push(`<span class="pill pill-muted">${t("pillRescue")}</span>`);
  if (f.ignoreVip) pills.push(`<span class="pill pill-muted">${t("pillNoVip")}</span>`);
  const optCount = Object.values(f.opts || {}).reduce((a, arr) => a + (arr?.length || 0), 0);
  if (optCount > 0) pills.push(`<span class="pill pill-muted">${t("pillAttrs", { n: optCount })}</span>`);
  return pills.join("");
}

function renderRadars() {
  const container = $("radarsList");
  if (!state.radars.length) {
    container.innerHTML = `
      <div class="empty-state">
        <h3>${t("noRadarsTitle")}</h3>
        <p>${t("noRadarsDesc")}</p>
        <div class="empty-presets">
          <button class="btn btn-primary" onclick="openModalWithPreset('mkr30_budget')">${t("preset30mkr")}</button>
          <button class="btn btn-secondary" onclick="openModalWithPreset('mkr30_nearby')">${t("preset30Nearby")}</button>
          <button class="btn btn-secondary" onclick="openModalWithPreset('ashgabat_budget_owners')">${t("presetAshBudget")}</button>
          <button class="btn btn-secondary" onclick="openModalWithPreset('houses_budget')">${t("presetHouses")}</button>
        </div>
      </div>`;
    return;
  }
  container.innerHTML = state.radars
    .map((r) => {
      const med = r.median_stats || {};
      const medText = med.median_price_per_m2
        ? `${fmtNum(Math.round(med.median_price_per_m2))}/m²`
        : med.median_price
        ? fmtNum(med.median_price)
        : "—";
      const statusBadge = r.last_error
        ? `<span class="pill pill-red">${t("errCount", { n: r.consecutive_failures })}</span>`
        : r.enabled
        ? `<span class="pill pill-green">${t("watching", { m: Math.round(r.interval_seconds / 60) })}</span>`
        : `<span class="pill pill-muted">${t("paused")}</span>`;

      return `
      <div class="radar-card ${r.enabled ? "" : "paused"}">
        <div class="radar-top">
          <div>
            <h3 class="radar-title">#${r.id} ${esc(r.name)}</h3>
            <span class="muted small">${t("lastScan")}: ${relTime(r.last_scanned_at)} ${r.baseline_done ? "" : t("baselinePending")}</span>
          </div>
          ${statusBadge}
        </div>
        <div class="radar-meta">${summarizeRadarPills(r)}</div>
        <div class="radar-stats">
          <div class="stat-box">
            <div class="stat-val">${r.last_total_count !== null ? fmtNum(r.last_total_count) : "—"}</div>
            <div class="stat-lbl">${t("onTmCars")}</div>
          </div>
          <div class="stat-box">
            <div class="stat-val" style="color:${r.unread_count > 0 ? "#34d399" : "inherit"}">${r.new_total} (${r.unread_count} ${t("newShort")})</div>
            <div class="stat-lbl">${t("foundMatches")}</div>
          </div>
          <div class="stat-box">
            <div class="stat-val">${medText}</div>
            <div class="stat-lbl">${t("radarMedian")}</div>
          </div>
        </div>
        ${r.last_error ? `<div class="pill pill-red" style="border-radius:10px;white-space:normal">${esc(r.last_error)}</div>` : ""}
        <div class="radar-actions">
          <button class="btn btn-primary btn-xs" onclick="scanOne(${r.id}, this)">${t("scanNow")}</button>
          <button class="btn btn-secondary btn-xs" onclick="viewRadarFeed(${r.id})">${t("btnFeed")}</button>
          <button class="btn btn-secondary btn-xs" onclick="toggleRadar(${r.id}, ${!r.enabled})">${r.enabled ? t("btnPause") : t("btnResume")}</button>
          <button class="btn btn-secondary btn-xs" onclick="openEditRadar(${r.id})">${t("btnEdit")}</button>
          <a class="btn btn-secondary btn-xs" href="${esc(r.target_url)}" target="_blank" rel="noopener noreferrer">TmCars ↗</a>
          <button class="btn btn-danger btn-xs" onclick="deleteRadar(${r.id}, '${escJsAttr(r.name)}')">🗑</button>
        </div>
      </div>`;
    })
    .join("");
}

function syncFeedRadarDropdown() {
  const optionsHtml =
    `<option value="">${t("allRadars")}</option>` +
    state.radars.map((r) => `<option value="${r.id}">#${r.id} ${esc(r.name)}</option>`).join("");
  for (const id of ["feedRadarFilter", "pulseRadarFilter"]) {
    const sel = $(id);
    if (!sel) continue;
    const cur = sel.value;
    sel.innerHTML = optionsHtml;
    sel.value = cur;
  }
}

// ---------- Visual Market Pulse Renderer ----------
function fmtCurr(usdVal, tmtVal, suffix = "") {
  if (state.pulseCurrency === "TMT") {
    return tmtVal !== null && tmtVal !== undefined ? `${fmtNum(Math.round(tmtVal))} TMT${suffix}` : "—";
  }
  return usdVal !== null && usdVal !== undefined ? `$${fmtNum(Math.round(usdVal))}${suffix}` : "—";
}

function buildSparklineSvg(priceHistory) {
  if (!priceHistory || priceHistory.length < 2) return "";
  const vals = priceHistory.map((p) => Number(p.price)).filter((v) => v > 0);
  if (vals.length < 2) return "";
  const w = 74;
  const h = 24;
  const pad = 3;
  const minV = Math.min(...vals);
  const maxV = Math.max(...vals);
  const span = Math.max(1, maxV - minV);
  const pts = vals
    .map((v, i) => {
      const x = pad + (i / (vals.length - 1)) * (w - pad * 2);
      const y = h - pad - ((v - minV) / span) * (h - pad * 2);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
  const dropped = vals[vals.length - 1] < vals[0];
  const stroke = dropped ? "#34d399" : "#f59e0b";
  return `<svg class="sparkline" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" aria-hidden="true">
    <polyline fill="none" stroke="${stroke}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" points="${pts}" />
  </svg>`;
}

function syncCurrencyButtons() {
  document.querySelectorAll("#currencySwitch .lang-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.curr === state.pulseCurrency);
  });
}

function getMapRenderOpts() {
  return {
    districts: state.pulse?.districts || [],
    currency: state.pulseCurrency,
    lang: state.lang,
    fmtCurr,
    t,
  };
}

function renderPulse() {
  syncCurrencyButtons();
  document.querySelectorAll("#pulseScopeSwitch .lang-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.pscope === state.pulseScope);
  });
  const radSel = $("pulseRadarFilter");
  if (radSel) radSel.classList.toggle("hidden", state.pulseScope !== "radars");

  const p = state.pulse;
  if (!p) return;
  const s = p.summary || {};

  const bannerEl = $("pulseScopeBanner");
  if (bannerEl) {
    if (p.scope === "market" && s.total_on_tmcars) {
      bannerEl.textContent = t("scopeBannerMarket", {
        total: fmtNum(s.total_on_tmcars),
        dists: s.districts_covered || (p.districts || []).length,
        sampled: fmtNum(s.total_listings || 0),
      });
    } else {
      bannerEl.textContent = t("scopeBannerRadars");
    }
  }

  // 0. Render Digital 2D Ashgabat Tactical Map & Heatmap
  if (window.AshgabatMap) {
    window.AshgabatMap.render(getMapRenderOpts());
  }

  // 0b. Populate District Price History selector & render trend chart + Pro Market Data Visualizations
  populateHistorySelector(p);
  renderMarketHistoryView();
  renderProMarketVisualizations(p);

  // 1. KPI Hero Grid
  const medPriceMain = fmtCurr(s.median_usd, s.median_tmt);
  const medPriceAlt =
    s.p25_usd && s.p75_usd
      ? `${fmtCurr(s.p25_usd, s.p25_usd * (s.usd_to_tmt_rate || 19.5))} – ${fmtCurr(s.p75_usd, s.p75_usd * (s.usd_to_tmt_rate || 19.5))}`
      : state.pulseCurrency === "USD" && s.median_tmt
      ? `≈ ${fmtNum(s.median_tmt)} TMT`
      : `1 USD = ${s.usd_to_tmt_rate || 19.5} TMT`;
  const medPerM2Main = fmtCurr(s.median_usd_per_m2, s.median_tmt_per_m2, "/m²");

  const heroTotalVal = p.scope === "market" && s.total_on_tmcars ? s.total_on_tmcars : s.total_listings || 0;
  $("pulseKpis").innerHTML = `
    <div class="kpi-card">
      <div class="kpi-label">${t("kpiTracked")}</div>
      <div class="kpi-value">${fmtNum(heroTotalVal)}</div>
      <div class="kpi-sub">${t("kpiPricedSub", { n: s.priced_listings || 0, a: s.area_listings || 0 })}</div>
    </div>
    <div class="kpi-card accent">
      <div class="kpi-label">${t("kpiMedianPrice")}</div>
      <div class="kpi-value">${medPriceMain}</div>
      <div class="kpi-sub">${medPriceAlt}</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">${t("kpiMedianPerM2")}</div>
      <div class="kpi-value">${medPerM2Main}</div>
      <div class="kpi-sub">1 USD = ${s.usd_to_tmt_rate || 19.5} TMT</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">${t("kpiHotDeals")}</div>
      <div class="kpi-value" style="color:#34d399">${s.a_plus_count || 0} A+ · ${s.hot_deals_count || 0}</div>
      <div class="kpi-sub">${t("kpiDealsSub", { conflicts: s.same_photo_conflicts_count || 0, dom: s.avg_days_on_market ?? "—" })}</div>
    </div>
  `;

  // 1b. Reference District (30 mkr) vs Rest of Ashgabat Benchmark Strip
  const benchEl = $("pulseBenchmarkStrip");
  const bm = p.mkr30_vs_city || {};
  if (benchEl) {
    if (bm.mkr30_median_usd && bm.city_median_usd) {
      benchEl.classList.remove("hidden");
      const diffBadge =
        bm.diff_pct !== null && bm.diff_pct !== undefined
          ? bm.diff_pct <= 0
            ? `<span class="pill pill-green">${t("benchCheaper", { pct: Math.abs(bm.diff_pct) })}</span>`
            : `<span class="pill pill-red">${t("benchPricier", { pct: bm.diff_pct })}</span>`
          : "";
      benchEl.innerHTML = `
        <strong>${t("bench30VsCity")}</strong>
        <div class="benchmark-nums">
          <span><strong>30 mkr:</strong> ${fmtCurr(bm.mkr30_median_usd, bm.mkr30_median_tmt)} <span class="muted">(${bm.mkr30_count})</span></span>
          <span class="muted">vs</span>
          <span><strong>Ashgabat:</strong> ${fmtCurr(bm.city_median_usd, bm.city_median_tmt)} <span class="muted">(${bm.city_count})</span></span>
          ${diffBadge}
        </div>`;
    } else {
      benchEl.classList.add("hidden");
    }
  }

  // 1c. ⚡ AI Opportunity Board ("Call These First!")
  const oppReasonLabel = (code) => {
    const map = {
      deep_discount: "rsnDeepDiscount",
      below_median: "rsnBelowMedian",
      good_value: "rsnGoodValue",
      price_drop: "rsnPriceDrop",
      owner: "rsnOwner",
      urgent: "rsnUrgent",
      docs_ready: "rsnDocs",
      negotiate_long: "rsnNegLong",
      negotiate: "rsnNeg",
      risk_ipoteka: "rsnIpoteka",
      risk_demolition: "rsnDemolition",
      risk_karobka: "rsnKarobka",
      overpriced: "rsnOverpriced",
    };
    return t(map[code] || code);
  };
  const oppTierCls = (sc) => (sc >= 76 ? "tier-a" : sc >= 63 ? "tier-b" : sc >= 46 ? "tier-c" : "tier-d");
  const oppList = p.opportunity_board || [];
  const oppEl = $("pulseOpportunityBoard");
  if (oppEl) {
    oppEl.innerHTML = oppList.length
      ? oppList
          .map((m) => {
            const sc = m.opportunity_score || 50;
            const np = m.normalized_price || {};
            const pLabel = np.usd ? fmtCurr(np.usd, np.tmt) : m.effective_price ? fmtNum(m.effective_price) : t("priceNotListed");
            const reasonsHtml = (m.opportunity_reasons || [])
              .map((r) => `<span class="pill ${r.startsWith("risk_") || r === "overpriced" ? "pill-red" : "pill-muted"}">${oppReasonLabel(r)}</span>`)
              .join("");
            const dims = [
              m.rooms ? `🚪 ${m.rooms}${t("roomsShort")}` : "",
              m.land_sotok ? `🌿 ${m.land_sotok} ${t("sotokShort")}` : "",
              m.area_m2 ? `📐 ${m.area_m2}m²` : "",
            ].filter(Boolean).join(" · ");
            return `
            <div class="opp-card-item">
              <div class="opp-score-ring ${oppTierCls(sc)}">
                <span class="opp-score-num">${sc}</span>
                <span class="opp-score-grade">${esc(m.opportunity_grade || "")}</span>
              </div>
              <div class="pulse-info">
                <div class="pulse-title"><a href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer" style="color:var(--text)">${esc(m.title)}</a></div>
                <div class="pulse-meta">
                  <span>📍 ${esc(m.district || m.city_name || "—")}</span>
                  ${dims ? `<span>${dims}</span>` : ""}
                </div>
                ${reasonsHtml ? `<div class="pulse-meta" style="margin-top:4px">${reasonsHtml}</div>` : ""}
              </div>
              <div class="pulse-right">
                <span class="pulse-price">${pLabel}</span>
                <div class="opp-actions">
                  ${m.match_id ? `<button type="button" class="btn btn-secondary btn-xs" onclick="setMatchStatus(${m.match_id}, '${m.user_status === "saved" ? "seen" : "saved"}')">${m.user_status === "saved" ? "★" : "☆"}</button>` : ""}
                  <a class="btn btn-primary btn-xs" href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer">↗</a>
                </div>
              </div>
            </div>`;
          })
          .join("")
      : `<p class="muted small" style="margin:6px 0">${t("noPulseData")}</p>`;
  }

  // 1d. 📊 Price Distribution Histogram + Quartiles
  const histEl = $("pulsePriceHistogram");
  const quartEl = $("pulseQuartiles");
  const hist = p.price_histogram || [];
  if (histEl) {
    const maxCnt = Math.max(1, ...hist.map((h) => h.count || 0));
    histEl.innerHTML = `
      <div class="hist-chart">
        ${hist
          .map((h) => {
            const pct = h.count > 0 ? Math.max(10, Math.round((h.count / maxCnt) * 100)) : 4;
            const loArg = h.min_usd === null || h.min_usd === undefined ? "null" : h.min_usd;
            const hiArg = h.max_usd === null || h.max_usd === undefined ? "null" : h.max_usd;
            return `
            <button type="button" class="hist-col" onclick="openFeedWithPriceRange(${loArg}, ${hiArg})" title="${esc(h.label)}: ${h.count}">
              <span class="hist-cnt">${h.count}</span>
              <div class="hist-bar-wrap">
                <div class="hist-bar ${h.in_target ? "in-target" : ""}" style="height:${pct}%"></div>
              </div>
              <span class="hist-lbl">${esc(h.label)}</span>
            </button>`;
          })
          .join("")}
      </div>`;
  }
  if (quartEl) {
    const rate = s.usd_to_tmt_rate || 19.5;
    quartEl.innerHTML = `
      <div class="q-box"><div class="q-lbl">${t("qBargain")}</div><div class="q-val" style="color:#34d399">${fmtCurr(s.p25_usd, s.p25_usd ? s.p25_usd * rate : null)}</div></div>
      <div class="q-box"><div class="q-lbl">${t("qMedian")}</div><div class="q-val">${fmtCurr(s.median_usd, s.median_tmt)}</div></div>
      <div class="q-box"><div class="q-lbl">${t("qHigh")}</div><div class="q-val" style="color:#fbbf24">${fmtCurr(s.p75_usd, s.p75_usd ? s.p75_usd * rate : null)}</div></div>
    `;
  }

  // 1e. 🎯 Interactive SVG Value Scatter Plot (Area m² vs Price)
  const scatterEl = $("pulseScatterPlot");
  const pts = p.scatter_points || [];
  if (scatterEl) {
    if (pts.length < 2) {
      scatterEl.innerHTML = `<p class="muted small" style="margin:6px 0">${t("noScatterData")}</p>`;
    } else {
      const W = 380, H = 200, padL = 44, padR = 14, padT = 16, padB = 26;
      const areas = pts.map((d) => d.area_m2);
      const prices = pts.map((d) => d.usd);
      const minA = Math.max(10, Math.floor(Math.min(...areas) * 0.9));
      const maxA = Math.ceil(Math.max(...areas) * 1.08);
      const minP = Math.max(0, Math.floor(Math.min(...prices) * 0.9));
      const maxP = Math.ceil(Math.max(...prices) * 1.08);
      const sx = (a) => padL + ((a - minA) / Math.max(1, maxA - minA)) * (W - padL - padR);
      const sy = (pr) => H - padB - ((pr - minP) / Math.max(1, maxP - minP)) * (H - padT - padB);

      // Fair-Value Median $/m² Trend Line
      let trendLine = "";
      const medPpm2 = s.median_usd_per_m2;
      if (medPpm2 && medPpm2 > 0) {
        const y1 = sy(Math.min(maxP, Math.max(minP, minA * medPpm2)));
        const y2 = sy(Math.min(maxP, Math.max(minP, maxA * medPpm2)));
        trendLine = `
          <line x1="${padL}" y1="${y1.toFixed(1)}" x2="${W - padR}" y2="${y2.toFixed(1)}" stroke="#34d399" stroke-width="1.4" stroke-dasharray="4 4" opacity="0.7" />
          <text x="${W - padR - 4}" y="${Math.max(padT + 10, y2 - 4).toFixed(1)}" fill="#34d399" font-size="9" text-anchor="end">${t("fairValueLine")} ($${Math.round(medPpm2)}/m²)</text>
        `;
      }

      const dots = pts
        .map((d, idx) => {
          const cx = sx(d.area_m2).toFixed(1);
          const cy = sy(d.usd).toFixed(1);
          const fill = d.opportunity_score >= 72 ? "#10b981" : d.opportunity_score >= 55 ? "#38bdf8" : "#f59e0b";
          const isHouse = d.property_type === "house" || d.property_type === "dacha";
          if (isHouse) {
            return `<rect class="scatter-dot" x="${(Number(cx) - 4.5).toFixed(1)}" y="${(Number(cy) - 4.5).toFixed(1)}" width="9" height="9" transform="rotate(45 ${cx} ${cy})" fill="${fill}" stroke="#090d14" stroke-width="1" opacity="0.92" onclick="inspectScatterPoint(${idx})"><title>${esc(d.title)} — $${fmtNum(d.usd)} · ${d.area_m2}m²</title></rect>`;
          }
          return `<circle class="scatter-dot" cx="${cx}" cy="${cy}" r="5" fill="${fill}" stroke="#090d14" stroke-width="1" opacity="0.9" onclick="inspectScatterPoint(${idx})"><title>${esc(d.title)} — $${fmtNum(d.usd)} · ${d.area_m2}m²</title></circle>`;
        })
        .join("");

      const midP = Math.round((minP + maxP) / 2);
      const midA = Math.round((minA + maxA) / 2);
      scatterEl.innerHTML = `
        <div class="scatter-wrap">
          <svg class="scatter-svg" viewBox="0 0 ${W} ${H}">
            <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${H - padB}" stroke="#334155" stroke-width="1" />
            <line x1="${padL}" y1="${H - padB}" x2="${W - padR}" y2="${H - padB}" stroke="#334155" stroke-width="1" />
            <line x1="${padL}" y1="${sy(midP).toFixed(1)}" x2="${W - padR}" y2="${sy(midP).toFixed(1)}" stroke="#1e293b" stroke-width="1" />
            <text x="${padL - 5}" y="${padT + 6}" fill="#94a3b8" font-size="9" text-anchor="end">$${Math.round(maxP / 1000)}k</text>
            <text x="${padL - 5}" y="${(sy(midP) + 3).toFixed(1)}" fill="#94a3b8" font-size="9" text-anchor="end">$${Math.round(midP / 1000)}k</text>
            <text x="${padL - 5}" y="${H - padB}" fill="#94a3b8" font-size="9" text-anchor="end">$${Math.round(minP / 1000)}k</text>
            <text x="${padL}" y="${H - 8}" fill="#94a3b8" font-size="9">${minA}m²</text>
            <text x="${sx(midA).toFixed(1)}" y="${H - 8}" fill="#94a3b8" font-size="9" text-anchor="middle">${midA}m²</text>
            <text x="${W - padR}" y="${H - 8}" fill="#94a3b8" font-size="9" text-anchor="end">${maxA}m²</text>
            ${trendLine}
            ${dots}
          </svg>
        </div>`;
    }
  }

  // 1e-0. 🧭 5-Zone Ashgabat True Price Comparison Matrix (Full Market Census)
  const zonesCard = $("pulseZonesCard");
  const zonesBox = $("pulseZonesMatrix");
  const zonesList = p.zones || [];
  if (zonesCard && zonesBox) {
    if (!zonesList.length) {
      zonesCard.classList.add("hidden");
    } else {
      zonesCard.classList.remove("hidden");
      const zLabels = {
        Center: state.lang === "ru" ? "🏛️ Центр" : state.lang === "tm" ? "🏛️ Merkez" : "🏛️ Center",
        South: state.lang === "ru" ? "✨ Юг (Элитки)" : state.lang === "tm" ? "✨ Günorta (Elitka)" : "✨ South (Elitki)",
        East: state.lang === "ru" ? "🏙️ Восток (Мир)" : state.lang === "tm" ? "🏙️ Gündogar (Parahat)" : "🏙️ East (Mir)",
        West: state.lang === "ru" ? "🌅 Запад (Дома)" : state.lang === "tm" ? "🌅 Günbatar (Plan jaý)" : "🌅 West (Houses)",
        North: state.lang === "ru" ? "🧭 Север (Чоганлы)" : state.lang === "tm" ? "🧭 Demirgazyk (Çoganly)" : "🧭 North (Çoganly)",
      };
      const rate = s.usd_to_tmt_rate || 19.5;
      zonesBox.innerHTML = `<div class="matrix-list">${zonesList
        .map((z) => {
          const med = fmtCurr(z.median_usd, z.median_usd ? z.median_usd * rate : null);
          const ppm2 = z.median_usd_per_m2 ? fmtCurr(z.median_usd_per_m2, z.median_usd_per_m2 * rate, "/m²") : "—";
          return `
          <div class="matrix-row" style="cursor:default">
            <div><div class="matrix-name">${zLabels[z.zone] || z.zone}</div><div class="matrix-sub">${fmtNum(z.total_on_tmcars)} ${t("sortCount").toLowerCase()}</div></div>
            <div class="matrix-sub">${ppm2}<br/>🎯 $40k–55k: <b style="color:#34d399">${z.budget_40_55_pct}%</b></div>
            <div class="matrix-med">${med}</div>
          </div>`;
        })
        .join("")}</div>`;
    }
  }

  // 1f. 🚪 Rooms Matrix & 🏡 Property Type Matrix
  const roomsEl = $("pulseRoomsMatrix");
  const roomRows = p.room_breakdown || [];
  if (roomsEl) {
    roomsEl.innerHTML = roomRows.length
      ? `<div class="matrix-list">${roomRows
          .map((r) => {
            const label = r.key === "4" ? `4+ ${t("roomsShort")}` : `${r.key} ${t("roomsShort")}`;
            const range = r.min_usd && r.max_usd ? `$${Math.round(r.min_usd / 1000)}k–$${Math.round(r.max_usd / 1000)}k` : "—";
            const ppm2 = r.median_usd_per_m2 ? fmtCurr(r.median_usd_per_m2, r.median_tmt_per_m2, "/m²") : "";
            return `
            <div class="matrix-row" onclick="openFeedWithRoom('${r.key}')">
              <div><div class="matrix-name">🚪 ${label}</div><div class="matrix-sub">${t("adsCount", { n: r.count })}</div></div>
              <div class="matrix-sub">${range}${ppm2 ? `<br/>${ppm2}` : ""}</div>
              <div class="matrix-med">${fmtCurr(r.median_usd, r.median_tmt)}</div>
            </div>`;
          })
          .join("")}</div>`
      : `<p class="muted small" style="margin:6px 0">${t("noMatrixData")}</p>`;
  }

  const typeEl = $("pulseTypeMatrix");
  const typeRows = p.type_breakdown || [];
  const typeMeta = {
    house: { label: t("typeHouse"), filter: "house" },
    dacha: { label: t("badgeDacha"), filter: "house" },
    flat: { label: t("typeFlat"), filter: "flat" },
    elitka: { label: t("typeElitka"), filter: "elitka" },
  };
  if (typeEl) {
    typeEl.innerHTML = typeRows.length
      ? `<div class="matrix-list">${typeRows
          .map((r) => {
            const meta = typeMeta[r.key] || { label: r.key, filter: "all" };
            const range = r.min_usd && r.max_usd ? `$${Math.round(r.min_usd / 1000)}k–$${Math.round(r.max_usd / 1000)}k` : "—";
            const ppm2 = r.median_usd_per_m2 ? fmtCurr(r.median_usd_per_m2, r.median_tmt_per_m2, "/m²") : "";
            return `
            <div class="matrix-row" onclick="openFeedWithType('${meta.filter}')">
              <div><div class="matrix-name">${meta.label}</div><div class="matrix-sub">${t("adsCount", { n: r.count })}</div></div>
              <div class="matrix-sub">${range}${ppm2 ? `<br/>${ppm2}` : ""}</div>
              <div class="matrix-med">${fmtCurr(r.median_usd, r.median_tmt)}</div>
            </div>`;
          })
          .join("")}</div>`
      : `<p class="muted small" style="margin:6px 0">${t("noMatrixData")}</p>`;
  }

  // 1g. 🛡️ Market Signals & Buyer Risk 6-Tile Board
  const sigEl = $("pulseSignalsGrid");
  const sig = p.signals || {};
  if (sigEl) {
    const tiles = [
      { key: "owner", label: t("sigOwner"), cls: "good clickable", onclick: "openFeedWithSignal('owner')" },
      { key: "urgent", label: t("sigUrgent"), cls: "warn clickable", onclick: "openFeedWithSignal('urgent')" },
      { key: "docs_ready", label: t("badgeDocs"), cls: "good", onclick: "" },
      { key: "ipoteka", label: t("badgeIpoteka"), cls: "risk", onclick: "" },
      { key: "karobka", label: t("badgeKarobka"), cls: "warn", onclick: "" },
      { key: "demolition", label: t("badgeDemolition"), cls: "risk", onclick: "" },
    ];
    sigEl.innerHTML = tiles
      .map((tile) => {
        const d = sig[tile.key] || { count: 0, pct: 0 };
        const clickAttr = tile.onclick ? `onclick="${tile.onclick}"` : "";
        return `
        <div class="signal-tile ${tile.cls}" ${clickAttr}>
          <div class="signal-val">${d.count}</div>
          <div class="signal-lbl">${tile.label}</div>
          <div class="signal-pct">${d.pct}%</div>
        </div>`;
      })
      .join("");
  }

  // 1h. 📅 7-Day Supply Flow Activity Sparkbars
  const actEl = $("pulseDailyActivity");
  const act = p.daily_activity || [];
  if (actEl) {
    if (!act.length) {
      actEl.innerHTML = `<p class="muted small" style="margin:6px 0">${t("noPulseData")}</p>`;
    } else {
      const maxA = Math.max(1, ...act.map((a) => a.count || 0));
      actEl.innerHTML = `
        <div class="activity-chart">
          ${act
            .map((a) => {
              const pct = Math.max(12, Math.round((a.count / maxA) * 100));
              const dayLbl = (a.date || "").slice(5);
              return `
              <div class="activity-col">
                <span class="hist-cnt">${a.count}</span>
                <div class="hist-bar-wrap"><div class="activity-bar" style="height:${pct}%"></div></div>
                <span class="hist-lbl">${esc(dayLbl)}</span>
              </div>`;
            })
            .join("")}
        </div>`;
    }
  }

  // 2. District Leaderboard Horizontal Bars
  const distContainer = $("pulseDistrictBars");
  let dists = [...(p.districts || [])];
  if (!dists.length) {
    distContainer.innerHTML = `<p class="muted small" style="margin:8px 0">${t("noPulseData")}</p>`;
  } else {
    const sortKey = state.districtSort;
    if (sortKey === "budget") {
      dists.sort((a, b) => (b.budget_40_55_pct || 0) - (a.budget_40_55_pct || 0) || b.count - a.count);
    } else if (sortKey === "price") {
      dists.sort((a, b) => (a.median_usd == null) - (b.median_usd == null) || (a.median_usd || 1e9) - (b.median_usd || 1e9));
    } else if (sortKey === "count") {
      dists.sort((a, b) => b.count - a.count);
    } else {
      dists.sort((a, b) => (a.median_usd_per_m2 == null) - (b.median_usd_per_m2 == null) || (a.median_usd_per_m2 || 1e9) - (b.median_usd_per_m2 || 1e9));
    }
    const metricVal = (d) =>
      sortKey === "budget"
        ? Number(d.budget_40_55_pct || 0)
        : sortKey === "count"
        ? d.count
        : sortKey === "price"
        ? (state.pulseCurrency === "TMT" ? d.median_tmt : d.median_usd) || 0
        : (state.pulseCurrency === "TMT" ? d.median_tmt_per_m2 : d.median_usd_per_m2) || 0;

    const maxMetric = Math.max(1, ...dists.map(metricVal));

    distContainer.innerHTML = dists
      .slice(0, 26)
      .map((d) => {
        const val = metricVal(d);
        const pct = Math.max(6, Math.round((val / maxMetric) * 100));
        const barColor =
          sortKey === "budget"
            ? "#10b981"
            : sortKey === "count"
            ? "#3b82f6"
            : pct < 48
            ? "#10b981"
            : pct < 75
            ? "#f59e0b"
            : "#ef4444";

        const rightLabel =
          sortKey === "budget"
            ? `${d.budget_40_55_pct || 0}% ($40k–55k)`
            : sortKey === "count"
            ? t("adsCount", { n: d.count })
            : sortKey === "price"
            ? fmtCurr(d.median_usd, d.median_tmt)
            : d.median_usd_per_m2
            ? fmtCurr(d.median_usd_per_m2, d.median_tmt_per_m2, "/m²")
            : fmtCurr(d.median_usd, d.median_tmt);

        const footLeft = `${t("adsCount", { n: d.count })}${d.median_usd ? ` · ${t("radarMedian")}: ${fmtCurr(d.median_usd, d.median_tmt)}` : ""}`;
        const footRight =
          d.budget_40_55_pct !== undefined
            ? `🎯 $40k–55k: ${d.budget_40_55_pct}%${d.median_usd_per_m2 ? ` · ${fmtCurr(d.median_usd_per_m2, d.median_tmt_per_m2, "/m²")}` : ""}`
            : d.median_usd_per_m2
            ? fmtCurr(d.median_usd_per_m2, d.median_tmt_per_m2, "/m²")
            : "";

        return `
        <div class="district-row" onclick="openDistrictInFeed('${escJsAttr(d.district)}')">
          <div class="district-row-top">
            <span class="district-name">${esc(d.district)}</span>
            <span class="district-val">${rightLabel}</span>
          </div>
          <div class="district-track">
            <div class="district-fill" style="width:${pct}%;background:${barColor}"></div>
          </div>
          <div class="district-row-foot">
            <span>${footLeft}</span>
            <span>${footRight}</span>
          </div>
        </div>`;
      })
      .join("");
  }

  // 3. 📸 Same Photo, Different Prices (Makler / Re-Post Shield) + 📈 1M/3M/1Y Market Trend
  renderBriefingMarketTrend();
  renderSamePhotoConflicts(p);

  // 5. Longest Sitting on Market
  const sitting = p.longest_on_market || [];
  $("pulseLongestSitting").innerHTML = sitting.length
    ? sitting
        .map((m) => {
          const np = m.normalized_price || {};
          const pLabel = np.usd ? fmtCurr(np.usd, np.tmt) : (m.effective_price ? fmtNum(m.effective_price) : t("priceNotListed"));
          return `
          <a class="pulse-item" href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer">
            <div class="pulse-info">
              <div class="pulse-title">${esc(m.title)}</div>
              <div class="pulse-meta">
                <span>📍 ${esc(m.district || m.city_name || "—")}</span>
                ${m.area_m2 ? `<span>📐 ${m.area_m2}m²</span>` : ""}
              </div>
            </div>
            <div class="pulse-right">
              <span class="pulse-price">${pLabel}</span>
              <span class="pill pill-amber">${t("daysOnMarket", { d: m.days_on_market })}</span>
            </div>
          </a>`;
        })
        .join("")
    : `<p class="muted small" style="margin:6px 0">${t("noSittingYet")}</p>`;
}

window.openDistrictInFeed = (districtName) => {
  state.activeDistrict = districtName;
  $("feedRadarFilter").value = $("pulseRadarFilter").value;
  setFeedMode("baseline");
  switchTab("feed");
};

function resetFeedFilterStateOnly() {
  state.feedFilters = {
    q: "",
    minPrice: null,
    maxPrice: null,
    ptype: "all",
    rooms: "all",
    onlyIdeal: false,
    onlyOwner: false,
    onlyUrgent: false,
    onlyPhoto: false,
    onlyPriced: false,
    hideVip: false,
    hideRisks: false,
  };
  $("feedSearch").value = "";
  $("feedPriceMin").value = "";
  $("feedPriceMax").value = "";
  ["feedOnlyIdeal", "feedOnlyOwner", "feedOnlyUrgent", "feedOnlyPhoto", "feedOnlyPriced", "feedHideVip", "feedHideRisks"].forEach(
    (id) => ($(id).checked = false)
  );
  document.querySelectorAll("#feedTypePills .filter-pill").forEach((b) =>
    b.classList.toggle("active", b.dataset.ptype === "all")
  );
  document.querySelectorAll("#feedRoomsPills .filter-pill").forEach((b) =>
    b.classList.toggle("active", b.dataset.rooms === "all")
  );
}

window.openFeedWithPriceRange = (minUsd, maxUsd) => {
  resetFeedFilterStateOnly();
  state.activeDistrict = "";
  state.feedFilters.minPrice = minUsd;
  state.feedFilters.maxPrice = maxUsd;
  $("feedPriceMin").value = minUsd ?? "";
  $("feedPriceMax").value = maxUsd ?? "";
  $("feedRadarFilter").value = $("pulseRadarFilter").value;
  $("feedFilterDrawer").classList.add("hidden");
  setFeedMode("baseline");
  switchTab("feed");
};

window.openFeedWithRoom = (roomKey) => {
  resetFeedFilterStateOnly();
  state.activeDistrict = "";
  state.feedFilters.rooms = String(roomKey);
  document.querySelectorAll("#feedRoomsPills .filter-pill").forEach((b) =>
    b.classList.toggle("active", b.dataset.rooms === String(roomKey))
  );
  $("feedRadarFilter").value = $("pulseRadarFilter").value;
  $("feedFilterDrawer").classList.add("hidden");
  setFeedMode("baseline");
  switchTab("feed");
};

window.openFeedWithType = (ptype) => {
  resetFeedFilterStateOnly();
  state.activeDistrict = "";
  state.feedFilters.ptype = ptype;
  document.querySelectorAll("#feedTypePills .filter-pill").forEach((b) =>
    b.classList.toggle("active", b.dataset.ptype === ptype)
  );
  $("feedRadarFilter").value = $("pulseRadarFilter").value;
  $("feedFilterDrawer").classList.add("hidden");
  setFeedMode("baseline");
  switchTab("feed");
};

window.openFeedWithSignal = (sigKey) => {
  resetFeedFilterStateOnly();
  state.activeDistrict = "";
  if (sigKey === "owner") {
    state.feedFilters.onlyOwner = true;
    $("feedOnlyOwner").checked = true;
  } else if (sigKey === "urgent") {
    state.feedFilters.onlyUrgent = true;
    $("feedOnlyUrgent").checked = true;
  }
  $("feedRadarFilter").value = $("pulseRadarFilter").value;
  $("feedFilterDrawer").classList.add("hidden");
  setFeedMode("baseline");
  switchTab("feed");
};

window.inspectScatterPoint = (idx) => {
  const pts = state.pulse?.scatter_points || [];
  const d = pts[idx];
  const box = $("scatterInspector");
  if (!d || !box) return;
  box.classList.remove("hidden");
  box.innerHTML = `
    <div style="min-width:0;flex:1">
      <div style="font-weight:750;font-size:0.86rem">${esc(d.title)}</div>
      <div class="muted small">📍 ${esc(d.district)} · 📐 ${d.area_m2}m² · ${fmtCurr(d.usd, d.tmt)} (${fmtCurr(d.usd_per_m2, d.tmt_per_m2, "/m²")}) · ⚡ ${d.opportunity_score}</div>
    </div>
    <a class="btn btn-primary btn-xs" href="${esc(d.full_url)}" target="_blank" rel="noopener noreferrer">${t("btnOpen")}</a>
  `;
};

window.watchDistrictFromMap = (districtKey, labelRu, subCityId, cityCode) => {
  openNewRadarModal();
  const disp = state.lang === "ru" ? labelRu : districtKey.split(" (")[0];
  $("fName").value = `${disp} · $40k–$55k`;
  $("fCity").value = cityCode || "AG";
  $("fPriceStart").value = "40000";
  $("fPriceEnd").value = "55000";
  $("fIncludeUnpriced").checked = true;
  state.selectedSubCities = new Set(subCityId ? [String(subCityId)] : []);
  renderSubCities();
  renderDynamicOptions();
  updateUrlPreview();
  toast(t("toastPresetLoaded"));
};

// ---------- Instant Client-Side Feed Filtering & Sorting ----------
function getNormalizedUsdPrice(m) {
  const np = m.normalized_price || {};
  if (np.usd !== null && np.usd !== undefined) return Number(np.usd);
  if (m.effective_price !== null && m.effective_price !== undefined) return Number(m.effective_price);
  return null;
}

function getNormalizedUsdPerM2(m) {
  const np = m.normalized_price || {};
  if (np.usd_per_m2 !== null && np.usd_per_m2 !== undefined) return Number(np.usd_per_m2);
  if (m.price_per_m2 !== null && m.price_per_m2 !== undefined) return Number(m.price_per_m2);
  return null;
}

function countActiveFeedFilters() {
  const f = state.feedFilters;
  let c = 0;
  if ((f.q || "").trim()) c++;
  if (f.minPrice !== null && f.minPrice !== "") c++;
  if (f.maxPrice !== null && f.maxPrice !== "") c++;
  if (f.ptype !== "all") c++;
  if (f.rooms !== "all") c++;
  if (f.onlyIdeal) c++;
  if (f.onlyOwner) c++;
  if (f.onlyUrgent) c++;
  if (f.onlyPhoto) c++;
  if (f.onlyPriced) c++;
  if (f.hideVip) c++;
  if (f.hideRisks) c++;
  return c;
}

function updateFeedFilterBadge() {
  const cnt = countActiveFeedFilters();
  const badge = $("feedFilterCountBadge");
  const btn = $("btnToggleFeedFilters");
  if (badge) {
    badge.textContent = cnt;
    badge.classList.toggle("hidden", cnt === 0);
  }
  if (btn) btn.classList.toggle("active-filters", cnt > 0);
}

function applyFeedSortAndFilters(rawList, sortKey, useFilters) {
  let list = [...(rawList || [])];
  if (useFilters) {
    const f = state.feedFilters;
    const q = (f.q || "").trim().toLowerCase();
    const minP = f.minPrice !== null && f.minPrice !== "" ? Number(f.minPrice) : null;
    const maxP = f.maxPrice !== null && f.maxPrice !== "" ? Number(f.maxPrice) : null;

    list = list.filter((m) => {
      const tags = m.tags || {};
      const usd = getNormalizedUsdPrice(m);

      if (q) {
        const hay = `${m.title || ""} ${m.description || ""} ${m.district || ""} ${m.city_name || ""} ${m.radar_name || ""}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      if (minP !== null && (usd === null || usd < minP)) return false;
      if (maxP !== null && (usd === null || usd > maxP)) return false;

      if (f.ptype !== "all") {
        const pt = m.property_type || "flat";
        if (f.ptype === "house") {
          if (pt !== "house" && pt !== "dacha") return false;
        } else if (pt !== f.ptype) {
          return false;
        }
      }
      if (f.rooms !== "all") {
        const want = Number(f.rooms);
        const r = m.rooms;
        if (!r) return false;
        if (want >= 4 ? r < 4 : r !== want) return false;
      }
      if (f.onlyIdeal && (!m.ideal_match || m.ideal_match.tier === "other")) return false;
      if (f.onlyOwner && !tags.is_owner_text) return false;
      if (f.onlyUrgent && !tags.is_urgent) return false;
      if (f.onlyPhoto && !m.image_url) return false;
      if (f.onlyPriced && usd === null) return false;
      if (f.hideVip && m.is_vip) return false;
      if (f.hideRisks && (tags.is_ipoteka || tags.is_demolition)) return false;
      return true;
    });
  }

  // Always put missing-metric items cleanly at the bottom when sorting by a numeric metric
  const numCmpAsc = (aVal, bVal) => {
    const aOk = aVal !== null && aVal !== undefined && !Number.isNaN(aVal);
    const bOk = bVal !== null && bVal !== undefined && !Number.isNaN(bVal);
    if (!aOk && !bOk) return 0;
    if (!aOk) return 1;
    if (!bOk) return -1;
    return aVal - bVal;
  };
  const numCmpDesc = (aVal, bVal) => {
    const aOk = aVal !== null && aVal !== undefined && !Number.isNaN(aVal);
    const bOk = bVal !== null && bVal !== undefined && !Number.isNaN(bVal);
    if (!aOk && !bOk) return 0;
    if (!aOk) return 1;
    if (!bOk) return -1;
    return bVal - aVal;
  };

  if (sortKey === "score_desc") {
    list.sort((a, b) => numCmpDesc(a.opportunity_score, b.opportunity_score));
  } else if (sortKey === "price_asc") {
    list.sort((a, b) => numCmpAsc(getNormalizedUsdPrice(a), getNormalizedUsdPrice(b)));
  } else if (sortKey === "price_desc") {
    list.sort((a, b) => numCmpDesc(getNormalizedUsdPrice(a), getNormalizedUsdPrice(b)));
  } else if (sortKey === "ppm2_asc") {
    list.sort((a, b) => numCmpAsc(getNormalizedUsdPerM2(a), getNormalizedUsdPerM2(b)));
  } else if (sortKey === "deal_asc") {
    list.sort((a, b) => numCmpAsc(a.deal_vs_median_pct, b.deal_vs_median_pct));
  } else if (sortKey === "area_desc") {
    list.sort((a, b) => numCmpDesc(a.area_m2, b.area_m2));
  } else if (sortKey === "sotok_desc") {
    list.sort((a, b) => numCmpDesc(a.land_sotok, b.land_sotok));
  } else if (sortKey === "dom_desc") {
    list.sort((a, b) => numCmpDesc(a.days_on_market, b.days_on_market));
  }
  return list;
}

function renderActiveFeedChips() {
  const box = $("feedActiveChips");
  if (!box) return;
  const f = state.feedFilters;
  const chips = [];
  if ((f.q || "").trim()) chips.push({ key: "q", label: `🔍 "${esc(f.q.trim())}"` });
  if (f.minPrice !== null || f.maxPrice !== null) {
    const lo = f.minPrice !== null ? `$${fmtNum(f.minPrice)}` : "$0";
    const hi = f.maxPrice !== null ? `$${fmtNum(f.maxPrice)}` : "∞";
    chips.push({ key: "price", label: `💰 ${lo}–${hi}` });
  }
  if (f.ptype !== "all") {
    const map = { house: t("typeHouse"), flat: t("typeFlat"), elitka: t("typeElitka") };
    chips.push({ key: "ptype", label: map[f.ptype] || f.ptype });
  }
  if (f.rooms !== "all") chips.push({ key: "rooms", label: `🚪 ${f.rooms === "4" ? "4+" : f.rooms}${t("roomsShort")}` });
  if (f.onlyIdeal) chips.push({ key: "onlyIdeal", label: t("sigIdeal") });
  if (f.onlyOwner) chips.push({ key: "onlyOwner", label: t("sigOwner") });
  if (f.onlyUrgent) chips.push({ key: "onlyUrgent", label: t("sigUrgent") });
  if (f.onlyPhoto) chips.push({ key: "onlyPhoto", label: t("sigPhoto") });
  if (f.onlyPriced) chips.push({ key: "onlyPriced", label: t("sigPriced") });
  if (f.hideVip) chips.push({ key: "hideVip", label: t("sigHideVip") });
  if (f.hideRisks) chips.push({ key: "hideRisks", label: t("sigHideRisks") });

  if (!chips.length) {
    box.classList.add("hidden");
    box.innerHTML = "";
    return;
  }
  box.classList.remove("hidden");
  box.innerHTML = chips
    .map((c) => `<button type="button" class="active-chip" onclick="clearSingleFeedFilter('${c.key}')">${c.label} <span>✕</span></button>`)
    .join("");
}

window.clearSingleFeedFilter = (key) => {
  if (key === "q") {
    state.feedFilters.q = "";
    $("feedSearch").value = "";
  } else if (key === "price") {
    state.feedFilters.minPrice = null;
    state.feedFilters.maxPrice = null;
    $("feedPriceMin").value = "";
    $("feedPriceMax").value = "";
  } else if (key === "ptype") {
    state.feedFilters.ptype = "all";
    document.querySelectorAll("#feedTypePills .filter-pill").forEach((b) =>
      b.classList.toggle("active", b.dataset.ptype === "all")
    );
  } else if (key === "rooms") {
    state.feedFilters.rooms = "all";
    document.querySelectorAll("#feedRoomsPills .filter-pill").forEach((b) =>
      b.classList.toggle("active", b.dataset.rooms === "all")
    );
  } else {
    state.feedFilters[key] = false;
    const idMap = {
      onlyIdeal: "feedOnlyIdeal",
      onlyOwner: "feedOnlyOwner",
      onlyUrgent: "feedOnlyUrgent",
      onlyPhoto: "feedOnlyPhoto",
      onlyPriced: "feedOnlyPriced",
      hideVip: "feedHideVip",
      hideRisks: "feedHideRisks",
    };
    if (idMap[key] && $(idMap[key])) $(idMap[key]).checked = false;
  }
  renderFeedView();
};

function syncViewGroupButtons() {
  document.querySelectorAll("#feedViewSwitch .lang-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.fview === state.feedView);
  });
  document.querySelectorAll("#feedGroupSwitch .lang-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.fgroup === state.feedGroup);
  });
  const grpSwitch = $("feedGroupSwitch");
  if (grpSwitch) grpSwitch.classList.toggle("hidden", state.feedView !== "list");

  document.querySelectorAll("#savedViewSwitch .lang-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.sview === state.savedView);
  });
}

function renderFeedView() {
  const sel = $("feedSort");
  if (sel) sel.value = state.feedSort;
  syncViewGroupButtons();
  updateFeedFilterBadge();
  renderActiveFeedChips();
  const filtered = applyFeedSortAndFilters(state.matches, state.feedSort, true);
  const countText = t("showingCount", { shown: filtered.length, total: state.matches.length });
  const countEl = $("feedResultCount");
  if (countEl) countEl.textContent = countText;
  const inlineEl = $("feedCountInline");
  if (inlineEl) inlineEl.textContent = `${filtered.length} ${t("sortCount").toLowerCase()}`;

  const container = $("matchesList");
  if (state.feedView === "list") {
    container.className = "compact-list";
    renderCompactList(container, filtered, false, state.feedGroup);
  } else {
    container.className = "matches-grid";
    renderMatches(container, filtered, false);
  }
}

function renderSavedComparison(sorted) {
  const card = $("savedCompareCard");
  const box = $("savedCompareTable");
  if (!card || !box) return;
  if (!sorted || sorted.length < 2) {
    card.classList.add("hidden");
    return;
  }
  card.classList.remove("hidden");
  const items = sorted.slice(0, 6);
  const bestScore = Math.max(...items.map((m) => m.opportunity_score || 0));
  const prices = items.map(getNormalizedUsdPrice).filter((v) => v !== null);
  const minPrice = prices.length ? Math.min(...prices) : null;
  const ppm2s = items.map(getNormalizedUsdPerM2).filter((v) => v !== null);
  const minPpm2 = ppm2s.length ? Math.min(...ppm2s) : null;
  const areas = items.map((m) => m.area_m2).filter((v) => v !== null && v !== undefined);
  const maxArea = areas.length ? Math.max(...areas) : null;

  const headCols = items
    .map((m) => `<th><a href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer">${esc((m.title || "").slice(0, 26))}</a></th>`)
    .join("");

  const mkRow = (label, cellFn) => `<tr><th>${label}</th>${items.map(cellFn).join("")}</tr>`;
  const hasAnyNote = items.some((m) => m.user_note);
  box.innerHTML = `
    <table class="compare-table">
      <thead><tr><th>${t("cmpMetric")}</th>${headCols}</tr></thead>
      <tbody>
        ${mkRow(t("cmpScore"), (m) => `<td class="${(m.opportunity_score || 0) === bestScore ? "compare-win" : ""}">⚡ ${m.opportunity_score || 50} (${esc(m.opportunity_grade || "C")})</td>`)}
        ${mkRow(t("cmpPrice"), (m) => {
          const p = getNormalizedUsdPrice(m);
          return `<td class="${p !== null && p === minPrice ? "compare-win" : ""}">${p !== null ? `$${fmtNum(p)}` : "—"}</td>`;
        })}
        ${mkRow(t("cmpArea"), (m) => {
          const parts = [m.area_m2 ? `${m.area_m2}m²` : "", m.land_sotok ? `${m.land_sotok}${t("sotokShort")}` : "", m.rooms ? `${m.rooms}${t("roomsShort")}` : ""].filter(Boolean);
          return `<td class="${m.area_m2 && m.area_m2 === maxArea ? "compare-win" : ""}">${parts.join(" · ") || "—"}</td>`;
        })}
        ${mkRow(t("cmpPpm2"), (m) => {
          const pm = getNormalizedUsdPerM2(m);
          return `<td class="${pm !== null && pm === minPpm2 ? "compare-win" : ""}">${pm !== null ? `$${fmtNum(Math.round(pm))}/m²` : "—"}</td>`;
        })}
        ${mkRow(t("cmpFair"), (m) => {
          const fv = m.fair_value;
          if (!fv) return "<td>—</td>";
          const cls = fv.diff_pct <= -5 ? "compare-win" : "";
          const sign = fv.diff_pct > 0 ? "+" : "";
          return `<td class="${cls}">$${fmtNum(fv.fair_usd)} (${sign}${fv.diff_pct}%)</td>`;
        })}
        ${mkRow(t("cmpAllIn"), (m) => {
          const ec = m.economics;
          if (!ec) return "<td>—</td>";
          return `<td>$${fmtNum(ec.all_in_usd)}</td>`;
        })}
        ${mkRow(t("cmpYield"), (m) => {
          const ec = m.economics;
          if (!ec || !ec.gross_yield_pct) return "<td>—</td>";
          return `<td>${ec.gross_yield_pct}% · ${ec.payback_years}y</td>`;
        })}
        ${mkRow(t("cmpDistrict"), (m) => `<td>${esc(m.district || m.city_name || "—")}</td>`)}
        ${mkRow(t("cmpDom"), (m) => `<td>${m.days_on_market !== null && m.days_on_market !== undefined ? `${m.days_on_market}d` : "—"}</td>`)}
        ${mkRow(t("cmpStage"), (m) => `<td>${esc(formatPipelineLabel(m.pipeline_status || "watching"))}</td>`)}
        ${mkRow(t("cmpInspect"), (m) => {
          const cl = m.inspection_checklist || {};
          const done = Object.values(cl).filter(Boolean).length;
          const scStr = m.inspection_score ? `${m.inspection_score}/10` : "";
          return `<td>${done ? `${done}/6` : "—"}${scStr ? ` · ⭐${scStr}` : ""}</td>`;
        })}
        ${mkRow(t("cmpSignals"), (m) => {
          const tg = m.tags || {};
          const s = [
            tg.is_owner_text ? "👤" : "",
            tg.is_urgent ? "🔥" : "",
            tg.is_docs_ready ? "📄" : "",
            tg.is_ipoteka ? "🏦" : "",
            tg.is_demolition ? "⚠️" : "",
          ].filter(Boolean);
          return `<td>${s.join(" ") || "—"}</td>`;
        })}
        ${hasAnyNote ? mkRow(t("cmpNote"), (m) => `<td style="color:#fde68a">${esc(m.user_note || "—")}</td>`) : ""}
      </tbody>
    </table>`;
}

function renderSavedView() {
  const sel = $("savedSort");
  if (sel) sel.value = state.savedSort;
  syncViewGroupButtons();
  document.querySelectorAll("#savedPipelineBar .pill-btn").forEach((b) => {
    b.classList.toggle("active", b.dataset.stage === state.savedPipelineStage);
  });
  let list = state.savedMatches || [];
  if (state.savedPipelineStage && state.savedPipelineStage !== "all") {
    list = list.filter((m) => (m.pipeline_status || "watching") === state.savedPipelineStage);
  }
  const sorted = applyFeedSortAndFilters(list, state.savedSort, false);
  renderSavedComparison(sorted);
  const container = $("savedList");
  if (state.savedView === "list") {
    container.className = "compact-list";
    renderCompactList(container, sorted, true, "none");
  } else {
    container.className = "matches-grid";
    renderMatches(container, sorted, true);
  }
}

// ---------- Compact Price-Ordered List Renderer (Easy At-a-Glance Navigation!) ----------
function getPriceTierBucket(m) {
  const usd = getNormalizedUsdPrice(m);
  if (usd === null) return { order: 99, label: t("tierUnpriced") };
  if (usd < 40000) return { order: 1, label: "< $40,000" };
  if (usd < 45000) return { order: 2, label: "$40,000 – $45,000" };
  if (usd < 50000) return { order: 3, label: "$45,000 – $50,000" };
  if (usd <= 55000) return { order: 4, label: "$50,000 – $55,000" };
  if (usd <= 65000) return { order: 5, label: "$55,000 – $65,000" };
  return { order: 6, label: "$65,000+" };
}

function buildCompactRowHtml(m, rankNum) {
  const usd = getNormalizedUsdPrice(m);
  const priceStr =
    usd !== null
      ? `$${fmtNum(usd)}`
      : m.price !== null
      ? fmtNum(m.price)
      : m.parsed_price !== null
      ? `~${fmtNum(m.parsed_price)}`
      : t("priceNotListed");

  const dist = m.district || m.city_name || "—";
  const specs = [];
  if (m.rooms) specs.push(`🚪 ${m.rooms}${t("roomsShort")}`);
  if (m.land_sotok) specs.push(`🌿 ${m.land_sotok}${t("sotokShort")}`);
  if (m.area_m2) specs.push(`${m.area_m2}m²`);
  const ppm2 = getNormalizedUsdPerM2(m);
  if (ppm2) specs.push(`$${fmtNum(Math.round(ppm2))}/m²`);

  const tg = m.tags || {};
  const icons = [];
  if (m.property_type === "house" || m.property_type === "dacha") icons.push("🏡");
  if (tg.is_owner_text) icons.push("👤");
  if (tg.is_urgent) icons.push("🔥");
  if (tg.is_ipoteka) icons.push("🏦");
  if (tg.is_demolition) icons.push("⚠️");

  const fv = m.fair_value;
  const fvPill =
    fv && fv.diff_pct <= -5
      ? `<span class="pro-pill pro-pill-good">Fair ${fv.diff_pct}%</span>`
      : fv && fv.diff_pct >= 10
      ? `<span class="pro-pill pro-pill-warn">Fair +${fv.diff_pct}%</span>`
      : m.deal_vs_median_pct !== null && m.deal_vs_median_pct <= -5
      ? `<span class="pro-pill pro-pill-good">${m.deal_vs_median_pct}%</span>`
      : "";
  const dup = m.duplicate_cluster;
  let dupPill = "";
  if (dup && dup.same_photo_diff_price) {
    const savVal = dup.savings_vs_highest_usd || 0;
    const savLbl = savVal >= 1000 ? `$${(savVal / 1000).toFixed(savVal % 1000 === 0 ? 0 : 1)}k` : `$${fmtNum(savVal)}`;
    dupPill = `<span class="pro-pill pro-pill-photo">📸 ${dup.cluster_size}x · −${savLbl}</span>`;
  } else if (dup && dup.same_photo && dup.cluster_size >= 2) {
    dupPill = `<span class="pro-pill pro-pill-dup">📸 ${dup.cluster_size}x</span>`;
  } else if (dup && dup.cluster_size >= 2) {
    dupPill = `<span class="pro-pill pro-pill-dup">👥 ${dup.cluster_size}x${dup.cluster_min_usd ? ` · $${Math.round(dup.cluster_min_usd / 1000)}k` : ""}</span>`;
  }
  const ideal = m.ideal_match;
  const idealPill =
    ideal && ideal.tier === "perfect"
      ? `<span class="pro-pill pro-pill-ideal">${t("idealPerfectPill")}</span>`
      : ideal && ideal.tier === "near"
      ? `<span class="pro-pill trend-stable">${t("idealNearPill")}</span>`
      : "";
  const neg = m.negotiation;
  const negPill =
    neg && neg.level === "high"
      ? `<span class="pro-pill pro-pill-neg">🤝 −${neg.discount_min_pct}..${neg.discount_max_pct}%</span>`
      : "";

  const sc = m.opportunity_score || 50;
  const scCls = sc >= 76 ? "" : sc >= 55 ? "mid" : "low";
  const isSaved = m.user_status === "saved";
  const isExp = state.expandedMatchIds.has(m.match_id);
  const pipeBadge =
    isSaved && m.pipeline_status && m.pipeline_status !== "watching"
      ? `<span class="pro-pill trend-stable">${esc(formatPipelineLabel(m.pipeline_status))}</span>`
      : "";

  return `
  <div class="compact-row-wrap ${!m.is_baseline && m.user_status === "new" ? "is-new" : ""}" id="crow-${m.match_id}">
    <div class="compact-row" onclick="toggleCompactRow(${m.match_id})">
      <div class="compact-thumb-box">
        ${m.image_url ? `<img src="${esc(m.image_url)}" alt="" loading="lazy" />` : `<div class="compact-thumb-empty">🏠</div>`}
        <span class="compact-rank">#${rankNum}</span>
        <span class="compact-score-dot ${scCls}">⚡${sc}</span>
      </div>
      <div class="compact-main">
        <div class="compact-top">
          <span class="compact-price">${esc(priceStr)}</span>
          <span class="compact-dist">📍 ${esc(dist)}</span>
          ${idealPill}${fvPill}${dupPill}${negPill}${pipeBadge}
          ${icons.length ? `<span style="font-size:0.72rem">${icons.join(" ")}</span>` : ""}
        </div>
        <div class="compact-specs">${specs.join(" · ") || esc(m.elapsed_time || "—")}${specs.length && m.elapsed_time ? ` · ${esc(m.elapsed_time)}` : ""}</div>
        <div class="compact-title">${esc(m.title)}</div>
        ${m.user_note ? `<div class="compact-note-pill">📝 ${esc(m.user_note)}</div>` : ""}
      </div>
      <div class="compact-actions" onclick="event.stopPropagation()">
        <button type="button" class="compact-act-btn ${isSaved ? "saved" : ""}" onclick="setMatchStatus(${m.match_id}, '${isSaved ? "seen" : "saved"}')" title="${t("btnSave")}">${isSaved ? "★" : "☆"}</button>
        <a class="compact-act-btn open" href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer" title="${t("btnOpen")}">↗</a>
      </div>
    </div>
    ${
      isExp
        ? `<div class="compact-expand">
            <div style="font-weight:700;font-size:0.86rem">${esc(m.title)}</div>
            ${m.description ? `<div class="muted small" style="line-height:1.4">${esc(m.description)}</div>` : ""}
            ${buildProExpandHtml(m, isSaved)}
            <div class="compact-expand-actions">
              <button type="button" class="btn btn-secondary btn-xs" onclick="editMatchNote(${m.match_id}, '${escJsAttr(m.user_note || "")}')">${t("btnNote")}</button>
              <button type="button" class="btn btn-secondary btn-xs" onclick="shareListing('${escJsAttr(m.title)}', '${escJsAttr(priceStr)}', '${escJsAttr(m.full_url)}')">${t("btnShare")}</button>
              <button type="button" class="btn btn-secondary btn-xs" onclick="setMatchStatus(${m.match_id}, 'hidden')">🙈</button>
              <a class="btn btn-primary btn-xs" href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer">${t("btnOpen")}</a>
            </div>
          </div>`
        : ""
    }
  </div>`;
}

function renderCompactList(container, list, isSavedView, groupBy) {
  if (!list.length) {
    container.innerHTML = `
      <div class="empty-state">
        <h3>${isSavedView ? t("noSavedTitle") : t("noMatchesTitle")}</h3>
        <p>${isSavedView ? t("noSavedDesc") : t("noMatchesDesc")}</p>
      </div>`;
    return;
  }

  if (!groupBy || groupBy === "none") {
    container.innerHTML = list.map((m, i) => buildCompactRowHtml(m, i + 1)).join("");
    return;
  }

  const groups = new Map();
  for (const m of list) {
    let key, label, order;
    if (groupBy === "tier") {
      const b = getPriceTierBucket(m);
      key = `${b.order}:${b.label}`;
      label = `💰 ${b.label}`;
      order = b.order;
    } else {
      const d = m.district || m.city_name || "Other";
      key = d;
      label = `📍 ${d}`;
      order = d === "30 mkr" ? 0 : 1;
    }
    if (!groups.has(key)) groups.set(key, { label, order, items: [] });
    groups.get(key).items.push(m);
  }

  const sortedGroups = Array.from(groups.values()).sort((a, b) => {
    if (groupBy === "tier") return a.order - b.order;
    if (a.order !== b.order) return a.order - b.order;
    return b.items.length - a.items.length;
  });

  container.innerHTML = sortedGroups
    .map((g, gIdx) => {
      const prices = g.items.map(getNormalizedUsdPrice).filter((p) => p !== null);
      const minP = prices.length ? `$${fmtNum(Math.min(...prices))}` : "";
      const meta = `${g.items.length}${minP ? ` · ${t("fromPrice", { p: minP })}` : ""}`;
      return `
      <details class="list-group" ${gIdx < 4 ? "open" : ""}>
        <summary>
          <span class="list-group-title">${esc(g.label)}</span>
          <span class="list-group-meta">${meta}</span>
        </summary>
        <div class="list-group-items">
          ${g.items.map((m, i) => buildCompactRowHtml(m, i + 1)).join("")}
        </div>
      </details>`;
    })
    .join("");
}

function patchCompactRowInPlace(matchId) {
  const el = document.getElementById(`crow-${matchId}`);
  if (!el) return false;
  const list = state.activeTab === "saved" ? state.savedMatches : state.matches;
  const m = (list || []).find((x) => x.match_id === matchId);
  if (!m) return false;
  const rankEl = el.querySelector(".compact-rank");
  const rankNum = rankEl ? Number(rankEl.textContent.replace("#", "")) || 1 : 1;
  el.outerHTML = buildCompactRowHtml(m, rankNum);
  return true;
}

window.toggleCompactRow = (matchId) => {
  if (state.expandedMatchIds.has(matchId)) state.expandedMatchIds.delete(matchId);
  else state.expandedMatchIds.add(matchId);
  if (!patchCompactRowInPlace(matchId)) {
    if (state.activeTab === "saved") renderSavedView();
    else renderFeedView();
  }
};

window.editMatchNote = async (matchId, existingNote) => {
  const next = prompt(t("notePrompt"), existingNote || "");
  if (next === null) return;
  const cleanNote = next.trim() || null;
  for (const arr of [state.matches, state.savedMatches]) {
    const m = (arr || []).find((x) => x.match_id === matchId);
    if (m) m.user_note = cleanNote;
  }
  if (!patchCompactRowInPlace(matchId)) {
    if (state.activeTab === "saved") renderSavedView();
    else renderFeedView();
  }
  try {
    await api(`/api/matches/${matchId}`, {
      method: "PATCH",
      body: JSON.stringify({ update_note: true, user_note: next }),
    });
    toast(t("noteSaved"));
  } catch (e) {
    toast(e.message, "err");
    await Promise.all([loadMatches(), loadSaved()]);
  }
};

// ---------- Rendering: Property Cards (Feed & Saved) ----------
function renderMatches(container, list, isSavedView) {
  if (!list.length) {
    container.innerHTML = `
      <div class="empty-state">
        <h3>${isSavedView ? t("noSavedTitle") : t("noMatchesTitle")}</h3>
        <p>${isSavedView ? t("noSavedDesc") : t("noMatchesDesc")}</p>
      </div>`;
    return;
  }

  container.innerHTML = list
    .map((m) => {
      const priceStr =
        m.price !== null
          ? fmtNum(m.price)
          : m.parsed_price !== null
          ? `~${fmtNum(m.parsed_price)} ${t("priceFromText")}`
          : t("priceNotListed");

      const subParts = [];
      if (m.rooms) subParts.push(`🚪 ${m.rooms}${t("roomsShort")}`);
      if (m.land_sotok) subParts.push(`🌿 ${m.land_sotok} ${t("sotokShort")}`);
      if (m.area_m2) subParts.push(`📐 ${m.area_m2}m²`);
      if (m.price_per_m2) subParts.push(`${fmtNum(Math.round(m.price_per_m2))}/m²`);

      const tags = m.tags || {};
      // Prioritize max 3 highest-impact signals so every card stays clean & calm on iPhone!
      const smartBadges = [];
      if (tags.is_demolition) smartBadges.push(`<span class="pill pill-red">${t("badgeDemolition")}</span>`);
      if (tags.is_ipoteka) smartBadges.push(`<span class="pill pill-red">${t("badgeIpoteka")}</span>`);
      if (m.property_type === "house") smartBadges.push(`<span class="pill pill-blue">${t("badgeHouse")}</span>`);
      else if (m.property_type === "dacha") smartBadges.push(`<span class="pill pill-blue">${t("badgeDacha")}</span>`);
      else if (m.property_type === "elitka") smartBadges.push(`<span class="pill pill-blue">${t("badgeElitka")}</span>`);
      if (tags.is_owner_text) smartBadges.push(`<span class="pill pill-green">${t("badgeOwnerText")}</span>`);
      if (tags.is_urgent) smartBadges.push(`<span class="pill pill-amber">${t("badgeUrgent")}</span>`);
      if (tags.is_karobka) smartBadges.push(`<span class="pill pill-muted">${t("badgeKarobka")}</span>`);
      if (tags.is_docs_ready) smartBadges.push(`<span class="pill pill-muted">${t("badgeDocs")}</span>`);
      const visibleBadges = smartBadges.slice(0, 3);

      let dealPill = "";
      if (m.deal_vs_median_pct !== null && m.deal_vs_median_pct !== undefined) {
        const basis = m.deal_basis === "m2" ? " /m²" : "";
        if (m.deal_vs_median_pct <= -5) {
          dealPill = `<span class="pill pill-green">${t("belowMedian", { pct: Math.abs(m.deal_vs_median_pct), basis })}</span>`;
        } else if (m.deal_vs_median_pct >= 12) {
          dealPill = `<span class="pill pill-red">${t("aboveMedian", { pct: m.deal_vs_median_pct, basis })}</span>`;
        }
      }

      let photoConflictHtml = "";
      const dup = m.duplicate_cluster;
      if (dup && dup.same_photo_diff_price) {
        photoConflictHtml = `
          <div class="dup-cluster-box same-photo" style="margin:6px 0 0;padding:6px 9px;font-size:0.76rem">
            <strong style="color:#fb7185">${t("samePhotoDiffTitle")}</strong>
            <div>$${fmtNum(dup.cluster_min_usd)} vs $${fmtNum(dup.cluster_max_usd)} · <span style="color:#34d399;font-weight:700">${t("samePhotoSave", { s: fmtNum(dup.savings_vs_highest_usd) })}</span></div>
          </div>`;
      }

      const domPill =
        m.days_on_market !== null && m.days_on_market !== undefined && m.days_on_market >= 10
          ? `<span class="pill pill-amber">${t("daysOnMarket", { d: m.days_on_market })}</span>`
          : "";

      const leftBadges = [];
      if (m.opportunity_score) {
        const scCls = m.opportunity_score >= 76 ? "pill-green" : m.opportunity_score >= 63 ? "pill-blue" : m.opportunity_score < 46 ? "pill-red" : "pill-glass";
        leftBadges.push(`<span class="pill ${scCls}">⚡ ${m.opportunity_score}</span>`);
      }
      if (!m.is_baseline && m.user_status === "new") leftBadges.push(`<span class="pill pill-green">${t("badgeNew")}</span>`);
      if (m.is_vip) leftBadges.push(`<span class="pill pill-amber">👑 VIP</span>`);

      const distBadge = m.district || m.city_name || m.radar_name || "";

      return `
      <article class="match-card ${!m.is_baseline && m.user_status === "new" ? "is-new" : ""}">
        <a class="match-img-wrap" href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer">
          ${
            m.image_url
              ? `<img src="${esc(m.image_url)}" alt="" loading="lazy" />`
              : `<div class="match-img-placeholder">${t("noPhoto")}</div>`
          }
          <div class="match-badges-overlay">
            <div style="display:flex;gap:5px">${leftBadges.join("")}</div>
            ${distBadge ? `<span class="pill pill-glass">📍 ${esc(distBadge)}</span>` : ""}
          </div>
          <div class="match-price-overlay">
            <span class="match-price">${esc(priceStr)}</span>
            ${subParts.length ? `<span class="match-subprice">${subParts.join(" · ")}</span>` : ""}
          </div>
        </a>
        <div class="match-body">
          <h3 class="match-title"><a href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer">${esc(m.title)}</a></h3>
          <div class="match-subline">
            <span>🕒 ${esc(m.elapsed_time || "—")} · ${esc(m.radar_name || "")}</span>
            ${dealPill}
          </div>
          ${visibleBadges.length || domPill ? `<div class="match-meta-row">${visibleBadges.join("")}${domPill}</div>` : ""}
          ${photoConflictHtml}
          ${m.user_note ? `<div class="card-note-banner">📝 ${esc(m.user_note)}</div>` : ""}
          ${m.description ? `<div class="match-desc" onclick="this.classList.toggle('expanded')">${esc(m.description)}</div>` : ""}
        </div>
        <div class="match-footer">
          <div class="match-footer-left">
            <button class="btn btn-secondary btn-xs" onclick="setMatchStatus(${m.match_id}, '${m.user_status === "saved" ? "seen" : "saved"}')">
              ${m.user_status === "saved" ? t("btnSaved") : t("btnSave")}
            </button>
            <button class="btn btn-secondary btn-xs" onclick="editMatchNote(${m.match_id}, '${escJsAttr(m.user_note || "")}')" aria-label="Note">📝</button>
            ${
              m.user_status === "new"
                ? `<button class="btn btn-secondary btn-xs" onclick="setMatchStatus(${m.match_id}, 'seen')">${t("btnSeen")}</button>`
                : ""
            }
            <button class="btn btn-secondary btn-xs" onclick="shareListing('${escJsAttr(m.title)}', '${escJsAttr(priceStr)}', '${escJsAttr(m.full_url)}')" aria-label="Share">${t("btnShare")}</button>
            <button class="btn btn-secondary btn-xs" onclick="setMatchStatus(${m.match_id}, 'hidden')" aria-label="Hide">🙈</button>
          </div>
          <a class="btn btn-primary btn-xs" href="${esc(m.full_url)}" target="_blank" rel="noopener noreferrer">${t("btnOpen")}</a>
        </div>
      </article>`;
    })
    .join("");
}

// Native iOS Share Sheet!
window.shareListing = async (title, price, url) => {
  const shareText = `${title} — ${price}`;
  if (navigator.share) {
    try {
      await navigator.share({ title: shareText, text: shareText, url });
      return;
    } catch {}
  }
  try {
    await navigator.clipboard.writeText(`${shareText}\n${url}`);
    toast(t("toastLinkCopied"));
  } catch {
    window.open(url, "_blank");
  }
};

// ---------- Health Table ----------
function renderHealthTable() {
  const runs = state.health?.recent_runs || [];
  const tbody = $("healthTableBody");
  if (!runs.length) {
    tbody.innerHTML = `<tr><td colspan="7" class="muted" style="text-align:center;padding:24px">${t("noScansYet")}</td></tr>`;
    return;
  }
  tbody.innerHTML = runs
    .map(
      (r) => `
    <tr>
      <td>${esc((r.started_at || "").slice(5, 16).replace("T", " "))}</td>
      <td>${esc(r.radar_name || `#${r.radar_id}`)}</td>
      <td>${r.status === "ok" ? `<span class="pill pill-green">OK</span>` : `<span class="pill pill-red">ERR</span>`}</td>
      <td>${r.duration_ms}ms</td>
      <td>${r.items_fetched}</td>
      <td>${r.new_matches}</td>
      <td class="muted">${esc(r.error_message || "—")}</td>
    </tr>`
    )
    .join("");
}

// ---------- Actions ----------
window.scanOne = async (id, btn) => {
  if (btn) btn.disabled = true;
  try {
    const res = await api(`/api/radars/${id}/scan`, { method: "POST" });
    if (res.status === "ok") {
      const msg = res.baseline_seeded
        ? t("toastBaselineArmed", { n: res.items_fetched })
        : t("toastScanOk", { new: res.new_matches, drops: res.price_drops });
      toast(msg, "ok");
    } else {
      toast(t("toastScanFail", { err: res.error }), "err");
    }
    await Promise.all([loadRadars(), loadMatches(), loadSaved(), loadPulse(), loadHealth()]);
  } catch (e) {
    toast(e.message, "err");
  } finally {
    if (btn) btn.disabled = false;
  }
};

window.toggleRadar = async (id, enabled) => {
  try {
    await api(`/api/radars/${id}`, {
      method: "PUT",
      body: JSON.stringify({ enabled }),
    });
    toast(enabled ? t("toastResumed") : t("toastPaused"));
    await Promise.all([loadRadars(), loadHealth()]);
  } catch (e) {
    toast(e.message, "err");
  }
};

window.deleteRadar = async (id, name) => {
  if (!confirm(t("deleteConfirm", { name }))) return;
  try {
    await api(`/api/radars/${id}`, { method: "DELETE" });
    toast(t("toastDeleted"));
    await Promise.all([loadRadars(), loadMatches(), loadSaved(), loadPulse(), loadHealth()]);
  } catch (e) {
    toast(e.message, "err");
  }
};

window.viewRadarFeed = (id) => {
  $("feedRadarFilter").value = String(id);
  setFeedMode("baseline");
  switchTab("feed");
};

window.setMatchStatus = async (matchId, user_status) => {
  // Optimistic 0ms UI update (eliminates 4-request reload stall on star/hide clicks!)
  const prevMatches = state.matches;
  const prevSaved = state.savedMatches;
  const target =
    (state.matches || []).find((x) => x.match_id === matchId) ||
    (state.savedMatches || []).find((x) => x.match_id === matchId);

  if (target) {
    const updated = { ...target, user_status };
    if (user_status === "hidden") {
      state.matches = (state.matches || []).filter((x) => x.match_id !== matchId);
      state.savedMatches = (state.savedMatches || []).filter((x) => x.match_id !== matchId);
    } else {
      state.matches = (state.matches || []).map((x) => (x.match_id === matchId ? updated : x));
      if (user_status === "saved") {
        const exists = (state.savedMatches || []).some((x) => x.match_id === matchId);
        state.savedMatches = exists
          ? state.savedMatches.map((x) => (x.match_id === matchId ? updated : x))
          : [updated, ...(state.savedMatches || [])];
      } else {
        state.savedMatches = (state.savedMatches || []).filter((x) => x.match_id !== matchId);
      }
    }
    updateBadges();
    if (state.activeTab === "saved") renderSavedView();
    else if (user_status === "hidden" || !patchCompactRowInPlace(matchId)) renderFeedView();
    else renderSavedView();
  }

  try {
    await api(`/api/matches/${matchId}`, {
      method: "PATCH",
      body: JSON.stringify({ user_status }),
    });
  } catch (e) {
    state.matches = prevMatches;
    state.savedMatches = prevSaved;
    updateBadges();
    renderFeedView();
    renderSavedView();
    toast(e.message, "err");
  }
};

function setFeedMode(mode) {
  state.feedMode = mode;
  document.querySelectorAll("#feedQuickPills .filter-pill").forEach((b) => {
    b.classList.toggle("active", b.dataset.feedMode === mode);
  });
}

document.querySelectorAll("#feedQuickPills .filter-pill").forEach((btn) => {
  btn.addEventListener("click", () => {
    setFeedMode(btn.dataset.feedMode);
    loadMatches();
  });
});

// ---------- Filter Builder Bottom Sheet ----------
function populateModalCatalogSelectors() {
  const subcats = state.catalog.realEstate.subCategories || [];
  $("fSubcategory").innerHTML =
    `<option value="">${t("allRealEstate")}</option>` +
    subcats
      .map((s) => {
        const label = state.lang === "ru" ? s.categoryNameRu : state.lang === "tm" ? s.categoryName : `${s.categoryName} — ${s.categoryNameRu}`;
        return `<option value="${s.id}">${esc(label)}</option>`;
      })
      .join("");

  const regions = state.catalog.regions || [];
  $("fCity").innerHTML =
    `<option value="all">${t("allTurkmenistan")}</option>` +
    regions
      .map((r) => {
        const label = state.lang === "ru" ? r.name_ru : state.lang === "tm" ? r.name : `${r.name} / ${r.name_ru}`;
        return `<option value="${r.code}">${esc(label)}</option>`;
      })
      .join("");
}

function renderSubCities() {
  const code = $("fCity").value;
  const block = $("subCitiesBlock");
  const zonesBox = $("subCityZones");
  const region = state.catalog.regions.find((r) => r.code === code);
  if (!region || !(region.cities || []).length) {
    block.classList.add("hidden");
    if (zonesBox) zonesBox.innerHTML = "";
    return;
  }
  block.classList.remove("hidden");

  const allCities = region.cities;
  const allIds = allCities.map((c) => String(c.id));
  const allSelected = allIds.length > 0 && allIds.every((id) => state.selectedSubCities.has(id));

  // 1-Tap Zone Selector + All / Clear Bar
  if (zonesBox) {
    const pills = [];
    pills.push(
      `<button type="button" class="zone-pill zone-pill-all ${allSelected ? "active" : ""}" data-zone-action="all">${t("zoneAll")} <span class="zone-cnt">${allIds.length}</span></button>`
    );

    if (code === "AG") {
      const cityIdSet = new Set(allIds);
      for (const z of ASHGABAT_ZONES) {
        const validIds = z.ids.filter((id) => cityIdSet.has(id));
        if (!validIds.length) continue;
        const selCount = validIds.filter((id) => state.selectedSubCities.has(id)).length;
        const isFull = selCount === validIds.length;
        const isPartial = selCount > 0 && !isFull;
        const cls = isFull ? "active" : isPartial ? "partial" : "";
        const label = state.lang === "ru" ? z.labelRu : state.lang === "tm" ? z.labelTm : z.labelEn;
        const cntText = selCount > 0 ? `${selCount}/${validIds.length}` : `${validIds.length}`;
        pills.push(
          `<button type="button" class="zone-pill ${cls}" data-zone-id="${z.id}">${label} <span class="zone-cnt">${cntText}</span></button>`
        );
      }
    }

    if (state.selectedSubCities.size > 0) {
      pills.push(
        `<button type="button" class="zone-pill zone-pill-clear" data-zone-action="clear">${t("zoneClear")}</button>`
      );
    }

    zonesBox.innerHTML = pills.join("");

    zonesBox.querySelectorAll(".zone-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        const action = btn.dataset.zoneAction;
        const zoneId = btn.dataset.zoneId;
        if (action === "all") {
          if (allSelected) {
            state.selectedSubCities.clear();
          } else {
            state.selectedSubCities = new Set(allIds);
          }
        } else if (action === "clear") {
          state.selectedSubCities.clear();
        } else if (zoneId) {
          const z = ASHGABAT_ZONES.find((x) => x.id === zoneId);
          if (z) {
            const validIds = z.ids.filter((id) => allIds.includes(id));
            const allInZone = validIds.every((id) => state.selectedSubCities.has(id));
            if (allInZone) {
              validIds.forEach((id) => state.selectedSubCities.delete(id));
            } else {
              validIds.forEach((id) => state.selectedSubCities.add(id));
            }
          }
        }
        renderSubCities();
        updateUrlPreview();
      });
    });
  }

  const q = ($("subCitySearch").value || "").trim().toLowerCase();
  const list = allCities.filter(
    (c) => !q || (c.name || "").toLowerCase().includes(q) || (c.name_ru || "").toLowerCase().includes(q)
  );
  $("subCitiesSelectedCount").textContent = state.selectedSubCities.size
    ? t("subSelected", { n: state.selectedSubCities.size })
    : t("subOptional");

  const renderChip = (c) => {
    const idStr = String(c.id);
    const sel = state.selectedSubCities.has(idStr);
    return `<button type="button" class="choice-chip ${sel ? "selected" : ""}" data-subcity="${idStr}">${esc(c.name_ru || c.name)}</button>`;
  };

  // For Ashgabat without search filter, organize chips cleanly under Center / South / East / West / North headers
  if (code === "AG" && !q) {
    const byId = new Map(allCities.map((c) => [String(c.id), c]));
    const used = new Set();
    const htmlParts = [];
    for (const z of ASHGABAT_ZONES) {
      const items = z.ids.map((id) => byId.get(id)).filter(Boolean);
      if (!items.length) continue;
      items.forEach((c) => used.add(String(c.id)));
      const label = state.lang === "ru" ? z.labelRu : state.lang === "tm" ? z.labelTm : z.labelEn;
      htmlParts.push(`<div class="zone-group-header">${label} (${items.length})</div>`);
      htmlParts.push(items.map(renderChip).join(""));
    }
    const leftovers = allCities.filter((c) => !used.has(String(c.id)));
    if (leftovers.length) {
      htmlParts.push(`<div class="zone-group-header">${t("zoneOther")} (${leftovers.length})</div>`);
      htmlParts.push(leftovers.map(renderChip).join(""));
    }
    $("subCitiesChips").innerHTML = htmlParts.join("");
  } else {
    $("subCitiesChips").innerHTML = list.map(renderChip).join("");
  }

  $("subCitiesChips").querySelectorAll(".choice-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idStr = btn.dataset.subcity;
      if (state.selectedSubCities.has(idStr)) state.selectedSubCities.delete(idStr);
      else state.selectedSubCities.add(idStr);
      renderSubCities();
      updateUrlPreview();
    });
  });
}

function renderDynamicOptions() {
  const subId = $("fSubcategory").value;
  const block = $("dynamicOptionsBlock");
  const sub = state.catalog.realEstate.subCategories.find((s) => String(s.id) === String(subId));
  const options = sub?.options || [];
  if (!options.length) {
    block.innerHTML = "";
    return;
  }
  // Keep Property Type & Rooms expanded by default, collapse the rest until tapped (or if it has selections!)
  const defaultOpen = new Set(["emlakgornush", "otagsany"]);
  block.innerHTML = options
    .map((opt) => {
      const chosen = state.selectedOpts[opt.code] || new Set();
      const title = state.lang === "ru" ? opt.nameRu : state.lang === "tm" ? opt.name : `${opt.name} / ${opt.nameRu}`;
      const isOpen = defaultOpen.has(opt.code) || chosen.size > 0;
      const countBadge = chosen.size > 0 ? `<span class="pill pill-green" style="margin-left:6px">${chosen.size}</span>` : "";
      return `
      <details class="option-group" ${isOpen ? "open" : ""}>
        <summary><span>${esc(title)}${countBadge}</span></summary>
        <div class="option-group-body">
          <div class="chip-box">
            ${(opt.optVals || [])
              .map((v) => {
                const isSel = chosen.has(v.code);
                return `<button type="button" class="choice-chip ${isSel ? "selected" : ""}" data-opt="${esc(opt.code)}" data-val="${esc(v.code)}">${esc(v.nameRu || v.name)}</button>`;
              })
              .join("")}
          </div>
        </div>
      </details>`;
    })
    .join("");

  block.querySelectorAll(".choice-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const code = btn.dataset.opt;
      const val = btn.dataset.val;
      if (!state.selectedOpts[code]) state.selectedOpts[code] = new Set();
      if (state.selectedOpts[code].has(val)) state.selectedOpts[code].delete(val);
      else state.selectedOpts[code].add(val);
      renderDynamicOptions();
      updateUrlPreview();
    });
  });
}

function applyPreset(key) {
  const p = QUICK_PRESETS[key];
  if (!p) return;
  $("fName").value = state.lang === "ru" ? p.nameRu : state.lang === "tm" ? p.nameTm : p.nameEn;
  $("fSubcategory").value = p.subcategory_id;
  $("fCity").value = p.city;
  $("fPriceStart").value = p.priceStart ?? "";
  $("fPriceEnd").value = p.priceEnd ?? "";
  $("fBusinessAd").value = p.businessAd;
  $("fIncludeUnpriced").checked = p.includeUnpriced;
  $("fIncludePhoto").checked = p.includePhoto;
  $("fIgnoreVip").checked = p.ignoreVip;
  state.selectedSubCities = new Set((p.subCityIds || []).map(String));
  state.selectedOpts = {};
  for (const [k, vals] of Object.entries(p.opts || {})) {
    state.selectedOpts[k] = new Set(vals);
  }
  renderSubCities();
  renderDynamicOptions();
  updateUrlPreview();
  toast(t("toastPresetLoaded"));
}

window.openModalWithPreset = (key) => {
  openNewRadarModal();
  applyPreset(key);
};

document.querySelectorAll(".preset-chip").forEach((btn) => {
  btn.addEventListener("click", () => applyPreset(btn.dataset.preset));
});

function collectModalFilters() {
  const opts = {};
  for (const [k, setVals] of Object.entries(state.selectedOpts)) {
    if (setVals && setVals.size > 0) opts[k] = Array.from(setVals);
  }
  const sortVal = $("fSort").value;
  let sort = "";
  let order = "";
  if (sortVal === "price_asc") { sort = "price"; order = "asc"; }
  if (sortVal === "price_desc") { sort = "price"; order = "desc"; }

  return {
    city: $("fCity").value || "all",
    subCityIds: Array.from(state.selectedSubCities),
    opts,
    priceStart: $("fPriceStart").value ? Number($("fPriceStart").value) : null,
    priceEnd: $("fPriceEnd").value ? Number($("fPriceEnd").value) : null,
    businessAd: $("fBusinessAd").value || "",
    publishedDateRange: $("fPublishedRange").value || "",
    includePhoto: $("fIncludePhoto").checked,
    includeUnpriced: $("fIncludeUnpriced").checked,
    ignoreVip: $("fIgnoreVip").checked,
    sort,
    order,
  };
}

let previewTimer = null;
function updateUrlPreview() {
  clearTimeout(previewTimer);
  previewTimer = setTimeout(async () => {
    const subVal = $("fSubcategory").value;
    const payload = {
      subcategory_id: subVal ? Number(subVal) : null,
      filters: collectModalFilters(),
    };
    try {
      const res = await api("/api/preview-url", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      $("urlPreviewText").textContent = res.target_url;
      $("urlPreviewOpen").href = res.target_url;
    } catch {}
  }, 120);
}

function openNewRadarModal() {
  $("modalTitle").textContent = t("modalNewTitle");
  $("modalPresets").classList.remove("hidden");
  $("editRadarId").value = "";
  $("fName").value = "";
  $("fInterval").value = "1800";
  $("fSubcategory").value = "1446384988";
  $("fCity").value = "AG";
  $("subCitySearch").value = "";
  $("fPriceStart").value = "";
  $("fPriceEnd").value = "";
  $("fBusinessAd").value = "";
  $("fPublishedRange").value = "";
  $("fSort").value = "";
  $("fIncludePhoto").checked = false;
  $("fIncludeUnpriced").checked = true;
  $("fIgnoreVip").checked = false;
  state.selectedSubCities = new Set();
  state.selectedOpts = {};
  renderSubCities();
  renderDynamicOptions();
  updateUrlPreview();
  $("radarModal").classList.remove("hidden");
  document.body.style.overflow = "hidden";
}

window.openEditRadar = (id) => {
  const r = state.radars.find((x) => x.id === id);
  if (!r) return;
  const f = r.filters || {};
  $("modalTitle").textContent = t("modalEditTitle", { id: r.id });
  $("modalPresets").classList.add("hidden");
  $("editRadarId").value = String(r.id);
  $("fName").value = r.name || "";
  $("fInterval").value = String(r.interval_seconds || 1800);
  $("fSubcategory").value = r.subcategory_id ? String(r.subcategory_id) : "";
  $("fCity").value = f.city || "all";
  $("subCitySearch").value = "";
  $("fPriceStart").value = f.priceStart ?? "";
  $("fPriceEnd").value = f.priceEnd ?? "";
  $("fBusinessAd").value = f.businessAd ?? "";
  $("fPublishedRange").value = f.publishedDateRange ?? "";
  $("fSort").value = f.sort === "price" && f.order ? `price_${f.order}` : "";
  $("fIncludePhoto").checked = Boolean(f.includePhoto);
  $("fIncludeUnpriced").checked = Boolean(f.includeUnpriced);
  $("fIgnoreVip").checked = Boolean(f.ignoreVip);
  state.selectedSubCities = new Set((f.subCityIds || []).map(String));
  state.selectedOpts = {};
  for (const [k, arr] of Object.entries(f.opts || {})) {
    state.selectedOpts[k] = new Set(arr || []);
  }
  renderSubCities();
  renderDynamicOptions();
  updateUrlPreview();
  $("radarModal").classList.remove("hidden");
  document.body.style.overflow = "hidden";
};

function closeModal() {
  $("radarModal").classList.add("hidden");
  document.body.style.overflow = "";
}

// ---------- Listeners ----------
$("btnNewRadarDesktop").addEventListener("click", openNewRadarModal);
$("btnNewRadarMobile").addEventListener("click", openNewRadarModal);
$("btnCloseModal").addEventListener("click", closeModal);
$("btnCancelModal").addEventListener("click", closeModal);
$("radarModal").addEventListener("click", (e) => {
  if (e.target === $("radarModal")) closeModal();
});

$("fSubcategory").addEventListener("change", () => {
  state.selectedOpts = {};
  renderDynamicOptions();
  updateUrlPreview();
});
$("fCity").addEventListener("change", () => {
  state.selectedSubCities = new Set();
  $("subCitySearch").value = "";
  renderSubCities();
  updateUrlPreview();
});
$("subCitySearch").addEventListener("input", renderSubCities);

["fPriceStart", "fPriceEnd", "fBusinessAd", "fPublishedRange", "fSort", "fIncludePhoto", "fIncludeUnpriced", "fIgnoreVip"].forEach(
  (id) => $(id).addEventListener("change", updateUrlPreview)
);

$("radarForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const btn = $("btnSubmitRadar");
  btn.disabled = true;
  btn.textContent = t("savingScanning");
  const editId = $("editRadarId").value;
  const subVal = $("fSubcategory").value;
  const filters = collectModalFilters();
  try {
    if (editId) {
      await api(`/api/radars/${editId}`, {
        method: "PUT",
        body: JSON.stringify({
          name: $("fName").value.trim(),
          subcategory_id: subVal ? Number(subVal) : null,
          update_subcategory: true,
          filters,
          interval_seconds: Number($("fInterval").value),
        }),
      });
      toast(t("toastUpdated"));
    } else {
      const res = await api("/api/radars", {
        method: "POST",
        body: JSON.stringify({
          name: $("fName").value.trim(),
          subcategory_id: subVal ? Number(subVal) : null,
          filters,
          interval_seconds: Number($("fInterval").value),
          enabled: true,
          scan_immediately: true,
        }),
      });
      const init = res.initial_scan;
      if (init && init.status === "ok") {
        toast(t("toastCreatedArmed", { n: init.items_fetched, total: init.total_count }));
      } else if (init && init.status === "error") {
        toast(t("toastCreatedScanRetry"), "err");
      } else {
        toast(t("toastCreated"));
      }
    }
    closeModal();
    await Promise.all([loadRadars(), loadMatches(), loadSaved(), loadPulse(), loadHealth()]);
  } catch (err) {
    toast(err.message, "err");
  } finally {
    btn.disabled = false;
    btn.textContent = t("saveArmRadar");
  }
});

$("btnScanAll").addEventListener("click", async () => {
  const btn = $("btnScanAll");
  btn.disabled = true;
  btn.classList.add("spinning");
  try {
    const res = await api("/api/radars/scan-all", { method: "POST" });
    toast(t("toastScannedAll", { n: (res.results || []).length }));
    await Promise.all([loadRadars(), loadMatches(), loadSaved(), loadPulse(), loadHealth()]);
  } catch (e) {
    toast(e.message, "err");
  } finally {
    btn.disabled = false;
    btn.classList.remove("spinning");
  }
});

$("feedRadarFilter").addEventListener("change", loadMatches);
$("btnRefreshFeed").addEventListener("click", loadMatches);
$("feedSort").addEventListener("change", () => {
  state.feedSort = $("feedSort").value;
  localStorage.setItem("tmcars_feed_sort", state.feedSort);
  renderFeedView();
});
$("savedSort").addEventListener("change", () => {
  state.savedSort = $("savedSort").value;
  renderSavedView();
});
document.querySelectorAll("#feedViewSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.feedView = btn.dataset.fview;
    localStorage.setItem("tmcars_feed_view", state.feedView);
    renderFeedView();
  });
});
document.querySelectorAll("#feedGroupSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.feedGroup = btn.dataset.fgroup;
    localStorage.setItem("tmcars_feed_group", state.feedGroup);
    renderFeedView();
  });
});
document.querySelectorAll("#savedViewSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.savedView = btn.dataset.sview;
    localStorage.setItem("tmcars_saved_view", state.savedView);
    renderSavedView();
  });
});
$("btnToggleFeedFilters").addEventListener("click", () => {
  $("feedFilterDrawer").classList.toggle("hidden");
});
let _feedFilterTimer = 0;
function scheduleFeedRender() {
  clearTimeout(_feedFilterTimer);
  _feedFilterTimer = setTimeout(() => renderFeedView(), 140);
}
$("feedSearch").addEventListener("input", () => {
  state.feedFilters.q = $("feedSearch").value;
  scheduleFeedRender();
});
$("feedPriceMin").addEventListener("input", () => {
  state.feedFilters.minPrice = $("feedPriceMin").value ? Number($("feedPriceMin").value) : null;
  scheduleFeedRender();
});
$("feedPriceMax").addEventListener("input", () => {
  state.feedFilters.maxPrice = $("feedPriceMax").value ? Number($("feedPriceMax").value) : null;
  scheduleFeedRender();
});
$("btnFeedBudget4055").addEventListener("click", () => {
  const isAlready = state.feedFilters.minPrice === 40000 && state.feedFilters.maxPrice === 55000;
  if (isAlready) {
    state.feedFilters.minPrice = null;
    state.feedFilters.maxPrice = null;
    $("feedPriceMin").value = "";
    $("feedPriceMax").value = "";
  } else {
    state.feedFilters.minPrice = 40000;
    state.feedFilters.maxPrice = 55000;
    $("feedPriceMin").value = "40000";
    $("feedPriceMax").value = "55000";
  }
  renderFeedView();
});
document.querySelectorAll("#feedTypePills .filter-pill").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.feedFilters.ptype = btn.dataset.ptype;
    document.querySelectorAll("#feedTypePills .filter-pill").forEach((b) =>
      b.classList.toggle("active", b.dataset.ptype === state.feedFilters.ptype)
    );
    renderFeedView();
  });
});
document.querySelectorAll("#feedRoomsPills .filter-pill").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.feedFilters.rooms = btn.dataset.rooms;
    document.querySelectorAll("#feedRoomsPills .filter-pill").forEach((b) =>
      b.classList.toggle("active", b.dataset.rooms === state.feedFilters.rooms)
    );
    renderFeedView();
  });
});
[
  ["feedOnlyIdeal", "onlyIdeal"],
  ["feedOnlyOwner", "onlyOwner"],
  ["feedOnlyUrgent", "onlyUrgent"],
  ["feedOnlyPhoto", "onlyPhoto"],
  ["feedOnlyPriced", "onlyPriced"],
  ["feedHideVip", "hideVip"],
  ["feedHideRisks", "hideRisks"],
].forEach(([elId, key]) => {
  $(elId).addEventListener("change", () => {
    state.feedFilters[key] = $(elId).checked;
    renderFeedView();
  });
});
$("btnResetFeedFilters").addEventListener("click", () => {
  state.feedFilters = {
    q: "",
    minPrice: null,
    maxPrice: null,
    ptype: "all",
    rooms: "all",
    onlyIdeal: false,
    onlyOwner: false,
    onlyUrgent: false,
    onlyPhoto: false,
    onlyPriced: false,
    hideVip: false,
    hideRisks: false,
  };
  $("feedSearch").value = "";
  $("feedPriceMin").value = "";
  $("feedPriceMax").value = "";
  ["feedOnlyIdeal", "feedOnlyOwner", "feedOnlyUrgent", "feedOnlyPhoto", "feedOnlyPriced", "feedHideVip", "feedHideRisks"].forEach(
    (id) => ($(id).checked = false)
  );
  document.querySelectorAll("#feedTypePills .filter-pill").forEach((b) =>
    b.classList.toggle("active", b.dataset.ptype === "all")
  );
  document.querySelectorAll("#feedRoomsPills .filter-pill").forEach((b) =>
    b.classList.toggle("active", b.dataset.rooms === "all")
  );
  renderFeedView();
});
$("btnRefreshHealth").addEventListener("click", loadHealth);
$("pulseRadarFilter").addEventListener("change", loadPulse);
$("btnRefreshPulse").addEventListener("click", loadPulse);
document.querySelectorAll("#pulseScopeSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.pulseScope = btn.dataset.pscope;
    localStorage.setItem("tmcars_pulse_scope", state.pulseScope);
    loadPulse();
  });
});
document.querySelectorAll("#pulseSubNav .seg-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    switchPulseView(btn.dataset.pview, false);
  });
});
$("btnClearDistrict").addEventListener("click", () => {
  state.activeDistrict = "";
  loadMatches();
});
document.querySelectorAll("#currencySwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.pulseCurrency = btn.dataset.curr;
    localStorage.setItem("tmcars_pulse_curr", state.pulseCurrency);
    renderPulse();
  });
});
document.querySelectorAll("#districtSortSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.districtSort = btn.dataset.dsort;
    document.querySelectorAll("#districtSortSwitch .lang-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.dsort === state.districtSort);
    });
    renderPulse();
  });
});

document.querySelectorAll("#mapModeSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#mapModeSwitch .lang-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    if (window.AshgabatMap) window.AshgabatMap.setMode(btn.dataset.mmode, getMapRenderOpts());
  });
});
document.querySelectorAll("#mapMetricSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll("#mapMetricSwitch .lang-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    if (window.AshgabatMap) window.AshgabatMap.setMetric(btn.dataset.mmetric, getMapRenderOpts());
  });
});
$("btnMapZoomIn").addEventListener("click", () => window.AshgabatMap?.zoomBy(0.45, getMapRenderOpts()));
$("btnMapZoomOut").addEventListener("click", () => window.AshgabatMap?.zoomBy(-0.45, getMapRenderOpts()));
$("btnMapReset").addEventListener("click", () => window.AshgabatMap?.resetView(getMapRenderOpts()));
document.querySelectorAll("#mapCameraPresets .map-cam-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    window.AshgabatMap?.focusPreset(btn.dataset.cam, getMapRenderOpts());
  });
});

async function saveAllSettings() {
  try {
    await api("/api/settings", {
      method: "PUT",
      body: JSON.stringify({
        telegram_enabled: $("setTelegramEnabled").checked,
        telegram_bot_token: $("setTelegramToken").value.trim(),
        telegram_chat_id: $("setTelegramChatId").value.trim(),
        alert_mode: $("setAlertMode").value || "sniper",
        alert_min_score: Number($("setAlertMinScore").value || 70),
        alert_priority_district: $("setAlertPriorityDistrict").value.trim(),
        alert_max_per_scan: Number($("setAlertMaxPerScan")?.value || 2),
        ideal_rooms: $("setIdealRooms")?.value || "3",
        ideal_min_usd: Number($("setIdealMinUsd")?.value || 45000),
        ideal_max_usd: Number($("setIdealMaxUsd")?.value || 55000),
        ideal_areas: $("setIdealAreas")?.value.trim() || "30 mkr,center,mir",
        alert_bundle_multi: $("setAlertBundleMulti").checked,
        alert_skip_vip: $("setAlertSkipVip").checked,
        alert_skip_risks: $("setAlertSkipRisks").checked,
        dnd_enabled: $("setDndEnabled").checked,
        dnd_start: $("setDndStart").value,
        dnd_end: $("setDndEnd").value,
        timezone: $("setTimezone").value,
        health_alert_threshold: Number($("setHealthThreshold").value || 5),
        usd_to_tmt_rate: Number($("setUsdRate").value || 19.5),
        display_currency: $("setDisplayCurrency").value || "USD",
      }),
    });
    toast(t("toastSettingsSaved"));
    await Promise.all([loadHealth(), loadPulse()]);
  } catch (e) {
    toast(e.message, "err");
  }
}

$("setTelegramEnabled").addEventListener("change", saveAllSettings);
$("btnSaveAlertRules").addEventListener("click", saveAllSettings);
$("btnSaveSettings").addEventListener("click", saveAllSettings);
$("btnSaveDnd").addEventListener("click", saveAllSettings);

$("btnTestTelegram").addEventListener("click", async () => {
  try {
    await api("/api/settings/test-telegram", {
      method: "POST",
      body: JSON.stringify({
        telegram_bot_token: $("setTelegramToken").value.trim(),
        telegram_chat_id: $("setTelegramChatId").value.trim(),
      }),
    });
    toast(t("toastTestSent"));
  } catch (e) {
    toast(e.message, "err");
  }
});

$("btnRegisterWebhook").addEventListener("click", async () => {
  try {
    await saveAllSettings();
    await api("/api/settings/register-webhook", {
      method: "POST",
      body: JSON.stringify({
        base_url: window.location.origin,
        telegram_bot_token: $("setTelegramToken").value.trim(),
      }),
    });
    toast(t("toastWebhookOk"));
  } catch (e) {
    toast(e.message, "err");
  }
});

$("btnFlushDigest").addEventListener("click", async () => {
  try {
    const res = await api("/api/settings/flush-digest", { method: "POST" });
    toast(res.sent_events ? t("toastDigestSent", { n: res.sent_events }) : t("toastNoQueued"));
    await loadHealth();
  } catch (e) {
    toast(e.message, "err");
  }
});

// =========================================================================
// PRO ANALYTICS: Price History Charts, Fair Value AVM, Duplicates, ROI & Pipeline
// =========================================================================

function formatPipelineLabel(stage) {
  const map = {
    watching: t("pipeWatching"),
    called: t("pipeCalled"),
    visited: t("pipeVisited"),
    negotiating: t("pipeNegotiating"),
    rejected: t("pipeRejected"),
  };
  return map[stage] || map.watching;
}

function buildTrendSvg(points, valueKey, formatVal, accentColor = "#10b981", height = 96) {
  const valid = (points || []).filter((pt) => pt && pt[valueKey] !== null && pt[valueKey] !== undefined);
  if (!valid.length) {
    return `<div class="muted small" style="padding:18px 0;text-align:center">${t("noPulseData")}</div>`;
  }
  const w = 340;
  const h = height;
  const padX = 14;
  const padY = 14;
  const vals = valid.map((p) => Number(p[valueKey]));
  const minV = Math.min(...vals);
  const maxV = Math.max(...vals);
  const span = maxV - minV || Math.max(1, maxV * 0.08);
  const lo = minV - span * 0.15;
  const hi = maxV + span * 0.15;

  const coords = valid.map((pt, idx) => {
    const x =
      valid.length === 1
        ? w / 2
        : padX + (idx / (valid.length - 1)) * (w - padX * 2);
    const y = h - padY - ((Number(pt[valueKey]) - lo) / (hi - lo || 1)) * (h - padY * 2);
    return { x: +x.toFixed(1), y: +y.toFixed(1), val: Number(pt[valueKey]), date: pt.snapshot_date || "" };
  });

  const linePts = coords.map((c) => `${c.x},${c.y}`).join(" ");
  const areaPts =
    coords.length >= 2
      ? `${coords[0].x},${h - padY} ${linePts} ${coords[coords.length - 1].x},${h - padY}`
      : "";
  const latest = coords[coords.length - 1];
  const first = coords[0];
  const chgPct =
    coords.length >= 2 && first.val > 0
      ? +(((latest.val - first.val) / first.val) * 100).toFixed(1)
      : null;

  return `
    <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:${h}px;display:block;overflow:visible">
      <line x1="${padX}" y1="${padY}" x2="${w - padX}" y2="${padY}" stroke="rgba(148,163,184,0.12)" stroke-dasharray="3 3" />
      <line x1="${padX}" y1="${h - padY}" x2="${w - padX}" y2="${h - padY}" stroke="rgba(148,163,184,0.16)" />
      ${areaPts ? `<polygon points="${areaPts}" fill="${accentColor}" fill-opacity="0.12" />` : ""}
      ${coords.length >= 2 ? `<polyline points="${linePts}" fill="none" stroke="${accentColor}" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round" />` : ""}
      ${coords.map((c, idx) => `<circle cx="${c.x}" cy="${c.y}" r="${idx === coords.length - 1 ? 4.2 : 2.6}" fill="${idx === coords.length - 1 ? accentColor : "#94a3b8"}" />`).join("")}
      <text x="${padX}" y="11" fill="#94a3b8" font-size="9.5">${esc(formatVal(maxV))}</text>
      <text x="${w - padX}" y="11" text-anchor="end" fill="${accentColor}" font-size="10" font-weight="700">${esc(formatVal(latest.val))}${chgPct !== null ? ` (${chgPct > 0 ? "+" : ""}${chgPct}%)` : ""}</text>
      <text x="${padX}" y="${h - 2}" fill="#64748b" font-size="9">${esc(first.date)}</text>
      <text x="${w - padX}" y="${h - 2}" text-anchor="end" fill="#64748b" font-size="9">${esc(latest.date)}</text>
    </svg>`;
}

function populateHistorySelector(pulse) {
  const sel = $("historyDistrictSelect");
  if (!sel || !pulse) return;
  const curVal = state.historyTarget || "__CITY__";
  const dists = [...(pulse.districts || [])].sort((a, b) => (b.count || 0) - (a.count || 0));
  const zones = ["Center", "East", "South", "West", "North"];
  const opts = [
    `<option value="__CITY__">${esc(t("histCityAll"))}</option>`,
    ...zones.map((z) => `<option value="__ZONE__:${z}">🧭 ${esc(z)}</option>`),
    ...dists.map((d) => `<option value="${esc(d.district)}">📍 ${esc(d.district)} (${d.count})</option>`),
  ];
  sel.innerHTML = opts.join("");
  sel.value = curVal;
  if (sel.value !== curVal) sel.value = "__CITY__";

  const cs = pulse.census_status;
  const freshEl = $("censusFreshnessSub");
  if (cs && freshEl) {
    freshEl.textContent =
      state.lang === "ru"
        ? `Срезов в истории: ${cs.history_days} дн. · Обновлено сегодня: ${cs.districts_updated_today}/${cs.districts_total} районов`
        : state.lang === "tm"
        ? `Taryh çuňlugy: ${cs.history_days} gün · Şu gün täzelendi: ${cs.districts_updated_today}/${cs.districts_total} etrap`
        : `History depth: ${cs.history_days} day(s) · Refreshed today: ${cs.districts_updated_today}/${cs.districts_total} districts`;
  }
}

function syncHistoryRangeButtons() {
  const days = Number(state.historyDays || 30);
  document.querySelectorAll("#historyRangeSwitch .lang-btn, #briefingHistoryRangeSwitch .lang-btn").forEach((b) => {
    b.classList.toggle("active", Number(b.dataset.hdays) === days);
  });
}

async function getMarketHistoryForDays(days) {
  const d = Number(days || 30);
  if (state.marketHistoryByDays[d]) return state.marketHistoryByDays[d];
  const res = await api(`/api/market-history?days=${d}`);
  state.marketHistoryByDays[d] = res;
  if (d === Number(state.historyDays || 30)) state.marketHistory = res;
  return res;
}

function renderMonthlyCohortsStrip(el, cohorts) {
  if (!el) return;
  const list = Array.isArray(cohorts) ? cohorts : [];
  if (list.length < 2) {
    el.classList.add("hidden");
    el.innerHTML = "";
    return;
  }
  el.classList.remove("hidden");
  el.innerHTML = `
    <span class="muted" style="font-weight:600">${t("cohortsLabel")}</span>
    ${list
      .map(
        (c) =>
          `<span class="cohort-pill">${esc(c.month)}: <strong>$${fmtNum(c.median_usd)}</strong> <span class="muted">(${c.count})</span></span>`
      )
      .join("")}`;
}

function _trendPillHtml(trend, chgPct) {
  const cls = trend === "cooling" ? "trend-cooling" : trend === "heating" ? "trend-heating" : "trend-stable";
  const arrow = trend === "cooling" ? "↘" : trend === "heating" ? "↗" : "→";
  const pctStr =
    chgPct !== null && chgPct !== undefined
      ? ` ${chgPct > 0 ? "+" : ""}${chgPct}%`
      : state.lang === "ru"
      ? " Стаб."
      : state.lang === "tm"
      ? " Durn."
      : " Stable";
  return `<span class="trend-pill ${cls}">${arrow}${pctStr}</span>`;
}

async function renderBriefingMarketTrend() {
  const chartBox = $("briefingHistoryChart");
  const zonesBox = $("briefingZoneTrends");
  const cohortsBox = $("briefingMonthlyCohorts");
  const subEl = $("briefingHistorySub");
  if (!chartBox) return;
  syncHistoryRangeButtons();
  const days = Number(state.historyDays || 30);
  try {
    const mh = await getMarketHistoryForDays(days);
    const cityPts = mh.city || [];
    const rate = state.pulse?.summary?.usd_to_tmt_rate || 19.5;
    const fmtVal = (v) => fmtCurr(Math.round(v), Math.round(v * rate));
    chartBox.innerHTML = buildTrendSvg(cityPts, "median_usd", fmtVal, "#10b981", 92);

    if (subEl) {
      const cs = mh.census_status || {};
      subEl.textContent = `${t("mktHistSub")} (${t("historyWindowNote", { d: days, n: cityPts.length })}${cs.first_date ? ` · ${cs.first_date}` : ""})`;
    }

    if (zonesBox) {
      const tiles = [];
      const mkr30 = (mh.priority_districts || []).find((d) => String(d.district || "").toLowerCase() === "30 mkr");
      if (mkr30 && mkr30.latest_median_usd) {
        tiles.push(`
          <div class="zone-trend-tile" onclick="openHistoryTarget('30 mkr')">
            <div class="zone-trend-name"><span>⭐ 30 mkr</span>${_trendPillHtml(mkr30.trend, mkr30.change_pct)}</div>
            <div class="zone-trend-price">${fmtVal(mkr30.latest_median_usd)}</div>
            <div class="zone-trend-sub">${mkr30.latest_ppm2_usd ? `$${fmtNum(Math.round(mkr30.latest_ppm2_usd))}/m²` : ""}${mkr30.budget_40_55_pct != null ? ` · 🎯 ${mkr30.budget_40_55_pct}%` : ""}</div>
          </div>`);
      }
      for (const z of mh.zone_summaries || []) {
        if (!z.latest_median_usd) continue;
        tiles.push(`
          <div class="zone-trend-tile" onclick="openHistoryTarget('__ZONE__:${escJsAttr(z.zone)}')">
            <div class="zone-trend-name"><span>🧭 ${esc(z.zone)}</span>${_trendPillHtml(z.trend, z.change_pct)}</div>
            <div class="zone-trend-price">${fmtVal(z.latest_median_usd)}</div>
            <div class="zone-trend-sub">${z.latest_ppm2_usd ? `$${fmtNum(Math.round(z.latest_ppm2_usd))}/m²` : ""} · ${t("adsCount", { n: z.latest_supply || 0 })}</div>
          </div>`);
      }
      zonesBox.innerHTML = tiles.join("");
    }
    renderMonthlyCohortsStrip(cohortsBox, mh.monthly_cohorts);
  } catch (e) {
    chartBox.innerHTML = `<div class="muted small">${esc(e.message)}</div>`;
  }
}

window.openHistoryTarget = function (target) {
  state.historyTarget = target;
  setPulseSubView("analytics");
  const sel = $("historyDistrictSelect");
  if (sel) sel.value = target;
  renderMarketHistoryView();
  $("pulseHistoryCard")?.scrollIntoView({ behavior: "smooth", block: "start" });
};

function renderSamePhotoConflicts(p) {
  const box = $("pulsePhotoConflicts");
  const btn = $("btnScanPhotoHashes");
  if (!box) return;
  const conflicts = (p && p.same_photo_conflicts) || [];
  const unhashed = Number((p && p.summary && p.summary.unhashed_photos_count) || 0);
  if (btn) {
    btn.textContent = unhashed > 0 ? `${t("btnScanPhotos")} (${unhashed})` : t("btnScanPhotos");
  }
  if (!conflicts.length) {
    box.innerHTML = `<p class="muted small" style="margin:6px 0">${t("noPhotoConflictsYet")}</p>`;
    return;
  }
  const rate = (p && p.summary && p.summary.usd_to_tmt_rate) || 19.5;
  box.innerHTML = conflicts
    .map((c) => {
      const minStr = c.min_usd ? fmtCurr(c.min_usd, c.min_usd * rate) : "—";
      const maxStr = c.max_usd ? fmtCurr(c.max_usd, c.max_usd * rate) : "—";
      const savStr = c.savings_usd ? fmtNum(c.savings_usd) : "0";
      const peersHtml = (c.peers || [])
        .map(
          (pr, idx) => `
          <div class="dup-peer-row">
            <div>
              <strong style="color:${idx === 0 ? "#34d399" : "var(--text)"}">${pr.usd ? `$${fmtNum(pr.usd)}` : "—"}</strong>
              ${pr.is_owner ? " 👤" : ""}${pr.is_vip ? " ⭐" : ""}
              <span class="muted">${esc((pr.title || "").slice(0, 38))}</span>
            </div>
            <a class="btn btn-secondary btn-xs" href="${esc(pr.full_url)}" target="_blank" rel="noopener noreferrer">↗</a>
          </div>`
        )
        .join("");
      return `
        <div class="photo-conflict-card">
          <div class="photo-conflict-head">
            ${c.image_url ? `<img src="${esc(c.image_url)}" alt="" class="photo-conflict-thumb" loading="lazy" />` : ""}
            <div style="min-width:0;flex:1">
              <div class="photo-conflict-prices">
                <span style="color:#34d399">${minStr}</span>
                <span class="muted">vs</span>
                <span style="color:#fb7185">${maxStr}</span>
                <span class="pill pill-green">${t("samePhotoSave", { s: savStr })}${c.spread_pct ? ` (−${c.spread_pct}%)` : ""}</span>
              </div>
              <div class="muted small" style="margin-top:2px">
                📍 ${esc(c.district || "Ashgabat")} · 📸 ${c.cluster_size}x
              </div>
            </div>
          </div>
          <div class="photo-conflict-peers">${peersHtml}</div>
        </div>`;
    })
    .join("");
}

async function renderMarketHistoryView() {
  const box = $("historyTrendChart");
  const meta = $("historyTrendMeta");
  const cohortsBox = $("historyMonthlyCohorts");
  if (!box) return;
  syncHistoryRangeButtons();
  const target = state.historyTarget || "__CITY__";
  const metric = state.historyMetric || "median_usd";
  const days = Number(state.historyDays || 30);

  const formatMetric = (v) => {
    if (metric === "median_usd") return `$${fmtNum(Math.round(v))}`;
    if (metric === "median_ppm2_usd") return `$${fmtNum(Math.round(v))}/m²`;
    if (metric === "budget_40_55_pct") return `${Number(v).toFixed(1)}%`;
    return `${fmtNum(Math.round(v))}`;
  };

  try {
    let points = [];
    let summary = null;
    let cohorts = [];
    if (target === "__CITY__" || target.startsWith("__ZONE__:")) {
      const mh = await getMarketHistoryForDays(days);
      cohorts = mh.monthly_cohorts || [];
      if (target === "__CITY__") {
        points = mh.city || [];
        summary = mh.city_summary || null;
      } else {
        const z = target.split(":")[1];
        points = (mh.zones || {})[z] || [];
        summary = (mh.zone_summaries || []).find((x) => x.zone === z) || null;
      }
    } else {
      const ck = `${target.toLowerCase()}:${days}`;
      let res = state.districtHistoryCache.get(ck);
      if (!res) {
        res = await api(`/api/districts/${encodeURIComponent(target)}/history?days=${days}`);
        state.districtHistoryCache.set(ck, res);
      }
      points = res.points || [];
      summary = res.summary || null;
      cohorts = res.monthly_cohorts || [];
    }

    const accent =
      metric === "budget_40_55_pct"
        ? "#10b981"
        : metric === "total_on_tmcars"
        ? "#38bdf8"
        : "#f59e0b";
    box.innerHTML = buildTrendSvg(points, metric, formatMetric, accent, 108);
    renderMonthlyCohortsStrip(cohortsBox, cohorts);

    if (meta) {
      const chips = [];
      chips.push(`<span>📅 ${t("historyWindowNote", { d: days, n: points.length })}</span>`);
      if (summary) {
        const chg = summary.price_change_pct !== undefined ? summary.price_change_pct : summary.change_pct;
        if (summary.trend) {
          chips.push(_trendPillHtml(summary.trend, chg));
        }
        if (summary.rent_yield && summary.rent_yield.gross_yield_pct) {
          const rentLbl = state.lang === "ru" ? "Аренда" : state.lang === "tm" ? "Kireýine" : "Est. Rent";
          chips.push(
            `<span>🏠 ${rentLbl}: ~$${summary.rent_yield.est_rent_usd_mo}/mo · <b>${summary.rent_yield.gross_yield_pct}%/yr</b> (${summary.rent_yield.payback_years}y)</span>`
          );
        }
      }
      meta.innerHTML = chips.join(" ");
    }
  } catch (e) {
    box.innerHTML = `<div class="muted small">${esc(e.message)}</div>`;
  }
}

window.loadDistrictInspectorHistory = async function (districtName, daysOverride) {
  const slot = $("mapInspHistorySlot");
  if (!slot || !districtName) return;
  if (daysOverride) state.inspHistoryDays = Number(daysOverride);
  const days = Number(state.inspHistoryDays || state.historyDays || 30);
  const ck = `${districtName.toLowerCase()}:${days}`;
  const cached = state.districtHistoryCache.get(ck);
  if (!cached) {
    slot.innerHTML = `<div class="muted small">${state.lang === "ru" ? "Загрузка истории…" : state.lang === "tm" ? "Taryh ýüklenýär…" : "Loading history…"}</div>`;
  }
  try {
    const res = cached || (await api(`/api/districts/${encodeURIComponent(districtName)}/history?days=${days}`));
    if (!cached) state.districtHistoryCache.set(ck, res);
    const pts = res.points || [];
    const s = res.summary || {};
    const svg = buildTrendSvg(pts, "median_usd", (v) => `$${fmtNum(Math.round(v))}`, "#10b981", 68);
    const rent2Lbl = state.lang === "ru" ? "Оценка аренды (2к)" : state.lang === "tm" ? "Kireýine çaklama (2ot)" : "Est. 2r Rent";
    const yrsLbl = state.lang === "ru" ? "лет" : state.lang === "tm" ? "ýyl" : "yrs";
    const trendHdr = state.lang === "ru" ? "Динамика медианы цены" : state.lang === "tm" ? "Ortaça baha dinamikasy" : "Median Price Trend";
    const yieldHtml =
      s.rent_yield && s.rent_yield.gross_yield_pct
        ? `<div class="small muted" style="margin-top:4px">💹 ${rent2Lbl}: <b>~$${s.rent_yield.est_rent_usd_mo}/mo</b> · <b style="color:#34d399">${s.rent_yield.gross_yield_pct}%/yr</b> (${s.rent_yield.payback_years} ${yrsLbl})</div>`
        : "";
    const dAttr = escJsAttr(districtName);
    slot.innerHTML = `
      <div class="insp-hist-head">
        <div class="small" style="font-weight:700;color:var(--text)">📈 ${trendHdr} (${pts.length})</div>
        <div class="insp-range-switch">
          <button type="button" class="insp-range-btn ${days === 30 ? "active" : ""}" onclick="loadDistrictInspectorHistory('${dAttr}', 30)">${t("range1M")}</button>
          <button type="button" class="insp-range-btn ${days === 90 ? "active" : ""}" onclick="loadDistrictInspectorHistory('${dAttr}', 90)">${t("range3M")}</button>
          <button type="button" class="insp-range-btn ${days === 365 ? "active" : ""}" onclick="loadDistrictInspectorHistory('${dAttr}', 365)">${t("range1Y")}</button>
        </div>
      </div>
      ${svg}
      ${yieldHtml}
    `;
  } catch {
    slot.innerHTML = "";
  }
};

function buildListingDecoderHtml(m) {
  const intel = m.listing_intel;
  const ideal = m.ideal_match;
  if (!intel) return "";
  const lang = state.lang;
  const labelMap = {
    bldg_elitka: { en: "✨ Elitka Tower", ru: "✨ Элитка", tm: "✨ Elitka jaý" },
    bldg_stalinka_high: { en: "🏛️ High Ceilings (Stalinka)", ru: "🏛️ Высокие потолки (Сталинка)", tm: "🏛️ Beýik potolok" },
    bldg_howdan_layout: { en: "📐 Howdan Roomy Layout", ru: "📐 Гаудан планировка (просторная)", tm: "📐 Howdan planirowka (giň)" },
    bldg_bulgarian: { en: "🏢 Bulgarian Project", ru: "🏢 Болгарский проект", tm: "🏢 Bolgar proýekti" },
    bldg_brick: { en: "🧱 Brick Building (Warm/Quiet)", ru: "🧱 Кирпичный дом (тёплый)", tm: "🧱 Kerpiç jaý (ýyly)" },
    bldg_panel: { en: "🏢 Soviet Panel Building", ru: "🏢 Панельный дом", tm: "🏢 Panel jaý" },
    layout_separate: { en: "✨ Separate Rooms (Best)", ru: "✨ Комнаты раздельные", tm: "✨ Aýratyn otaglar (gowy)" },
    layout_walkthrough: { en: "⚠️ Walkthrough Rooms", ru: "⚠️ Смежные комнаты", tm: "⚠️ Geçelgeli otaglar" },
    floor_middle: {
      en: `🏢 Middle Floor${intel.floor ? ` (${intel.floor}${intel.total_floors ? `/${intel.total_floors}` : ""})` : ""}`,
      ru: `🏢 Средний этаж${intel.floor ? ` (${intel.floor}${intel.total_floors ? `/${intel.total_floors}` : ""})` : ""}`,
      tm: `🏢 Orta gat${intel.floor ? ` (${intel.floor}${intel.total_floors ? `/${intel.total_floors}` : ""})` : ""}`,
    },
    floor_top: {
      en: `⚠️ Top Floor${intel.floor ? ` (${intel.floor}/${intel.total_floors || intel.floor})` : ""} — Check roof/heat`,
      ru: `⚠️ Последний этаж${intel.floor ? ` (${intel.floor}/${intel.total_floors || intel.floor})` : ""} — проверьте крышу`,
      tm: `⚠️ Iň ýokarky gat${intel.floor ? ` (${intel.floor}/${intel.total_floors || intel.floor})` : ""} — üçek/yssy barlaň`,
    },
    floor_first: {
      en: "⚠️ 1st Floor — Check dampness/pipes",
      ru: "⚠️ 1-й этаж — проверьте подвал/сырость",
      tm: "⚠️ 1-nji gat — çyglylygy/turbalary barlaň",
    },
    floor_first_perks: {
      en: "🌿 1st Floor + Yard / Basement",
      ru: "🌿 1-й этаж + подвал / двор",
      tm: "🌿 1-nji gat + padwal / howly",
    },
    furnished: { en: "🛋️ Furniture & Tech Stay (~+$3k)", ru: "🛋️ Мебель и техника остаются (~+$3k)", tm: "🛋️ Mebel we tehnika galýar (~+$3k)" },
    clean_propiska: { en: "✅ Clean Propiska (0 registered)", ru: "✅ Прописка пустая (чистая)", tm: "✅ Propiska boş (arassa)" },
    negotiable: { en: "🤝 Seller Open to Bargaining", ru: "🤝 Торг / скидка уместны", tm: "🤝 Oňuşyk / skidka bar" },
    corner_unit: { en: "⚠️ Corner Flat (Check insulation)", ru: "⚠️ Угловая (проверьте стены)", tm: "⚠️ Burçdaky kwartira" },
  };
  const pillFor = (code, isWarn) => {
    if (code.startsWith("converted_")) {
      const pts = code.split("_");
      const txt =
        lang === "ru"
          ? `⚠️ Переделана ${pts[1]}→${pts[3]} (не полная ${pts[3]}к!)`
          : lang === "tm"
          ? `⚠️ ${pts[1]} otagdan ${pts[3]} edilen (asyl ${pts[3]}ot däl!)`
          : `⚠️ Converted ${pts[1]}→${pts[3]} (Not true ${pts[3]}r!)`;
      return `<span class="pro-pill pro-pill-warn">${esc(txt)}</span>`;
    }
    const entry = labelMap[code];
    if (!entry) return "";
    return `<span class="pro-pill ${isWarn ? "pro-pill-warn" : "pro-pill-good"}">${esc(entry[lang] || entry.en)}</span>`;
  };
  const pills = [
    ...(intel.signals_good || []).map((c) => pillFor(c, false)),
    ...(intel.signals_warn || []).map((c) => pillFor(c, true)),
  ].filter(Boolean);
  if (!pills.length && (!ideal || ideal.tier === "other")) return "";

  const fitTag =
    ideal && ideal.tier === "perfect"
      ? `<span class="pro-pill pro-pill-ideal">${t("idealPerfectPill")} (${ideal.fit_score}%)</span>`
      : ideal && ideal.tier === "near"
      ? `<span class="pro-pill trend-stable">${t("idealNearPill")} (${ideal.fit_score}%)</span>`
      : "";

  return `
    <div class="decoder-box">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">
        <span class="pro-mini-label" style="margin:0">${t("decoderTitle")}</span>
        ${fitTag}
      </div>
      ${pills.length ? `<div class="decoder-pills">${pills.join("")}</div>` : ""}
    </div>`;
}

function buildProExpandHtml(m, isSaved) {
  const parts = [];
  const fv = m.fair_value;
  const neg = m.negotiation;
  const ec = m.economics;
  const dup = m.duplicate_cluster;

  // 0. 🧠 Zero-Cost Smart Listing Decoder (plain-language translation of TmCars slang & layout)
  const decoderHtml = buildListingDecoderHtml(m);
  if (decoderHtml) parts.push(decoderHtml);

  // 1. Fair Value AVM + Negotiation Power + Turnkey ROI Mini-Grid
  const cards = [];
  if (fv) {
    const sign = fv.diff_pct > 0 ? "+" : "";
    const color = fv.diff_pct <= -5 ? "#34d399" : fv.diff_pct >= 10 ? "#fb7185" : "#e2e8f0";
    const diffUsdStr =
      fv.diff_usd < 0
        ? (state.lang === "ru" ? `Выгода ~$${fmtNum(Math.abs(fv.diff_usd))}` : state.lang === "tm" ? `Arzan ~$${fmtNum(Math.abs(fv.diff_usd))}` : `Save ~$${fmtNum(Math.abs(fv.diff_usd))}`)
        : fv.diff_usd > 0
        ? (state.lang === "ru" ? `Выше рынка +$${fmtNum(fv.diff_usd)}` : state.lang === "tm" ? `Bazardan ýokary +$${fmtNum(fv.diff_usd)}` : `+$${fmtNum(fv.diff_usd)} above fair`)
        : (state.lang === "ru" ? "По рынку" : state.lang === "tm" ? "Bazar bahasy" : "At fair value");
    cards.push(`
      <div class="pro-mini-card">
        <div class="pro-mini-label">💎 ${t("fairValueLbl")}</div>
        <div class="pro-mini-val" style="color:${color}">$${fmtNum(fv.fair_usd)} (${sign}${fv.diff_pct}%)</div>
        <div class="pro-mini-sub">${esc(diffUsdStr)} · ${esc(fv.basis)}</div>
      </div>`);
  }

  if (neg) {
    const lvlColor = neg.level === "high" ? "#fbbf24" : neg.level === "medium" ? "#38bdf8" : "#94a3b8";
    const offerStr =
      neg.target_offer_low_usd && neg.target_offer_high_usd
        ? `$${fmtNum(neg.target_offer_low_usd)} – $${fmtNum(neg.target_offer_high_usd)}`
        : `−${neg.discount_min_pct}%..−${neg.discount_max_pct}%`;
    cards.push(`
      <div class="pro-mini-card">
        <div class="pro-mini-label">🤝 ${t("negotiationLbl")}</div>
        <div class="pro-mini-val" style="color:${lvlColor}">−${neg.discount_min_pct}%..−${neg.discount_max_pct}% (${neg.score}/95)</div>
        <div class="pro-mini-sub">${state.lang === "ru" ? "Цель торга" : state.lang === "tm" ? "Söwda maksady" : "Target offer"}: ${offerStr}</div>
      </div>`);
  }

  if (ec) {
    const usd = getNormalizedUsdPrice(m) || 0;
    const activeTier = state.roiTierOverrides[m.match_id] || ec.renovation_tier || "unknown";
    const rateMap = { euro: 0, unknown: 40, cosmetic: 65, karobka: 185 };
    const perM2 = rateMap[activeTier] !== undefined ? rateMap[activeTier] : 40;
    const repairEst = Math.round((ec.area_used_m2 * perM2) / 500) * 500;
    const allIn = usd + repairEst + (ec.docs_est_usd || 600);
    const yieldPct = ec.est_rent_usd_mo && allIn > 0 ? +(((ec.est_rent_usd_mo * 12) / allIn) * 100).toFixed(1) : null;
    const payback = ec.est_rent_usd_mo && allIn > 0 ? +(allIn / (ec.est_rent_usd_mo * 12)).toFixed(1) : null;
    cards.push(`
      <div class="pro-mini-card">
        <div class="pro-mini-label">🧮 ${t("turnkeyLbl")}</div>
        <div class="pro-mini-val">$${fmtNum(allIn)} <span class="muted small">(+$${fmtNum(repairEst)})</span></div>
        <div class="pro-mini-sub">${yieldPct ? `🏠 ~$${ec.est_rent_usd_mo}/mo · <b style="color:#34d399">${yieldPct}%</b> (${payback}y)` : `${ec.area_used_m2}m²`}</div>
        <div class="roi-tier-btns">
          <button type="button" class="roi-tier-btn ${activeTier === "euro" ? "active" : ""}" onclick="setRoiTierOverride(${m.match_id}, 'euro')">${t("roiAsIs")}</button>
          <button type="button" class="roi-tier-btn ${activeTier === "cosmetic" || activeTier === "unknown" ? "active" : ""}" onclick="setRoiTierOverride(${m.match_id}, 'cosmetic')">${t("roiCosmetic")}</button>
          <button type="button" class="roi-tier-btn ${activeTier === "karobka" ? "active" : ""}" onclick="setRoiTierOverride(${m.match_id}, 'karobka')">${t("roiFull")}</button>
        </div>
      </div>`);
  }

  if (cards.length) {
    parts.push(`<div class="pro-panel-grid">${cards.join("")}</div>`);
  }

  // 1b. ✨ Gemini AI On-Demand Tools (Deal Audit, Photo Truth-Check, Negotiation Script)
  parts.push(buildAiListingSectionHtml(m));

  // 2. Duplicate / Makler & Same-Photo Cluster Inspector
  if (dup && dup.cluster_size >= 2 && (dup.peers || []).length >= 2) {
    const sav = dup.savings_vs_highest_usd > 0 ? ` · ${state.lang === "ru" ? "Разница" : state.lang === "tm" ? "Tapawut" : "Spread"}: $${fmtNum(dup.savings_vs_highest_usd)}` : "";
    const isPhoto = Boolean(dup.same_photo);
    const boxTitle = dup.same_photo_diff_price
      ? t("samePhotoDiffTitle")
      : isPhoto
      ? t("samePhotoBadge")
      : `👥 ${t("dupClusterLbl")}`;
    parts.push(`
      <div class="dup-cluster-box ${isPhoto ? "same-photo" : ""}">
        <div class="pro-mini-label" style="color:${isPhoto ? "#fb7185" : "#c4b5fd"}">${boxTitle} (${dup.cluster_size}${sav})</div>
        ${dup.peers
          .map(
            (pr, idx) => `
          <div class="dup-peer-row">
            <div>
              <strong style="color:${idx === 0 && dup.savings_vs_highest_usd > 0 ? "#34d399" : "var(--text)"}">${pr.usd ? `$${fmtNum(pr.usd)}` : "—"}</strong>
              ${pr.is_owner ? " 👤" : ""}${pr.is_vip ? " ⭐" : ""}
              ${pr.district ? `<span class="muted">· ${esc(pr.district)}</span>` : ""}
              <span class="muted">${esc(pr.title.slice(0, 38))}</span>
            </div>
            <a class="btn btn-secondary btn-xs" href="${esc(pr.full_url)}" target="_blank" rel="noopener noreferrer">↗</a>
          </div>`
          )
          .join("")}
      </div>`);
  }

  // 3. Deal Pipeline Stage + 6-Point Viewing Checklist (shown when Saved)
  if (isSaved) {
    const cl = m.inspection_checklist || {};
    const done = Object.values(cl).filter(Boolean).length;
    const checks = [
      ["docs", t("chkDocs")],
      ["structure", t("chkStructure")],
      ["utilities", t("chkUtilities")],
      ["building", t("chkBuilding")],
      ["yard", t("chkYard")],
      ["debt", t("chkDebt")],
    ];
    const curStage = m.pipeline_status || "watching";
    const curScore = m.inspection_score || "";
    parts.push(`
      <div class="pipeline-box">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
          <strong style="font-size:0.78rem">${t("inspectTitle")} (${done}/6)</strong>
          <div style="display:flex;gap:6px;align-items:center">
            <select class="input input-compact" style="width:auto;padding:4px 8px;font-size:0.76rem" onchange="setMatchPipeline(${m.match_id}, this.value)">
              <option value="watching" ${curStage === "watching" ? "selected" : ""}>${t("pipeWatching")}</option>
              <option value="called" ${curStage === "called" ? "selected" : ""}>${t("pipeCalled")}</option>
              <option value="visited" ${curStage === "visited" ? "selected" : ""}>${t("pipeVisited")}</option>
              <option value="negotiating" ${curStage === "negotiating" ? "selected" : ""}>${t("pipeNegotiating")}</option>
              <option value="rejected" ${curStage === "rejected" ? "selected" : ""}>${t("pipeRejected")}</option>
            </select>
            <select class="input input-compact" style="width:auto;padding:4px 8px;font-size:0.76rem" onchange="setInspectionScore(${m.match_id}, this.value)">
              <option value="">⭐ —/10</option>
              ${[10, 9, 8, 7, 6, 5, 4, 3, 2, 1].map((n) => `<option value="${n}" ${Number(curScore) === n ? "selected" : ""}>⭐ ${n}/10</option>`).join("")}
            </select>
          </div>
        </div>
        <div class="checklist-grid">
          ${checks
            .map(
              ([k, lbl]) => `
            <label class="checklist-item">
              <input type="checkbox" ${cl[k] ? "checked" : ""} onchange="toggleInspectionItem(${m.match_id}, '${k}', this.checked)" />
              <span>${esc(lbl)}</span>
            </label>`
            )
            .join("")}
        </div>
      </div>`);
  }

  return parts.join("");
}

window.setRoiTierOverride = function (matchId, tier) {
  state.roiTierOverrides[matchId] = tier;
  if (!patchCompactRowInPlace(matchId)) {
    if (state.activeTab === "saved") renderSavedView();
    else renderFeedView();
  }
};

function _findMatchById(matchId) {
  return (
    (state.savedMatches || []).find((x) => x.match_id === matchId) ||
    (state.matches || []).find((x) => x.match_id === matchId)
  );
}

window.setMatchPipeline = async function (matchId, stage) {
  try {
    await api(`/api/matches/${matchId}`, {
      method: "PATCH",
      body: JSON.stringify({ pipeline_status: stage }),
    });
    for (const arr of [state.savedMatches, state.matches]) {
      const m = (arr || []).find((x) => x.match_id === matchId);
      if (m) m.pipeline_status = stage;
    }
    toast(t("toastSavedPipe"));
    renderSavedView();
  } catch (e) {
    toast(e.message, "err");
  }
};

window.toggleInspectionItem = async function (matchId, key, checked) {
  const m = _findMatchById(matchId);
  const next = Object.assign({}, (m && m.inspection_checklist) || {}, { [key]: !!checked });
  try {
    await api(`/api/matches/${matchId}`, {
      method: "PATCH",
      body: JSON.stringify({ inspection_checklist: next, update_inspection: true }),
    });
    for (const arr of [state.savedMatches, state.matches]) {
      const item = (arr || []).find((x) => x.match_id === matchId);
      if (item) item.inspection_checklist = next;
    }
    toast(t("toastSavedInspect"));
    renderSavedView();
  } catch (e) {
    toast(e.message, "err");
  }
};

window.setInspectionScore = async function (matchId, rawVal) {
  const score = rawVal ? Number(rawVal) : null;
  try {
    await api(`/api/matches/${matchId}`, {
      method: "PATCH",
      body: JSON.stringify({ inspection_score: score, update_inspection_score: true }),
    });
    for (const arr of [state.savedMatches, state.matches]) {
      const item = (arr || []).find((x) => x.match_id === matchId);
      if (item) item.inspection_score = score;
    }
    renderSavedView();
  } catch (e) {
    toast(e.message, "err");
  }
};

// Wire Pro History, Census Refresh, Pipeline Filter & Weekly Macro buttons
$("historyDistrictSelect")?.addEventListener("change", (e) => {
  state.historyTarget = e.target.value;
  renderMarketHistoryView();
});

document.querySelectorAll("#historyMetricSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.historyMetric = btn.dataset.hmetric;
    document.querySelectorAll("#historyMetricSwitch .lang-btn").forEach((b) => {
      b.classList.toggle("active", b.dataset.hmetric === state.historyMetric);
    });
    renderMarketHistoryView();
  });
});

document.querySelectorAll("#historyRangeSwitch .lang-btn, #briefingHistoryRangeSwitch .lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.historyDays = Number(btn.dataset.hdays || 30);
    localStorage.setItem("tmcars_hist_days", String(state.historyDays));
    syncHistoryRangeButtons();
    renderBriefingMarketTrend();
    renderMarketHistoryView();
  });
});

$("btnOpenFullHistory")?.addEventListener("click", () => {
  setPulseSubView("analytics");
  $("pulseHistoryCard")?.scrollIntoView({ behavior: "smooth", block: "start" });
});

function computeImageDhashInBrowser(url, timeoutMs = 4500) {
  return new Promise((resolve) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    let done = false;
    const finish = (val) => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      resolve(val);
    };
    const timer = setTimeout(() => finish(null), timeoutMs);
    img.onload = () => {
      try {
        const cv = document.createElement("canvas");
        cv.width = 9;
        cv.height = 8;
        const ctx = cv.getContext("2d", { willReadFrequently: true });
        if (!ctx) return finish(null);
        ctx.drawImage(img, 0, 0, 9, 8);
        const data = ctx.getImageData(0, 0, 9, 8).data;
        const lum = new Float32Array(72);
        for (let i = 0; i < 72; i++) {
          const o = i * 4;
          lum[i] = 0.299 * data[o] + 0.587 * data[o + 1] + 0.114 * data[o + 2];
        }
        let hi = 0;
        let lo = 0;
        let bitIdx = 0;
        for (let r = 0; r < 8; r++) {
          const rs = r * 9;
          for (let c = 0; c < 8; c++) {
            const b = lum[rs + c] > lum[rs + c + 1] ? 1 : 0;
            if (bitIdx < 32) hi = ((hi << 1) | b) >>> 0;
            else lo = ((lo << 1) | b) >>> 0;
            bitIdx++;
          }
        }
        const hex = hi.toString(16).padStart(8, "0") + lo.toString(16).padStart(8, "0");
        if (hex === "0000000000000000" || hex === "ffffffffffffffff") return finish(null);
        finish(hex);
      } catch {
        finish(null);
      }
    };
    img.onerror = () => finish(null);
    img.src = url;
  });
}

async function runBrowserPhotoHashFallback(limit = 60) {
  const unhashed = await api(`/api/listings/unhashed-photos?limit=${limit}`);
  const items = unhashed.items || [];
  if (!items.length) return { hashed: 0, remaining: unhashed.remaining || 0 };
  const hashes = {};
  const batchSize = 10;
  for (let i = 0; i < items.length; i += batchSize) {
    const chunk = items.slice(i, i + batchSize);
    const res = await Promise.all(
      chunk.map(async (it) => ({ id: it.id, h: await computeImageDhashInBrowser(it.image_url) }))
    );
    for (const r of res) {
      if (r.h) hashes[String(r.id)] = r.h;
    }
  }
  if (!Object.keys(hashes).length) return { hashed: 0, remaining: unhashed.remaining || 0 };
  const savedRes = await api("/api/listings/save-photo-hashes", {
    method: "POST",
    body: JSON.stringify({ hashes }),
  });
  return { hashed: savedRes.saved || 0, remaining: savedRes.remaining || 0 };
}

$("btnScanPhotoHashes")?.addEventListener("click", async () => {
  const btn = $("btnScanPhotoHashes");
  if (btn) btn.disabled = true;
  try {
    let res = await api("/api/listings/hash-photos?limit=50", { method: "POST" });
    // If cloud server CDN fetch was blocked, fall back seamlessly to direct browser Canvas dHash (CORS-enabled!)
    if ((res.hashed || 0) === 0 && (res.remaining || 0) > 0) {
      res = await runBrowserPhotoHashFallback(60);
    }
    toast(t("toastPhotosHashed", { n: res.hashed || 0, rem: res.remaining || 0 }));
    await Promise.all([loadMatches(), loadPulse()]);
  } catch (e) {
    toast(e.message, "err");
  } finally {
    if (btn) btn.disabled = false;
  }
});

$("btnRunCensusTick")?.addEventListener("click", async () => {
  const btn = $("btnRunCensusTick");
  if (btn) btn.disabled = true;
  try {
    const res = await api("/api/census/tick?batch_size=10", { method: "POST" });
    state.marketHistory = null;
    state.marketHistoryByDays = {};
    state.districtHistoryCache.clear();
    toast(t("toastCensusDone", { n: res.updated || 0, rem: res.remaining || 0 }));
    await loadPulse();
  } catch (e) {
    toast(e.message, "err");
  } finally {
    if (btn) btn.disabled = false;
  }
});

document.querySelectorAll("#savedPipelineBar .pill-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    state.savedPipelineStage = btn.dataset.stage;
    renderSavedView();
  });
});

$("btnSendWeeklyMacro")?.addEventListener("click", async () => {
  try {
    const res = await api("/api/settings/send-weekly-macro", { method: "POST" });
    toast(res.sent ? t("toastMacroSent") : "Telegram not configured");
  } catch (e) {
    toast(e.message, "err");
  }
});

// =========================================================================
// COLOR THEME ENGINE (Midnight / VS Code Dark+ / Karakum Gold / Nord / VS Light+)
// =========================================================================
const THEME_META_COLORS = {
  midnight: "#070b12",
  vscode: "#1e1e1e",
  karakum: "#110f0c",
  nord: "#242933",
  light: "#f3f5f8",
};

function getCurrentTheme() {
  const saved = localStorage.getItem("tmcars_radar_theme") || document.documentElement.getAttribute("data-theme") || "midnight";
  return THEME_META_COLORS[saved] ? saved : "midnight";
}

function syncThemeButtons() {
  const cur = getCurrentTheme();
  document.querySelectorAll("#themePickerGrid .theme-card").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.themeChoice === cur);
  });
}

function applyTheme(themeId, { persistCloud = false } = {}) {
  const valid = THEME_META_COLORS[themeId] ? themeId : "midnight";
  if (valid === "midnight") {
    document.documentElement.removeAttribute("data-theme");
  } else {
    document.documentElement.setAttribute("data-theme", valid);
  }
  const metaTheme = document.querySelector('meta[name="theme-color"]');
  if (metaTheme) metaTheme.setAttribute("content", THEME_META_COLORS[valid]);
  try {
    localStorage.setItem("tmcars_radar_theme", valid);
  } catch {}
  syncThemeButtons();

  if (persistCloud) {
    api("/api/settings", {
      method: "PUT",
      body: JSON.stringify({ ui_theme: valid }),
    }).catch(() => {});
  }
}

document.querySelectorAll("#themePickerGrid .theme-card").forEach((btn) => {
  btn.addEventListener("click", () => {
    applyTheme(btn.dataset.themeChoice, { persistCloud: true });
  });
});

applyTheme(getCurrentTheme(), { persistCloud: false });

// =========================================================================
// ✨ GEMINI AI ADVISOR (Free Tier: Deal Audit, Photo Vision, Scripts, Radar Builder, Finalists)
// =========================================================================

function renderAiStatus() {
  const st = state.aiStatus;
  const badge = $("aiStatusBadge");
  const meta = $("aiQuotaMeta");
  const fill = $("aiQuotaFill");
  if (!st) return;
  if (badge) {
    if (st.ready) {
      badge.className = "pill pill-green";
      badge.textContent = state.lang === "ru" ? "● Готов" : state.lang === "tm" ? "● Taýyn" : "● Ready";
    } else if (st.configured && !st.enabled) {
      badge.className = "pill pill-muted";
      badge.textContent = state.lang === "ru" ? "○ Выкл" : state.lang === "tm" ? "○ Öçük" : "○ Paused";
    } else {
      badge.className = "pill pill-muted";
      badge.textContent = state.lang === "ru" ? "○ Нужен ключ" : state.lang === "tm" ? "○ Açar gerek" : "○ Setup Key";
    }
  }
  const used = st.daily_used || 0;
  const lim = st.daily_limit || 25;
  const cached = st.cache_entries || 0;
  if (meta) {
    meta.textContent =
      state.lang === "ru"
        ? `Сегодня: ${used} / ${lim} запросов · В кэше: ${cached} ($0 повторно)`
        : state.lang === "tm"
        ? `Şu gün: ${used} / ${lim} çagyryş · Keşde: ${cached} (gaýtadan $0)`
        : `Today: ${used} / ${lim} calls · Cached: ${cached} ($0 repeat)`;
  }
  if (fill) {
    fill.style.width = `${Math.min(100, Math.round((used / Math.max(1, lim)) * 100))}%`;
  }
}

function buildAiListingSectionHtml(m) {
  const mid = m.match_id;
  const res = state.aiResults[mid] || {};
  const busyAudit = state.aiLoading.has(`audit:${mid}`);
  const busyPhoto = state.aiLoading.has(`photo:${mid}`);
  const busyNeg = state.aiLoading.has(`negotiate:${mid}`);

  const btns = [
    `<button type="button" class="ai-action-btn" ${busyAudit ? "disabled" : ""} onclick="runAiListingTool('audit', ${mid})">${busyAudit ? `⏳ ${t("aiThinking")}` : t("btnAiAudit")}</button>`,
    m.image_url
      ? `<button type="button" class="ai-action-btn" ${busyPhoto ? "disabled" : ""} onclick="runAiListingTool('photo', ${mid})">${busyPhoto ? `⏳ ${t("aiThinking")}` : t("btnAiPhoto")}</button>`
      : "",
    `<button type="button" class="ai-action-btn" ${busyNeg ? "disabled" : ""} onclick="runAiListingTool('negotiate', ${mid})">${busyNeg ? `⏳ ${t("aiThinking")}` : t("btnAiScript")}</button>`,
  ].filter(Boolean);

  const panels = [];

  if (res.audit) {
    const a = res.audit.data || {};
    const vCls = `ai-verdict-${a.verdict || "caution"}`;
    const cachedTag = res.audit.cached ? " · cached" : "";
    panels.push(`
      <div class="ai-result-box">
        <div class="ai-result-head">
          <span class="ai-verdict-pill ${vCls}">${esc((a.verdict || "").replace("_", " "))}</span>
          <span class="muted small">✨ ${esc(res.audit.model || "Gemini")}${cachedTag}</span>
        </div>
        <div style="font-weight:700;margin-bottom:5px">${esc(a.headline || "")}</div>
        ${(a.pros || []).length ? `<div class="small" style="color:#34d399;font-weight:700">✅ Pros</div><ul class="ai-list">${a.pros.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${(a.red_flags || []).length ? `<div class="small" style="color:#fb7185;font-weight:700">🚩 Red Flags</div><ul class="ai-list">${a.red_flags.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${(a.phone_questions || []).length ? `<div class="small" style="color:#38bdf8;font-weight:700">📞 Ask on Phone</div><ul class="ai-list">${a.phone_questions.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${a.negotiation_tip ? `<div class="small muted">💡 ${esc(a.negotiation_tip)}</div>` : ""}
      </div>`);
  }

  if (res.photo) {
    const ph = res.photo.data || {};
    const claimBadge = ph.matches_seller_claim
      ? `<span class="pro-pill pro-pill-good">✓ Matches Claim</span>`
      : `<span class="pro-pill pro-pill-warn">⚠ Differs from Claim</span>`;
    const authMap = {
      real_photo: { cls: "pro-pill-good", lbl: t("photoAuthReal") },
      wide_angle_exaggerated: { cls: "pro-pill-neg", lbl: t("photoAuthWide") },
      render_or_stock: { cls: "pro-pill-warn", lbl: t("photoAuthRender") },
      exterior_or_collage: { cls: "trend-stable", lbl: t("photoAuthExt") },
    };
    const authInfo = authMap[ph.photo_authenticity];
    const authBadge = authInfo ? `<span class="pro-pill ${authInfo.cls}">${authInfo.lbl}</span>` : "";
    const incList = (ph.included_items_seen || []).filter(Boolean);
    const greens = (ph.green_flags || []).filter(Boolean);
    const reds = (ph.red_flags || []).filter(Boolean);
    const qs = (ph.questions_to_ask || []).filter(Boolean);
    panels.push(`
      <div class="ai-result-box">
        <div class="ai-result-head" style="flex-wrap:wrap;gap:5px">
          <strong>📸 ${esc((ph.renovation_grade || "").replace("_", " ").toUpperCase())}</strong>
          <div style="display:flex;gap:5px;flex-wrap:wrap">${claimBadge}${authBadge}</div>
        </div>
        ${ph.summary ? `<div class="photo-forensic-summary"><strong>${t("photoWhatMeans")}</strong> ${esc(ph.summary)}</div>` : ""}
        <div class="small" style="margin-bottom:5px">
          🛠️ Est. Repair: <strong>$${fmtNum(ph.estimated_repair_usd || 0)}</strong>
          ${ph.building_and_light_clues ? ` · 🪟 ${esc(ph.building_and_light_clues)}` : ""}
        </div>
        ${incList.length ? `<div class="small" style="margin-bottom:5px"><strong>${t("photoIncludedLbl")}:</strong> ${incList.map((x) => `<span class="pro-pill trend-stable">${esc(x)}</span>`).join(" ")}</div>` : ""}
        ${greens.length ? `<div class="small" style="color:#34d399;font-weight:700">${t("photoGreenLbl")}</div><ul class="ai-list">${greens.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${reds.length ? `<div class="small" style="color:#fb7185;font-weight:700">${t("photoRedLbl")}</div><ul class="ai-list">${reds.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${!greens.length && !reds.length && (ph.visual_clues || []).length ? `<ul class="ai-list">${ph.visual_clues.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
        ${qs.length ? `<div class="small" style="color:#38bdf8;font-weight:700">${t("photoAskLbl")}</div><ul class="ai-list">${qs.map((x) => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
      </div>`);
  }

  if (res.negotiate) {
    const ng = res.negotiate.data || {};
    panels.push(`
      <div class="ai-result-box">
        <div class="ai-result-head">
          <strong>💬 ${t("btnAiScript")}</strong>
          <span class="small">🎯 $${fmtNum(ng.target_offer_usd || 0)} · Max $${fmtNum(ng.walk_away_usd || 0)}</span>
        </div>
        <div class="ai-script-quote">${esc(ng.opening_message || "")}</div>
        <button type="button" class="btn btn-secondary btn-xs" onclick="copyAiText('${escJsAttr(ng.opening_message || "")}')">${t("aiCopyScript")}</button>
        ${ng.if_seller_resists ? `<div class="small muted" style="margin-top:6px"><strong>↩️ Counter:</strong> ${esc(ng.if_seller_resists)}</div>` : ""}
      </div>`);
  }

  return `<div class="ai-action-bar">${btns.join("")}</div>${panels.join("")}`;
}

window.copyAiText = async function (txt) {
  try {
    await navigator.clipboard.writeText(txt);
    toast(t("toastScriptCopied"));
  } catch {
    prompt("Copy:", txt);
  }
};

function fetchImageAsBase64InBrowser(url, maxDim = 768, timeoutMs = 6000) {
  return new Promise((resolve) => {
    const img = new Image();
    img.crossOrigin = "anonymous";
    let done = false;
    const finish = (val) => {
      if (done) return;
      done = true;
      clearTimeout(timer);
      resolve(val);
    };
    const timer = setTimeout(() => finish(null), timeoutMs);
    img.onload = () => {
      try {
        const scale = Math.min(1, maxDim / Math.max(img.naturalWidth || 1, img.naturalHeight || 1));
        const w = Math.max(1, Math.round((img.naturalWidth || 320) * scale));
        const h = Math.max(1, Math.round((img.naturalHeight || 240) * scale));
        const cv = document.createElement("canvas");
        cv.width = w;
        cv.height = h;
        const ctx = cv.getContext("2d");
        if (!ctx) return finish(null);
        ctx.drawImage(img, 0, 0, w, h);
        const dataUrl = cv.toDataURL("image/jpeg", 0.84);
        const b64 = dataUrl.split(",")[1];
        finish(b64 ? { image_b64: b64, mime_type: "image/jpeg" } : null);
      } catch {
        finish(null);
      }
    };
    img.onerror = () => finish(null);
    img.src = url;
  });
}

window.runAiListingTool = async function (kind, matchId) {
  const key = `${kind}:${matchId}`;
  if (state.aiLoading.has(key)) return;
  state.aiLoading.add(key);
  patchCompactRowInPlace(matchId);
  try {
    let fetchOpts = { method: "POST" };
    if (kind === "photo") {
      const m = _findMatchById(matchId);
      if (m && m.image_url) {
        const b64Payload = await fetchImageAsBase64InBrowser(m.image_url);
        if (b64Payload) {
          fetchOpts.body = JSON.stringify(b64Payload);
        }
      }
    }
    const res = await api(`/api/ai/${kind}/${matchId}?lang=${encodeURIComponent(state.lang)}`, fetchOpts);
    if (!state.aiResults[matchId]) state.aiResults[matchId] = {};
    state.aiResults[matchId][kind] = res;
    if (res.status) {
      state.aiStatus = res.status;
      renderAiStatus();
    }
    // Photo Truth-Check automatically updates the Turnkey ROI Calculator tier!
    if (kind === "photo" && res.data && res.data.suggested_roi_tier) {
      state.roiTierOverrides[matchId] = res.data.suggested_roi_tier;
    }
  } catch (e) {
    toast(e.message, "err");
  } finally {
    state.aiLoading.delete(key);
    if (!patchCompactRowInPlace(matchId)) {
      if (state.activeTab === "saved") renderSavedView();
      else renderFeedView();
    }
  }
};

$("btnAiParseRadar")?.addEventListener("click", async () => {
  const input = $("aiRadarPrompt");
  const btn = $("btnAiParseRadar");
  const fb = $("aiRadarFeedback");
  const text = (input?.value || "").trim();
  if (!text) return;
  if (btn) btn.disabled = true;
  if (fb) {
    fb.classList.remove("hidden");
    fb.textContent = `⏳ ${t("aiThinking")}`;
  }
  try {
    const res = await api("/api/ai/parse-radar", {
      method: "POST",
      body: JSON.stringify({ prompt: text, lang: state.lang }),
    });
    const d = res.data || {};
    const f = d.filters || {};
    $("fName").value = d.name || text.slice(0, 48);
    if (d.subcategory_id) $("fSubcategory").value = String(d.subcategory_id);
    if (f.city) $("fCity").value = f.city;
    $("fPriceStart").value = f.priceStart ?? "";
    $("fPriceEnd").value = f.priceEnd ?? "";
    $("fBusinessAd").value = f.businessAd || "";
    $("fIncludePhoto").checked = !!f.includePhoto;
    $("fIncludeUnpriced").checked = !!f.includeUnpriced;
    state.selectedSubCities = new Set((f.subCityIds || []).map(String));
    state.selectedOpts = {};
    for (const [k, vals] of Object.entries(f.opts || {})) {
      state.selectedOpts[k] = new Set(vals);
    }
    renderSubCities();
    renderDynamicOptions();
    updateUrlPreview();
    if (res.status) {
      state.aiStatus = res.status;
      renderAiStatus();
    }
    if (fb) fb.textContent = `✨ ${d.explanation || "Filters applied!"}`;
    toast("✨ AI filled your TmCars filters!");
  } catch (e) {
    if (fb) fb.textContent = `⚠️ ${e.message}`;
    toast(e.message, "err");
  } finally {
    if (btn) btn.disabled = false;
  }
});

$("btnAiCompareSaved")?.addEventListener("click", async () => {
  const btn = $("btnAiCompareSaved");
  const box = $("aiCompareResult");
  if (!box) return;
  if (btn) btn.disabled = true;
  box.classList.remove("hidden");
  box.innerHTML = `<div class="muted small">⏳ ${t("aiThinking")}</div>`;
  try {
    const res = await api("/api/ai/compare-saved", {
      method: "POST",
      body: JSON.stringify({ lang: state.lang, force: false }),
    });
    const d = res.data || {};
    if (res.status) {
      state.aiStatus = res.status;
      renderAiStatus();
    }
    const rows = (d.rankings || [])
      .map((r, i) => {
        const badges = [
          r.match_id === d.best_to_live_id ? `<span class="pro-pill pro-pill-good">🏠 Best to Live</span>` : "",
          r.match_id === d.best_for_roi_id ? `<span class="pro-pill pro-pill-neg">💹 Best ROI</span>` : "",
        ].filter(Boolean).join(" ");
        return `
        <div class="dup-peer-row" style="flex-direction:column;align-items:flex-start;gap:3px">
          <div><strong>#${i + 1} ${esc(r.label)}</strong> ${badges}</div>
          <div class="small">${esc(r.verdict)}</div>
          <div class="small muted">✅ ${esc(r.key_edge)} · ⚠️ ${esc(r.main_risk)}</div>
        </div>`;
      })
      .join("");
    box.innerHTML = `
      <div class="ai-result-head">
        <strong>🤖 ${esc(d.headline || "AI Finalist Showdown")}</strong>
        <span class="muted small">✨ ${esc(res.model || "Gemini")}${res.cached ? " · cached" : ""}</span>
      </div>
      <div class="small" style="margin-bottom:8px">${esc(d.winner_reason || "")}</div>
      ${rows}
      ${d.next_step ? `<div class="small" style="margin-top:8px;color:var(--accent-bright)"><strong>👉 Next:</strong> ${esc(d.next_step)}</div>` : ""}
    `;
  } catch (e) {
    box.innerHTML = `<div class="small" style="color:#fb7185">⚠️ ${esc(e.message)}</div>`;
    toast(e.message, "err");
  } finally {
    if (btn) btn.disabled = false;
  }
});

$("btnSaveAiSettings")?.addEventListener("click", async () => {
  try {
    await api("/api/settings", {
      method: "PUT",
      body: JSON.stringify({
        ai_enabled: $("setAiEnabled").checked,
        gemini_api_key: $("setGeminiApiKey").value.trim(),
        ai_daily_limit: Number($("setAiDailyLimit").value || 25),
      }),
    });
    state.aiStatus = await api("/api/ai/status");
    renderAiStatus();
    toast(t("toastAiSaved"));
  } catch (e) {
    toast(e.message, "err");
  }
});

$("btnTestAiKey")?.addEventListener("click", async () => {
  const btn = $("btnTestAiKey");
  if (btn) btn.disabled = true;
  try {
    const res = await api("/api/ai/test", {
      method: "POST",
      body: JSON.stringify({ gemini_api_key: $("setGeminiApiKey").value.trim() || null }),
    });
    toast(t("toastAiTestOk", { model: res.model || "Gemini" }));
  } catch (e) {
    toast(e.message, "err");
  } finally {
    if (btn) btn.disabled = false;
  }
});

// =========================================================================
// 📊 PRO MARKET DATA VISUALIZATIONS (Box-Plot P25-P50-P75, Value Quadrant, Rental Yield)
// =========================================================================

const ZONE_VIZ_COLORS = {
  Center: "#10b981",
  East: "#38bdf8",
  South: "#f43f5e",
  West: "#f59e0b",
  North: "#a78bfa",
};

const ZONE_RENT_2R_MO = {
  Center: 410,
  East: 430,
  South: 720,
  West: 320,
  North: 310,
};

function renderProMarketVisualizations(p) {
  if (!p) return;
  const dists = (p.districts || []).filter((d) => d.median_usd && d.count >= 5);

  // 1. 📦 District Price Range Box-Plot (P25 — Median — P75) with $40k–$55k Target Band
  const boxEl = $("pulseBoxPlot");
  if (boxEl) {
    const withRanges = dists
      .filter((d) => d.p25_usd && d.p75_usd && d.median_usd <= 260000)
      .sort((a, b) => {
        if (a.district === "30 mkr") return -1;
        if (b.district === "30 mkr") return 1;
        return (b.count || 0) - (a.count || 0);
      })
      .slice(0, 11)
      .sort((a, b) => (a.median_usd || 0) - (b.median_usd || 0));

    if (!withRanges.length) {
      boxEl.innerHTML = `<p class="muted small">${t("noPulseData")}</p>`;
    } else {
      const maxX = Math.max(160000, ...withRanges.map((d) => d.p75_usd || d.median_usd)) * 1.05;
      const minX = 20000;
      const w = 360;
      const leftPad = 86;
      const rightPad = 14;
      const rowH = 22;
      const topPad = 20;
      const h = topPad + withRanges.length * rowH + 18;
      const xOf = (v) => leftPad + ((Math.max(minX, Math.min(maxX, v)) - minX) / (maxX - minX)) * (w - leftPad - rightPad);

      const x40 = xOf(40000);
      const x55 = xOf(55000);
      const ticks = [40000, 55000, 100000, 150000, 200000].filter((tk) => tk <= maxX);

      const rowsSvg = withRanges
        .map((d, idx) => {
          const y = topPad + idx * rowH + 11;
          const x1 = xOf(d.p25_usd);
          const xm = xOf(d.median_usd);
          const x2 = xOf(d.p75_usd);
          const zCol = ZONE_VIZ_COLORS[d.zone] || "#10b981";
          const is30 = d.district === "30 mkr";
          return `
            <g style="cursor:pointer" onclick="openDistrictInFeed('${escJsAttr(d.district)}')">
              <text x="${leftPad - 6}" y="${y + 3}" text-anchor="end" font-size="9.2" font-weight="${is30 ? "800" : "600"}" fill="${is30 ? "#34d399" : "currentColor"}">${esc(d.district.slice(0, 13))}</text>
              <line x1="${x1.toFixed(1)}" y1="${y}" x2="${x2.toFixed(1)}" y2="${y}" stroke="${zCol}" stroke-width="5" stroke-opacity="0.35" stroke-linecap="round" />
              <circle cx="${xm.toFixed(1)}" cy="${y}" r="${is30 ? 4.4 : 3.4}" fill="${zCol}" />
              <text x="${(x2 + 4).toFixed(1)}" y="${y + 3}" font-size="8.2" fill="var(--muted)">$${Math.round(d.median_usd / 1000)}k</text>
            </g>`;
        })
        .join("");

      boxEl.innerHTML = `
        <div class="viz-svg-wrap">
          <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
            <rect x="${x40.toFixed(1)}" y="${topPad - 4}" width="${Math.max(4, x55 - x40).toFixed(1)}" height="${h - topPad - 12}" fill="#10b981" fill-opacity="0.13" />
            <text x="${((x40 + x55) / 2).toFixed(1)}" y="11" text-anchor="middle" font-size="8.2" font-weight="700" fill="#34d399">$40–55k</text>
            ${ticks
              .map((tk) => {
                const tx = xOf(tk).toFixed(1);
                return `<line x1="${tx}" y1="${topPad - 4}" x2="${tx}" y2="${h - 14}" stroke="var(--border)" stroke-dasharray="2 2" />
                        <text x="${tx}" y="${h - 3}" text-anchor="middle" font-size="8" fill="var(--muted)">$${Math.round(tk / 1000)}k</text>`;
              })
              .join("")}
            ${rowsSvg}
          </svg>
        </div>`;
    }
  }

  // 2. 🎯 Value vs. Availability Quadrant Bubble Chart ($/m² vs % in $40k–$55k)
  const quadEl = $("pulseQuadrantChart");
  if (quadEl) {
    const qDists = dists.filter(
      (d) => d.median_usd_per_m2 && d.median_usd_per_m2 >= 350 && d.median_usd_per_m2 <= 1800 && d.budget_40_55_pct !== undefined
    );
    if (qDists.length < 4) {
      quadEl.innerHTML = `<p class="muted small">${t("noPulseData")}</p>`;
    } else {
      const w = 360;
      const h = 230;
      const padL = 34;
      const padR = 14;
      const padT = 18;
      const padB = 26;
      const minX = 450;
      const maxX = Math.max(1500, ...qDists.map((d) => d.median_usd_per_m2)) + 60;
      const maxY = Math.max(50, ...qDists.map((d) => Number(d.budget_40_55_pct || 0))) + 5;
      const xOf = (v) => padL + ((v - minX) / (maxX - minX)) * (w - padL - padR);
      const yOf = (v) => h - padB - (v / maxY) * (h - padT - padB);
      const midX = xOf(1050);
      const midY = yOf(20);
      const maxCnt = Math.max(1, ...qDists.map((d) => d.count || 1));

      const bubbles = qDists
        .map((d) => {
          const cx = xOf(d.median_usd_per_m2);
          const cy = yOf(Number(d.budget_40_55_pct || 0));
          const r = Math.max(4.5, Math.min(13, 4 + Math.sqrt((d.count || 1) / maxCnt) * 9));
          const col = ZONE_VIZ_COLORS[d.zone] || "#38bdf8";
          const showLbl = d.district === "30 mkr" || Number(d.budget_40_55_pct || 0) >= 24 || (d.count || 0) >= 350;
          return `
            <g style="cursor:pointer" onclick="inspectQuadrantDistrict('${escJsAttr(d.district)}')">
              <circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${r.toFixed(1)}" fill="${col}" fill-opacity="0.48" stroke="${col}" stroke-width="${d.district === "30 mkr" ? 2.2 : 1.2}" />
              ${showLbl ? `<text x="${cx.toFixed(1)}" y="${(cy - r - 2.5).toFixed(1)}" text-anchor="middle" font-size="8" font-weight="700" fill="currentColor">${esc(d.district.slice(0, 10))}</text>` : ""}
            </g>`;
        })
        .join("");

      quadEl.innerHTML = `
        <div class="viz-svg-wrap">
          <svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
            <rect x="${padL}" y="${padT}" width="${Math.max(10, midX - padL).toFixed(1)}" height="${Math.max(10, midY - padT).toFixed(1)}" fill="#10b981" fill-opacity="0.1" />
            <text x="${padL + 6}" y="${padT + 12}" font-size="8.2" font-weight="700" fill="#34d399">🏆 Sweet Spot</text>
            <line x1="${midX.toFixed(1)}" y1="${padT}" x2="${midX.toFixed(1)}" y2="${h - padB}" stroke="var(--border-strong)" stroke-dasharray="3 3" />
            <line x1="${padL}" y1="${midY.toFixed(1)}" x2="${w - padR}" y2="${midY.toFixed(1)}" stroke="var(--border-strong)" stroke-dasharray="3 3" />
            <line x1="${padL}" y1="${h - padB}" x2="${w - padR}" y2="${h - padB}" stroke="var(--border)" />
            <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${h - padB}" stroke="var(--border)" />
            ${bubbles}
            <text x="${w / 2 + 10}" y="${h - 5}" text-anchor="middle" font-size="8.5" fill="var(--muted)">Median $/m² (← Better Value)</text>
            <text x="11" y="${h / 2}" text-anchor="middle" font-size="8.5" fill="var(--muted)" transform="rotate(-90 11 ${h / 2})">% in $40–55k</text>
          </svg>
        </div>`;
    }
  }

  // 3. 💹 Estimated Rental Yield & Payback Leaderboard (Top 8 Capital-Protection Districts)
  const yldEl = $("pulseYieldBoard");
  if (yldEl) {
    const scored = dists
      .filter((d) => d.median_usd >= 30000 && d.median_usd <= 220000)
      .map((d) => {
        const rentMo = ZONE_RENT_2R_MO[d.zone] || 380;
        const grossPct = +(((rentMo * 12) / d.median_usd) * 100).toFixed(1);
        const payback = +(d.median_usd / (rentMo * 12)).toFixed(1);
        return { ...d, rentMo, grossPct, payback };
      })
      .sort((a, b) => b.grossPct - a.grossPct)
      .slice(0, 8);

    yldEl.innerHTML = scored.length
      ? `<div class="yield-grid">${scored
          .map(
            (d) => `
          <div class="yield-tile" onclick="openDistrictInFeed('${escJsAttr(d.district)}')">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:4px">
              <strong style="font-size:0.82rem">${esc(d.district)}</strong>
              <span class="pro-pill pro-pill-good">${d.grossPct}%/yr</span>
            </div>
            <div class="muted small" style="margin-top:4px">$${fmtNum(d.median_usd)} · ~$${d.rentMo}/mo</div>
            <div class="muted small">⏳ ${d.payback} ${state.lang === "ru" ? "лет" : state.lang === "tm" ? "ýyl" : "yrs"} · ${d.count} ${t("sortCount")}</div>
          </div>`
          )
          .join("")}</div>`
      : `<p class="muted small">${t("noPulseData")}</p>`;
  }
}

window.inspectQuadrantDistrict = function (distName) {
  const box = $("quadrantInspector");
  if (!box || !state.pulse) return;
  const d = (state.pulse.districts || []).find((x) => x.district === distName);
  if (!d) return;
  box.classList.remove("hidden");
  box.innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
      <div>
        <strong>📍 ${esc(d.district)}</strong> <span class="muted small">(${esc(d.zone || "")})</span>
        <div class="small muted">Median: <b>$${fmtNum(d.median_usd)}</b> · <b>$${fmtNum(Math.round(d.median_usd_per_m2))}/m²</b> · 🎯 40–55k: <b style="color:#34d399">${d.budget_40_55_pct}%</b> · ${d.count} ads</div>
      </div>
      <button type="button" class="btn btn-primary btn-xs" onclick="openDistrictInFeed('${escJsAttr(d.district)}')">🏠 Feed</button>
    </div>`;
};

window.jumpToMatch = function (matchId) {
  state.expandedMatchIds.add(matchId);
  switchTab("feed");
  renderFeedView();
  setTimeout(() => {
    const el = document.getElementById(`crow-${matchId}`);
    if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
  }, 80);
};

$("btnAiBriefing")?.addEventListener("click", async () => {
  const btn = $("btnAiBriefing");
  const body = $("aiBriefingBody");
  if (!body) return;
  if (btn) btn.disabled = true;
  body.innerHTML = `<div class="muted small">⏳ ${t("aiThinking")}</div>`;
  try {
    const res = await api("/api/ai/briefing", {
      method: "POST",
      body: JSON.stringify({ lang: state.lang, force: false }),
    });
    const d = res.data || {};
    if (res.status) {
      state.aiStatus = res.status;
      renderAiStatus();
    }
    const sigMap = {
      buyers_market: { cls: "pro-pill-good", lbl: state.lang === "ru" ? "🟢 Рынок покупателя" : state.lang === "tm" ? "🟢 Alyjy bazary" : "🟢 Buyer's Market" },
      balanced: { cls: "pro-pill-neg", lbl: state.lang === "ru" ? "🟡 Сбалансированный" : state.lang === "tm" ? "🟡 Deňagramly" : "🟡 Balanced" },
      competitive: { cls: "pro-pill-warn", lbl: state.lang === "ru" ? "🔴 Высокий спрос" : state.lang === "tm" ? "🔴 Ýokary isleg" : "🔴 Competitive" },
    };
    const sig = sigMap[d.market_signal] || sigMap.balanced;

    const callsHtml = (d.must_call_today || []).length
      ? d.must_call_today
          .map(
            (c) => `
          <div class="briefing-item" onclick="jumpToMatch(${Number(c.match_id)})">
            <div style="font-weight:700;font-size:0.82rem;color:#34d399">📞 ${esc(c.title)}${c.price_usd ? ` · $${fmtNum(c.price_usd)}` : ""}</div>
            <div class="small muted">${c.district ? `📍 ${esc(c.district)} — ` : ""}${esc(c.reason)}</div>
          </div>`
          )
          .join("")
      : `<div class="small muted">—</div>`;

    const trapsHtml = (d.traps_to_avoid || []).length
      ? d.traps_to_avoid
          .map(
            (tr) => `
          <div class="briefing-item" onclick="jumpToMatch(${Number(tr.match_id)})">
            <div style="font-weight:700;font-size:0.82rem;color:#fb7185">⚠️ ${esc(tr.title)}</div>
            <div class="small muted">${esc(tr.trap_reason)}</div>
          </div>`
          )
          .join("")
      : `<div class="small muted">${state.lang === "ru" ? "Критических ловушек не найдено." : state.lang === "tm" ? "Howply duzak tapylmady." : "No major traps detected right now."}</div>`;

    body.innerHTML = `
      <div class="ai-result-head">
        <span class="pro-pill ${sig.cls}">${sig.lbl}</span>
        <span class="muted small">✨ ${esc(res.model || "Gemini")}${res.cached ? " · cached ($0)" : ""}</span>
      </div>
      <div style="font-weight:700;font-size:0.9rem;margin-bottom:6px">${esc(d.headline || "")}</div>
      <div class="briefing-grid">
        <div class="briefing-col">
          <div class="pro-mini-label" style="color:#34d399">🎯 ${state.lang === "ru" ? "Звонить сегодня в первую очередь" : state.lang === "tm" ? "Şu gün ilki jaň etmeli" : "Must-Call Today"}</div>
          ${callsHtml}
        </div>
        <div class="briefing-col">
          <div class="pro-mini-label" style="color:#fb7185">🛡️ ${state.lang === "ru" ? "Ловушки и переплаты (обходить)" : state.lang === "tm" ? "Gaçmaly duzaklar" : "Traps to Avoid"}</div>
          ${trapsHtml}
        </div>
      </div>
      ${d.smart_strategy ? `<div class="small" style="margin-top:8px;padding:8px 10px;background:var(--accent-soft);border-radius:9px"><strong>🧭 ${state.lang === "ru" ? "План действий" : state.lang === "tm" ? "Hereket meýilnamasy" : "Smart Strategy"}:</strong> ${esc(d.smart_strategy)}</div>` : ""}
    `;
  } catch (e) {
    body.innerHTML = `<div class="small" style="color:#fb7185">⚠️ ${esc(e.message)}</div>`;
    toast(e.message, "err");
  } finally {
    if (btn) btn.disabled = false;
  }
});

// ---------- 🏆 Independent Wide-Market AI Top 3 Picks (All Ashgabat, Outskirts & Änew) ----------
async function loadTopPicks(force = false) {
  if (state.topPicksLoading) return;
  const container = $("topPicksContainer");
  const btn = $("btnRefreshTopPicks");
  const maxUsd = Number($("topPicksBudget")?.value || 57000);
  const minRooms = Number($("topPicksRooms")?.value || 3);

  state.topPicksLoading = true;
  if (btn) btn.disabled = true;
  if (container) {
    container.innerHTML = `<div class="card"><div class="muted small" style="padding:18px 8px;text-align:center">⏳ ${esc(t("tpScanning"))}</div></div>`;
  }

  try {
    const res = force
      ? await api("/api/ai/top-picks", {
          method: "POST",
          body: JSON.stringify({ max_usd: maxUsd, min_rooms: minRooms, lang: state.lang, force: true }),
        })
      : await api(
          `/api/ai/top-picks?max_usd=${encodeURIComponent(maxUsd)}&min_rooms=${encodeURIComponent(minRooms)}&lang=${encodeURIComponent(state.lang)}&force=false`
        );
    state.topPicks = res;
    if (res.status) {
      state.aiStatus = res.status;
      renderAiStatus();
    }
    renderTopPicks();
  } catch (e) {
    if (container) {
      container.innerHTML = `<div class="card"><div class="small" style="color:#fb7185">⚠️ ${esc(e.message)}</div></div>`;
    }
    toast(e.message, "err");
  } finally {
    state.topPicksLoading = false;
    if (btn) btn.disabled = false;
  }
}

function renderTopPicks() {
  const container = $("topPicksContainer");
  const metaStrip = $("topPicksMetaStrip");
  const verdictEl = $("topPicksVerdict");
  if (!container) return;

  const res = state.topPicks;
  if (!res || !res.data) {
    container.innerHTML = `<div class="card"><div class="muted small" style="padding:14px 4px">${esc(t("tpEmpty"))}</div></div>`;
    return;
  }

  const d = res.data;
  const tb = d.tier_bounds || { budget_max: 38000, mid_max: 48000, prime_max: 57000 };
  const k1 = Math.round((tb.budget_max || 38000) / 1000);
  const k2 = Math.round((tb.mid_max || 48000) / 1000);
  const k3 = Math.round((tb.prime_max || 57000) / 1000);

  // Update dynamic tier filter pill labels
  if ($("tpPillBudget")) $("tpPillBudget").textContent = `💚 ≤ $${k1}k`;
  if ($("tpPillMid")) $("tpPillMid").textContent = `💙 $${k1}k–$${k2}k`;
  if ($("tpPillPrime")) $("tpPillPrime").textContent = `🏆 $${k2}k–$${k3}k`;
  if ($("tpPillAnew")) {
    $("tpPillAnew").textContent =
      state.lang === "ru" ? `🌿 Аннау (≤ $${k3}k)` : state.lang === "tm" ? `🌿 Änew (≤ $${k3}k)` : `🌿 Änew (≤ $${k3}k)`;
  }

  if (metaStrip) {
    metaStrip.classList.remove("hidden");
    const modePill = d.ai_powered
      ? `<span class="pro-pill pro-pill-good">${esc(res.cached ? t("tpCachedBadge") : t("tpLiveBadge"))}</span>`
      : `<span class="pro-pill pro-pill-neg">${esc(t("tpSmartMathBadge"))}</span>`;
    const scannedPill = `<span class="pill pill-muted">${esc(
      t("tpScannedMeta", { raw: d.total_scanned_raw || 0, qual: d.total_qualifying || 0 })
    )}</span>`;
    const notePill = d.ai_note ? `<span class="muted small">${esc(d.ai_note)}</span>` : "";
    metaStrip.innerHTML = `${modePill}${scannedPill}${notePill}`;
  }

  if (verdictEl) {
    if (d.overall_verdict) {
      verdictEl.classList.remove("hidden");
      verdictEl.textContent = `🧭 ${d.overall_verdict}`;
    } else {
      verdictEl.classList.add("hidden");
    }
  }

  const catTitles = {
    tier_budget: t("tpCatBudget", { max: k1 }),
    tier_mid: t("tpCatMid", { min: k1, max: k2 }),
    tier_prime: t("tpCatPrime", { min: k2, max: k3 }),
    tier_anew: t("tpCatAnew", { max: k3 }),
  };

  const medals = ["🥇 #1", "🥈 #2", "🥉 #3"];
  const activeCat = state.topPicksCategoryFilter || "all";
  const cats = (d.categories || []).filter((c) => activeCat === "all" || c.key === activeCat);

  const typeLabel = (pt) => {
    if (pt === "house") return t("tpTypeHouse");
    if (pt === "dacha") return t("tpTypeDacha");
    if (pt === "elitka") return t("tpTypeElitka");
    return t("tpTypeFlat");
  };

  container.innerHTML = cats
    .map((cat) => {
      const picks = cat.picks || [];
      const cardsHtml = picks.length
        ? `<div class="tp-podium-grid">${picks
            .map((p, idx) => {
              const tags = p.tags || {};
              const intel = p.listing_intel || {};
              const fv = p.fair_value || {};
              const specs = [];
              if (p.district) specs.push(`📍 ${esc(p.district)}`);
              specs.push(esc(typeLabel(p.property_type)));
              if (p.rooms) specs.push(`🚪 ${p.rooms}${p.rooms_inferred ? "+" : ""}`);
              if (p.area_m2) specs.push(`📐 ${p.area_m2} m²`);
              if (p.land_sotok) specs.push(`🌿 ${p.land_sotok} sot.`);
              if (p.floor) specs.push(`🪜 ${p.floor}${p.total_floors ? `/${p.total_floors}` : ""}`);

              const chips = [];
              if (tags.is_owner_text) chips.push(`<span class="pro-pill pro-pill-good">${esc(t("tpOwnerTag"))}</span>`);
              if (tags.is_urgent) chips.push(`<span class="pro-pill pro-pill-neg">${esc(t("tpUrgentTag"))}</span>`);
              if (intel.clean_propiska || tags.is_docs_ready) {
                chips.push(`<span class="pro-pill pro-pill-good">${esc(t("tpPropiskaTag"))}</span>`);
              }
              if (intel.furnishing === "full_included") {
                chips.push(`<span class="pro-pill pro-pill-good">${esc(t("tpFurnishedTag"))}</span>`);
              }
              if (p.renovation_tier === "euro") {
                chips.push(`<span class="pro-pill pro-pill-good">${esc(t("tpEuroTag"))}</span>`);
              } else if (p.renovation_tier === "karobka") {
                chips.push(`<span class="pro-pill pro-pill-warn">${esc(t("tpKarobkaTag"))}</span>`);
              }
              if (intel.converted_from_rooms && intel.converted_to_rooms) {
                chips.push(
                  `<span class="pro-pill pro-pill-warn">${esc(
                    t("tpConvertedWarn", { a: intel.converted_from_rooms, b: intel.converted_to_rooms })
                  )}</span>`
                );
              }
              if (fv && fv.diff_pct != null && fv.diff_pct <= -4) {
                chips.push(`<span class="pro-pill pro-pill-good">📉 ${Math.round(fv.diff_pct)}% vs AVM</span>`);
              }

              const thumbHtml = p.image_url
                ? `<img class="tp-thumb" src="${esc(p.image_url)}" alt="" loading="lazy" referrerpolicy="no-referrer" />`
                : `<div class="tp-thumb-empty">${p.property_type === "house" ? "🏡" : "🏢"}</div>`;

              return `
                <article class="tp-card ${idx === 0 ? "tp-rank-1" : ""}">
                  <a class="tp-thumb-wrap" href="${esc(p.full_url)}" target="_blank" rel="noopener noreferrer">
                    ${thumbHtml}
                    <span class="tp-rank-badge">${medals[idx] || `#${idx + 1}`}</span>
                    <span class="tp-score-badge">⚡ ${p.score || 50}</span>
                  </a>
                  <div class="tp-body">
                    <div class="tp-price-row">
                      <span class="tp-price-main">$${fmtNum(p.price_usd)}</span>
                      ${p.fair_offer_usd ? `<span class="tp-offer-pill">🤝 ${esc(t("tpOffer", { p: fmtNum(p.fair_offer_usd) }))}</span>` : ""}
                    </div>
                    ${p.badge ? `<span class="tp-ai-badge">${esc(p.badge)}</span>` : ""}
                    <a class="tp-title-link" href="${esc(p.full_url)}" target="_blank" rel="noopener noreferrer">${esc(p.title)}</a>
                    <div class="tp-specs-row">${specs.map((s) => `<span>${s}</span>`).join("<span>·</span>")}</div>
                    ${chips.length ? `<div class="decoder-pills">${chips.slice(0, 4).join("")}</div>` : ""}
                    ${p.why_top ? `<div class="tp-why"><strong>${esc(t("tpWhyPick"))}</strong> ${esc(p.why_top)}</div>` : ""}
                    ${p.watch_out ? `<div class="tp-watch"><strong>${esc(t("tpWatchOut"))}</strong> ${esc(p.watch_out)}</div>` : ""}
                    <div class="tp-footer">
                      <span class="muted small">${esc(p.elapsed_time || "")}</span>
                      <a class="btn btn-primary btn-xs" href="${esc(p.full_url)}" target="_blank" rel="noopener noreferrer">${esc(t("tpOpenAd"))}</a>
                    </div>
                  </div>
                </article>`;
            })
            .join("")}</div>`
        : `<p class="muted small" style="margin:6px 0 0">${esc(t("tpNoInTier"))}</p>`;

      return `
        <div class="card tp-cat-card">
          <div class="tp-cat-head">
            <div>
              <h3 class="tp-cat-title">${esc(catTitles[cat.key] || cat.key)}</h3>
              ${cat.category_tip ? `<p class="tp-cat-tip">${esc(cat.category_tip)}</p>` : ""}
            </div>
            <span class="pill pill-muted">${esc(t("tpCandidatesCount", { n: cat.total_candidates || 0 }))}</span>
          </div>
          ${cardsHtml}
        </div>`;
    })
    .join("");
}

$("btnRefreshTopPicks")?.addEventListener("click", () => loadTopPicks(true));
$("topPicksBudget")?.addEventListener("change", () => loadTopPicks(false));
$("topPicksRooms")?.addEventListener("change", () => loadTopPicks(false));
$("topPicksCatFilter")?.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-tpcat]");
  if (!btn) return;
  state.topPicksCategoryFilter = btn.dataset.tpcat || "all";
  document.querySelectorAll("#topPicksCatFilter [data-tpcat]").forEach((b) => {
    b.classList.toggle("active", b.dataset.tpcat === state.topPicksCategoryFilter);
  });
  renderTopPicks();
});

init();
