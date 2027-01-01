(()=>{function Juke({
  D,
  s,
  N
}) {
  const gs = Object.keys(N.groups || {}),
    done = gs.every(g => N.groups[g].done);
  return React.createElement(HlPost, {
    kind: "juke",
    label: `${hlNight(s)} night: the groups`
  }, React.createElement("div", {
    className: "jk-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "The jukebox"), React.createElement("small", null, done ? "Lit buttons go through" : "Where the groups stand")), React.createElement("div", {
    className: "jk-body",
    "data-n": gs.length
  }, gs.map(g => React.createElement("div", {
    key: g,
    className: "jk-group"
  }, React.createElement("h4", null, "Group ", g), N.groups[g].standings.map(r => React.createElement("div", {
    key: r.id,
    className: "jk-row",
    "data-on": N.started && r.q ? "" : undefined,
    "data-out": done && !r.q ? "" : undefined
  }, React.createElement("i", null, g, r.pos), React.createElement("p", null, React.createElement("span", {
    className: "mh-fitline"
  }, r.players[0].first, " &"), React.createElement("span", {
    className: "mh-fitline"
  }, r.players[1].first)), React.createElement("b", null, r.w)))))), React.createElement(HlFoot, {
    s: s,
    left: "Number on the right: matches won"
  }));
}
function Label({
  D,
  s,
  N
}) {
  const K = N.knockout || {},
    C = N.champion,
    q = K.qf || [],
    sf = K.sf || [];
  const row = (m, i) => {
    const w = m.winner;
    return React.createElement("div", {
      key: i,
      className: "lb-row"
    }, React.createElement("span", {
      className: "mh-fitline",
      "data-lose": w === "b" ? "" : undefined
    }, m.ta ? mhPairName(m.ta) : m.a || "To come"), React.createElement("b", null, w ? `${m.ga}-${m.gb}` : "v"), React.createElement("span", {
      className: "mh-fitline",
      "data-lose": w === "a" ? "" : undefined
    }, m.tb ? mhPairName(m.tb) : m.b || "To come"));
  };
  const side = (n, a, b) => React.createElement("div", {
    className: "lb-side"
  }, React.createElement("h4", null, "Side ", n), a.map(row), b && React.createElement(React.Fragment, null, React.createElement("small", null, "Semi-final"), row(b, "s")));
  return React.createElement(HlPost, {
    kind: "label",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("div", {
    className: "lb-top"
  }, React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s)), React.createElement("small", null, "The knockout, ", mhDay(s.date))), React.createElement("div", {
    className: "lb-a",
    "data-po": (K.po || []).length ? "" : undefined
  }, (K.po || []).length > 0 && React.createElement("div", {
    className: "lb-side lb-po"
  }, React.createElement("h4", null, "Play-offs"), K.po.map(row)), side("A", q.slice(0, 2), sf[0])), React.createElement("div", {
    className: "lb-b"
  }, side("B", q.slice(2), sf[1]), K.final && React.createElement("div", {
    className: "lb-side"
  }, React.createElement("h4", null, "The final"), row(K.final, 0)), C && React.createElement("div", {
    className: "lb-win"
  }, React.createElement("small", null, "Champions"), React.createElement("div", {
    className: "mh-fitline"
  }, mhPairName(C.team)))), React.createElement(HlFoot, {
    s: s
  }));
}
function Champs({
  D,
  s,
  N,
  ns,
  bg
}) {
  const C = N.champion.team;
  return React.createElement(HlPost, {
    kind: "gold",
    label: `Champions: ${mhPairName(C)}`
  }, React.createElement(HlAt, {
    x: 171,
    y: 152,
    w: 74,
    h: 52,
    c: "gd-label"
  }, React.createElement("b", null, hlAlbum(s)), React.createElement("small", null, hlNight(s))), bg ? React.createElement(HlDuo, {
    s: s,
    pair: C.players,
    x: 80,
    y: 302,
    w: 256,
    h: 114,
    bg: bg
  }) : C.players.map((p, i) => React.createElement(HlSolo, {
    key: i,
    s: s,
    p: p,
    x: 80 + i * 138,
    y: 302,
    w: 118,
    h: 114,
    k: .62,
    at: .5
  })), React.createElement(HlAt, {
    x: 98,
    y: 436,
    w: 220,
    h: 74,
    c: "gd-plate"
  }, React.createElement("small", null, "Presented to"), React.createElement(HlFit, null, mhPairName(C)), React.createElement("small", null, "for the album ", hlAlbum(s))), React.createElement(HlAt, {
    x: 24,
    y: 556,
    w: 368,
    h: 24,
    c: "gd-say"
  }, hlVoucher()), React.createElement(HlAt, {
    x: 24,
    y: 588,
    w: 368,
    h: 92,
    c: "gd-tracks"
  }, React.createElement(HlTracks, {
    N: N,
    id: C.id,
    ns: ns
  })), React.createElement(HlFoot, {
    s: s
  }));
}
function Single({
  D,
  s,
  N,
  t,
  title,
  line
}) {
  return React.createElement(HlPost, {
    kind: "big45",
    label: `The single by ${mhPairName(t)}`
  }, React.createElement(HlVinyl, {
    size: 690,
    label: "",
    hole: 2,
    style: {
      left: -137,
      top: -62
    }
  }), React.createElement(HlDuo, {
    s: s,
    pair: t.players,
    x: 76,
    y: 151,
    w: 264,
    h: 264,
    k: .44,
    at: .46,
    className: "b45"
  }), React.createElement(HlAt, {
    x: 20,
    y: 20,
    w: 376,
    h: 24,
    c: "b45-top"
  }, React.createElement("span", null, hlNight(s), " night"), React.createElement("span", null, "45 rpm")), React.createElement(HlAt, {
    x: 34,
    y: 478,
    w: 348,
    h: 166,
    c: "b45-strip"
  }, React.createElement(HlFit, {
    c: "big"
  }, title), React.createElement(HlFit, {
    c: "who"
  }, mhPairName(t)), React.createElement("small", null, line)), React.createElement(HlFoot, {
    s: s
  }));
}
function Lineup({
  D,
  s,
  m,
  label,
  score,
  next
}) {
  const four = [[m.ta.players[1], 156, 326, 104], [m.tb.players[0], 262, 326, 104], [m.ta.players[0], 66, 344, 116], [m.tb.players[1], 352, 344, 116]].sort((a, b) => {
    const r = ([p]) => Math.max(hlReach(p, 0), hlReach(p, 1)) < .72 ? 0 : 1;
    return r(b) - r(a);
  });
  return React.createElement(HlPost, {
    kind: "floor",
    label: `${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`
  }, React.createElement(HlAt, {
    x: 0,
    y: 0,
    w: 416,
    h: 560,
    c: "df-cast"
  }, four.map(([p, x, y, h], i) => React.createElement(HlCut, {
    key: i,
    p: p,
    s: s,
    x: x,
    y: y,
    h: h
  }))), React.createElement(HlAt, {
    x: 128,
    y: 76,
    w: 160,
    h: 90,
    c: "df-score"
  }, score), React.createElement(HlAt, {
    x: 20,
    y: 20,
    w: 376,
    h: 22,
    c: "df-top"
  }, React.createElement("span", null, label), React.createElement("span", null, hlNight(s), " night")), [m.ta, m.tb].map((t, i) => React.createElement(HlAt, {
    key: i,
    x: 8 + i * 204,
    y: 486,
    w: 196,
    h: 92,
    c: "df-strip"
  }, React.createElement(HlFit, null, t.players[0].first, " &"), React.createElement(HlFit, null, t.players[1].first))), next && React.createElement(HlAt, {
    x: m.winner === "a" ? 8 : 212,
    y: 586,
    w: 196,
    h: 30,
    c: "df-next"
  }, next), React.createElement(HlFoot, {
    s: s
  }));
}
function Draw({
  D,
  s,
  N,
  gs
}) {
  return React.createElement(HlPost, {
    kind: "tvs",
    label: `${hlNight(s)} night: the draw`
  }, React.createElement(HlAt, {
    x: 20,
    y: 24,
    w: 376,
    h: 70,
    c: "tv-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "What's on"), React.createElement("small", null, hlNight(s), " night", React.createElement("br", null), mhDay(s.date))), React.createElement(HlAt, {
    x: 8,
    y: 104,
    w: 400,
    h: 572,
    c: "tv-wall"
  }, React.createElement("div", {
    "data-n": gs.length
  }, gs.map(([g, L]) => React.createElement("section", {
    key: g
  }, React.createElement("h4", null, "Channel ", g), React.createElement(HlPairs, {
    L: L
  }))))), React.createElement(HlFoot, {
    s: s,
    left: `${(N.teams || []).length} pairs, live at ${MH.venue}`
  }));
}
function Points({
  D,
  s,
  T,
  note
}) {
  const max = T[0].points || 1;
  return React.createElement(HlPost, {
    kind: "stripes",
    label: `${hlNight(s)} night: points earned`
  }, React.createElement(HlSolo, {
    s: s,
    p: T[0],
    x: 176,
    y: 16,
    w: 240,
    h: 262,
    k: .62,
    at: .52
  }), React.createElement(HlAt, {
    x: 22,
    y: 34,
    w: 200,
    h: 150,
    c: "st-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "Top of", React.createElement("br", null), "the night"), React.createElement("small", null, hlNight(s), " night,", React.createElement("br", null), mhDay(s.date))), React.createElement(HlAt, {
    x: 0,
    y: 278,
    w: 416,
    h: 400,
    c: "st-bars"
  }, T.map((p, i) => React.createElement("div", {
    key: p.id,
    style: {
      width: `${46 + 54 * p.points / max}%`
    },
    "data-c": i % 5
  }, React.createElement("i", null, p.rank), React.createElement("span", {
    className: "mh-fitline"
  }, p.name), React.createElement("b", null, "+", p.points)))), React.createElement(HlFoot, {
    s: s,
    left: note
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[2] = {
  tables: Juke,
  bracket: Label,
  champions: Champs,
  single: Single,
  lineup: Lineup,
  draw: Draw,
  points: Points
};})();