(()=>{const first = r => `${r.players[0].first} & ${r.players[1].first}`;
function Tapes({
  D,
  s,
  N
}) {
  const gs = Object.keys(N.groups || {}),
    done = gs.every(g => N.groups[g].done);
  return React.createElement(HlPost, {
    kind: "tapes",
    label: `${hlNight(s)} night: the groups`
  }, React.createElement("div", {
    className: "tp-head"
  }, React.createElement("div", {
    className: "hp-paint",
    dir: "rtl"
  }, "\u0627\u0644\u0623\u0634\u0631\u0637\u0629"), React.createElement("small", null, done ? "The tapes. Faded is out." : "The tapes, so far")), React.createElement("div", {
    className: "tp-body",
    "data-n": gs.length
  }, gs.map((g, i) => React.createElement("div", {
    key: g,
    className: "tp-case",
    "data-i": i % 4
  }, React.createElement("div", {
    className: "tp-tape"
  }, React.createElement("b", null, "Group ", g)), React.createElement("div", {
    className: "tp-card"
  }, N.groups[g].standings.map(r => React.createElement("div", {
    key: r.id,
    "data-q": N.started && r.q ? "" : undefined,
    "data-out": done && !r.q ? "" : undefined
  }, React.createElement("i", null, r.pos), React.createElement("p", null, React.createElement("span", {
    className: "mh-fitline"
  }, first(r))), React.createElement("b", null, r.w))))))), React.createElement(HlFoot, {
    s: s,
    left: "Number on the right: matches won"
  }));
}
function Strings({
  D,
  s,
  N
}) {
  const K = N.knockout || {},
    C = N.champion,
    q = K.qf || [],
    sf = K.sf || [],
    po = K.po || [],
    X = [22, 236];
  const plate = (m, t, x, y, w, h, k) => m && React.createElement("div", {
    key: k,
    className: "st-plate",
    "data-big": k === "f" ? "" : undefined,
    style: {
      left: x,
      top: y,
      width: w,
      height: h
    }
  }, React.createElement("h4", null, t), ["a", "b"].map(j => React.createElement("div", {
    key: j,
    "data-lose": m.winner && m.winner !== j ? "" : undefined
  }, React.createElement("span", {
    className: "mh-fitline"
  }, (j === "a" ? m.ta : m.tb) ? mhPairName(j === "a" ? m.ta : m.tb) : m[j] || "To come"), React.createElement("b", null, m.winner ? j === "a" ? m.ga : m.gb : ""))));
  return React.createElement(HlPost, {
    kind: "strings",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("div", {
    className: "st-title",
    dir: "rtl"
  }, "\u0644\u064A\u0644\u0629 \u062E\u0644\u064A\u062C\u064A\u0629"), React.createElement("div", {
    className: "st-sub"
  }, "The knockout"), po.length ? po.map((m, i) => plate(m, `Play-off ${i + 1}`, X[i], 86, 158, 46, "p" + i)) : [mhDay(s.date), MH.venue].map((t, i) => React.createElement("div", {
    key: t,
    className: "st-plate st-say",
    style: {
      left: X[i],
      top: 86,
      width: 158,
      height: 46
    }
  }, t)), q.map((m, i) => plate(m, `Quarter ${i + 1}`, X[i >> 1], i % 2 ? 214 : 142, 158, 64, i)), sf.map((m, i) => plate(m, `Semi ${i + 1}`, X[i], 292, 158, 64, "s" + i)), K.final && plate(K.final, "The final", 56, 588, 304, 62, "f"), React.createElement("div", {
    className: "st-win"
  }, React.createElement("small", null, "Champions"), C ? React.createElement(React.Fragment, null, React.createElement("div", {
    className: "mh-fitline"
  }, C.team.players[0].first, " &"), React.createElement("div", {
    className: "mh-fitline"
  }, C.team.players[1].first)) : React.createElement("div", null, "?")), React.createElement(HlFoot, {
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
    kind: "window",
    label: `Champions: ${mhPairName(C)}`
  }, React.createElement(HlDuo, {
    s: s,
    pair: C.players,
    x: 90,
    y: 66,
    w: 236,
    h: 376,
    k: .32,
    at: .52,
    gap: .4,
    bg: bg,
    className: "wi-night"
  }), React.createElement(HlAt, {
    x: 14,
    y: 462,
    w: 388,
    h: 222,
    c: "wi-sheet"
  }), React.createElement(HlAt, {
    x: 24,
    y: 470,
    w: 368,
    h: 84,
    c: "wi-name"
  }, React.createElement(HlFit, null, mhPairName(C)), React.createElement("small", null, hlAlbum(s), " \xB7 ", hlVoucher())), React.createElement(HlAt, {
    x: 34,
    y: 566,
    w: 348,
    h: 106,
    c: "wi-tracks"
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
    kind: "tapecard",
    label: `The single by ${mhPairName(t)}`
  }, React.createElement(HlAt, {
    x: 36,
    y: 34,
    w: 344,
    h: 372,
    c: "tc-card"
  }, React.createElement(HlDuo, {
    s: s,
    pair: t.players,
    x: 20,
    y: 20,
    w: 304,
    h: 284,
    k: .46,
    at: .44
  }), React.createElement("div", {
    className: "tc-title"
  }, title)), React.createElement(HlAt, {
    x: 46,
    y: 404,
    w: 324,
    h: 224,
    c: "tc-tape"
  }, React.createElement(HlFit, null, mhPairName(t))), React.createElement(HlAt, {
    x: 20,
    y: 634,
    w: 376,
    h: 28,
    c: "tc-line"
  }, line), React.createElement(HlFoot, {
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
    kind: "arches",
    label: `${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`
  }, React.createElement(HlAt, {
    x: 20,
    y: 18,
    w: 376,
    h: 36,
    c: "ar-top"
  }, React.createElement("span", null, label), React.createElement("span", null, hlNight(s), " night")), [m.ta, m.tb].map((t, i) => React.createElement(HlAt, {
    key: i,
    x: 24 + i * 196,
    y: 84,
    w: 172,
    h: 436,
    c: "ar-in"
  }, React.createElement(HlCut, {
    p: t.players[1],
    s: s,
    x: i ? 66 : 106,
    y: 150,
    h: 104
  }), React.createElement(HlCut, {
    p: t.players[0],
    s: s,
    x: i ? 100 : 70,
    y: 290,
    h: 122
  }))), React.createElement(HlAt, {
    x: 158,
    y: 436,
    w: 100,
    h: 100,
    c: "ar-coin"
  }, score), [m.ta, m.tb].map((t, i) => React.createElement(HlAt, {
    key: "n" + i,
    x: 14 + i * 196,
    y: 552,
    w: 192,
    h: 92,
    c: "ar-name"
  }, React.createElement(HlFit, null, t.players[0].first, " &"), React.createElement(HlFit, null, t.players[1].first))), next && React.createElement(HlAt, {
    x: m.winner === "a" ? 14 : 210,
    y: 644,
    w: 192,
    h: 26,
    c: "ar-next"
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
  const at = gs.length > 4 ? [[14, 186], [214, 186], [14, 352], [214, 352], [114, 518]] : [[14, 214], [214, 214], [14, 448], [214, 448]];
  return React.createElement(HlPost, {
    kind: "tray",
    label: `${hlNight(s)} night: the draw`
  }, React.createElement(HlAt, {
    x: 20,
    y: 36,
    w: 376,
    h: 130,
    c: "ty-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, hlAlbum(s)), React.createElement("small", null, hlNight(s), " night: the draw, ", mhDay(s.date))), gs.map(([g, L], i) => React.createElement(HlAt, {
    key: g,
    x: at[i][0],
    y: at[i][1],
    w: 188,
    h: gs.length > 4 ? 150 : 172,
    c: "ty-q",
    style: {
      transform: `rotate(${[-1.6, 1.2, 1.4, -1.1, .6][i]}deg)`
    }
  }, React.createElement("h4", null, "Group ", g), React.createElement(HlPairs, {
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
    kind: "drum",
    label: `${hlNight(s)} night: points earned`
  }, React.createElement(HlSolo, {
    s: s,
    p: T[0],
    x: 58,
    y: 46,
    w: 300,
    h: 300,
    k: .56,
    at: .5,
    className: "dr-face"
  }), React.createElement(HlAt, {
    x: 20,
    y: 370,
    w: 376,
    h: 56,
    c: "dr-one"
  }, React.createElement(HlFit, null, T[0].name, " +", T[0].points)), React.createElement(HlAt, {
    x: 34,
    y: 430,
    w: 348,
    h: 252,
    c: "hp-rows dr-rows"
  }, React.createElement(HlTop, {
    T: T.slice(1)
  })), React.createElement(HlFoot, {
    s: s,
    left: note
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[4] = {
  tables: Tapes,
  bracket: Strings,
  champions: Champs,
  single: Single,
  lineup: Lineup,
  draw: Draw,
  points: Points
};})();