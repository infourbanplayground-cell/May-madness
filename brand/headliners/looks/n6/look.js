(()=>{function Sign({
  D,
  s,
  N
}) {
  const gs = Object.keys(N.groups || {}),
    done = gs.every(g => N.groups[g].done);
  return React.createElement(HlPost, {
    kind: "sign",
    label: `${hlNight(s)} night: the groups`
  }, React.createElement("div", {
    className: "jz-top"
  }, React.createElement("small", null, "Tonight at Urban Playground"), React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s), " Night")), React.createElement("div", {
    className: "jz-body",
    "data-n": gs.length
  }, gs.map(g => React.createElement("div", {
    key: g,
    className: "jz-board"
  }, React.createElement("h4", null, "Group ", g), N.groups[g].standings.map(r => React.createElement("div", {
    key: r.id,
    className: "jz-row",
    "data-out": done && !r.q ? "" : undefined
  }, React.createElement("p", null, React.createElement("span", {
    className: "mh-fitline"
  }, r.players[0].first, " &"), React.createElement("span", {
    className: "mh-fitline"
  }, r.players[1].first)), React.createElement("b", null, r.w)))))), React.createElement(HlFoot, {
    s: s,
    left: `${mhDay(s.date)}. The number is wins.`
  }));
}
function Piano({
  D,
  s,
  N
}) {
  const K = N.knockout || {},
    C = N.champion,
    q = K.qf || [],
    sf = K.sf || [],
    po = K.po || [];
  const L = [...po.map((m, i) => [m, `Play-off ${i + 1}`]), ...[0, 1, 2, 3].map(i => [q[i], `Quarter ${i + 1}`]), [sf[0], "Semi 1"], [sf[1], "Semi 2"], [K.final, "The final"]];
  return React.createElement(HlPost, {
    kind: "piano",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("div", {
    className: "pn-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s)), React.createElement("small", null, "The knockout", React.createElement("br", null), mhDay(s.date))), React.createElement("div", {
    className: "pn-keys",
    "data-n": L.length
  }, L.map(([m, t], i) => React.createElement("div", {
    key: t,
    className: "pn-key"
  }, React.createElement("h4", null, t), React.createElement("div", {
    className: "pn-pair"
  }, ["a", "b"].map(z => {
    const T = m && (z === "a" ? m.ta : m.tb);
    return React.createElement("div", {
      key: z,
      "data-lose": m && m.winner && m.winner !== z ? "" : undefined
    }, React.createElement("span", {
      className: "mh-fitline"
    }, T ? mhPairName(T) : m && m[z] || "To come"), React.createElement("b", null, m && m.winner ? z === "a" ? m.ga : m.gb : ""));
  })), i < L.length - 1 && ![2, 6].includes(i % 7) && React.createElement("i", {
    className: "pn-black"
  })))), React.createElement("div", {
    className: "pn-brass"
  }, React.createElement("small", null, "Champions"), C ? React.createElement("div", {
    className: "mh-fitline"
  }, mhPairName(C.team)) : React.createElement("div", null, "?")), React.createElement(HlFoot, {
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
    kind: "poster",
    label: `Champions: ${mhPairName(C)}`
  }, React.createElement(HlAt, {
    x: 66,
    y: 76,
    w: 284,
    h: 64,
    c: "po-head"
  }, React.createElement("small", null, hlNight(s), " Night presents"), React.createElement("b", null, hlAlbum(s))), React.createElement(HlDuo, {
    s: s,
    pair: C.players,
    x: 66,
    y: 138,
    w: 284,
    h: 226,
    k: .56,
    at: .48,
    bg: bg
  }), React.createElement(HlAt, {
    x: 66,
    y: 360,
    w: 284,
    h: 62,
    c: "po-name"
  }, React.createElement(HlFit, null, mhPairName(C))), React.createElement(HlAt, {
    x: 80,
    y: 432,
    w: 256,
    h: 122,
    c: "hp-rows po-rows"
  }, React.createElement(HlTracks, {
    N: N,
    id: C.id,
    ns: ns
  })), React.createElement(HlAt, {
    x: 66,
    y: 558,
    w: 284,
    h: 24,
    c: "po-say"
  }, hlVoucher()), React.createElement(HlFoot, {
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
    kind: "ticket",
    label: `The single by ${mhPairName(t)}`
  }, React.createElement(HlAt, {
    x: 44,
    y: 40,
    w: 328,
    h: 632,
    c: "tk"
  }, React.createElement("div", {
    className: "tk-top"
  }, React.createElement("b", null, "Admit two"), React.createElement("span", null, "No. ", String(s.no).padStart(2, "0"))), React.createElement(HlDuo, {
    s: s,
    pair: t.players,
    x: 26,
    y: 78,
    w: 276,
    h: 246,
    k: .52,
    at: .46
  }), React.createElement("div", {
    className: "tk-name"
  }, React.createElement(HlFit, null, mhPairName(t)), React.createElement("small", null, hlNight(s), " Night, ", mhDay(s.date))), React.createElement("div", {
    className: "tk-stub"
  }, React.createElement("small", null, "One night only"), React.createElement(HlFit, null, title), React.createElement("span", null, line))), React.createElement(HlFoot, {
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
  return React.createElement(HlPost, {
    kind: "book",
    label: `${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`
  }, React.createElement(HlAt, {
    x: 20,
    y: 26,
    w: 376,
    h: 40,
    c: "bo6-top"
  }, React.createElement("span", null, label), React.createElement("span", null, hlNight(s), " Night")), [m.ta, m.tb].map((t, i) => React.createElement(HlAt, {
    key: i,
    x: 18 + i * 200,
    y: 108,
    w: 180,
    h: 466,
    c: "bo6"
  }, React.createElement("small", null, i ? "Side two" : "Side one"), React.createElement(HlDuo, {
    s: s,
    pair: t.players,
    x: 4,
    y: 30,
    w: 172,
    h: 218,
    k: .42,
    at: .46,
    gap: .4
  }), React.createElement("div", {
    className: "bo6-name"
  }, React.createElement(HlFit, null, t.players[0].first, " &"), React.createElement(HlFit, null, t.players[1].first), next && m.winner === (i ? "b" : "a") && React.createElement("small", null, next)))), React.createElement(HlAt, {
    x: 108,
    y: 478,
    w: 200,
    h: 92,
    c: "bo6-score"
  }, score), React.createElement(HlFoot, {
    s: s
  }));
}
function Draw({
  D,
  s,
  N,
  gs
}) {
  const at = [[106, 222], [310, 222], [106, 462], [310, 462], [208, 634]];
  return React.createElement(HlPost, {
    kind: "club",
    label: `${hlNight(s)} night: the draw`
  }, React.createElement(HlAt, {
    x: 20,
    y: 18,
    w: 376,
    h: 70,
    c: "cb-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "Your table"), React.createElement("small", null, hlNight(s), " Night", React.createElement("br", null), mhDay(s.date))), gs.map(([g, L], i) => React.createElement(HlAt, {
    key: g,
    x: at[i][0] - 78,
    y: at[i][1] - 46,
    w: 156,
    h: 112,
    c: "cb-t" + (i > 3 ? " card" : "")
  }, React.createElement("h4", null, "Table ", g), React.createElement(HlPairs, {
    L: L
  }))), React.createElement(HlFoot, {
    s: s,
    left: `${(N.teams || []).length} pairs. ${MH.venue}`
  }));
}
function Points({
  D,
  s,
  T,
  note
}) {
  return React.createElement(HlPost, {
    kind: "chalk",
    label: `${hlNight(s)} night: points earned`
  }, React.createElement(HlSolo, {
    s: s,
    p: T[0],
    x: 236,
    y: 42,
    w: 144,
    h: 196,
    k: .56,
    at: .46
  }), React.createElement(HlAt, {
    x: 54,
    y: 56,
    w: 196,
    h: 180,
    c: "ck-head"
  }, React.createElement("b", null, "Tonight's", React.createElement("br", null), "specials"), React.createElement("small", null, mhDay(s.date))), React.createElement(HlAt, {
    x: 54,
    y: 238,
    w: 308,
    h: 384,
    c: "hp-rows ck-rows"
  }, React.createElement(HlTop, {
    T: T
  })), React.createElement(HlFoot, {
    s: s,
    left: note
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[6] = {
  tables: Sign,
  bracket: Piano,
  champions: Champs,
  single: Single,
  lineup: Lineup,
  draw: Draw,
  points: Points
};})();