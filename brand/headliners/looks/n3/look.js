(()=>{const first = r => `${r.players[0].first} & ${r.players[1].first}`,
  LED = ["ledg", "ledg", "ledy", "ledr"];
const Leds = ({
  n,
  on
}) => React.createElement("span", {
  className: "bx-leds"
}, Array.from({
  length: n
}, (_, i) => React.createElement("i", {
  key: i,
  "data-c": i >= on ? "off" : i === n - 1 ? "r" : i >= Math.floor((n - 1) * .6) ? "y" : "g"
})));
function Boom({
  D,
  s,
  N
}) {
  const gs = Object.keys(N.groups || {}),
    done = gs.every(g => N.groups[g].done);
  return React.createElement(HlPost, {
    kind: "boom",
    label: `${hlNight(s)} night: the groups`
  }, React.createElement("div", {
    className: "bx-dial"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "The boombox"), React.createElement("small", null, done ? "Every light is a win. Faded is out." : "Every light is a win")), React.createElement("div", {
    className: "bx-body",
    "data-n": gs.length
  }, gs.map(g => {
    const G = N.groups[g],
      n = G.standings.length - 1;
    return React.createElement("div", {
      key: g,
      className: "bx-win"
    }, React.createElement("h4", null, "Group ", g), G.standings.map(r => React.createElement("div", {
      key: r.id,
      className: "bx-row",
      "data-out": done && !r.q ? "" : undefined
    }, React.createElement("p", null, gs.length > 4 ? React.createElement("span", {
      className: "mh-fitline"
    }, first(r)) : React.createElement(React.Fragment, null, React.createElement("span", {
      className: "mh-fitline"
    }, r.players[0].first, " &"), React.createElement("span", {
      className: "mh-fitline"
    }, r.players[1].first))), React.createElement(Leds, {
      n: n,
      on: r.w
    }))));
  })), React.createElement(HlFoot, {
    s: s
  }));
}
function Twin({
  D,
  s,
  N
}) {
  const K = N.knockout || {},
    C = N.champion,
    q = K.qf || [],
    sf = K.sf || [],
    po = K.po || [];
  const win = (m, t, k, big) => React.createElement("div", {
    key: k,
    className: "bx-win bx-ko",
    "data-big": big ? "" : undefined
  }, React.createElement("h4", null, t), ["a", "b"].map(z => {
    const T = m && (z === "a" ? m.ta : m.tb),
      v = m && m.winner ? +(z === "a" ? m.ga : m.gb) || 0 : 0;
    return React.createElement("div", {
      key: z,
      className: "bx-side",
      "data-lose": m && m.winner && m.winner !== z ? "" : undefined
    }, React.createElement("p", null, React.createElement("span", {
      className: "mh-fitline"
    }, T ? mhPairName(T) : m && m[z] || "To come"), React.createElement("b", null, m && m.winner ? v : "")), React.createElement(Leds, {
      n: big ? 9 : 6,
      on: Math.min(v, big ? 9 : 6)
    }));
  }));
  return React.createElement(HlPost, {
    kind: "twin",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("div", {
    className: "bx-top"
  }, React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s)), React.createElement("small", null, "The knockout", React.createElement("br", null), mhDay(s.date))), React.createElement("div", {
    className: "bx-ladder",
    "data-po": po.length ? "" : undefined
  }, po.length > 0 && React.createElement("div", {
    className: "bx-pair"
  }, po.map((m, i) => win(m, `Play-off ${i + 1}`, "p" + i))), React.createElement("div", {
    className: "bx-pair"
  }, win(q[0], "Quarter 1", 0), win(q[2], "Quarter 3", 2)), React.createElement("div", {
    className: "bx-pair"
  }, win(q[1], "Quarter 2", 1), win(q[3], "Quarter 4", 3)), React.createElement("div", {
    className: "bx-pair"
  }, win(sf[0], "Semi 1", "s0"), win(sf[1], "Semi 2", "s1")), win(K.final, "The final", "f", 1)), React.createElement("div", {
    className: "bx-champ"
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
    kind: "mag",
    label: `Champions: ${mhPairName(C)}`
  }, React.createElement(HlAt, {
    x: 22,
    y: 28,
    w: 372,
    h: 650,
    c: "mg"
  }, React.createElement("div", {
    className: "mg-paper"
  }), React.createElement("div", {
    className: "mg-head"
  }, hlNight(s)), React.createElement("small", {
    className: "mg-no"
  }, "Issue ", s.no, ". ", mhDay(s.date), "."), React.createElement(HlDuo, {
    s: s,
    pair: C.players,
    x: 0,
    y: 112,
    w: 372,
    h: 390,
    k: .46,
    at: .44,
    bg: bg
  }), React.createElement("div", {
    className: "mg-lines"
  }, React.createElement("b", null, hlAlbum(s)), React.createElement("span", null, "The new album,", React.createElement("br", null), "match by match")), React.createElement("div", {
    className: "mg-name"
  }, React.createElement(HlFit, null, mhPairName(C))), React.createElement("div", {
    className: "mg-tracks"
  }, React.createElement(HlTracks, {
    N: N,
    id: C.id,
    ns: ns
  })), React.createElement("div", {
    className: "mg-code"
  }, React.createElement("i", null), React.createElement("small", null, MH.voucher, " OMR voucher each")), React.createElement("div", {
    className: "mg-gloss"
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
    kind: "cd",
    label: `The single by ${mhPairName(t)}`
  }, React.createElement(HlAt, {
    x: 16,
    y: 52,
    w: 384,
    h: 350,
    c: "cd-case"
  }, React.createElement(HlDuo, {
    s: s,
    pair: t.players,
    x: 37,
    y: 10,
    w: 334,
    h: 328,
    k: .46,
    at: .42
  }), React.createElement("div", {
    className: "cd-tape"
  }, title), React.createElement("div", {
    className: "cd-glass"
  })), React.createElement(HlAt, {
    x: 24,
    y: 408,
    w: 368,
    h: 186,
    c: "cd-say"
  }, React.createElement("small", null, "The mixtape by"), React.createElement(HlFit, null, t.players[0].first), React.createElement(HlFit, null, "& ", t.players[1].first), React.createElement("p", null, line)), React.createElement(HlAt, {
    x: 24,
    y: 592,
    w: 368,
    h: 90,
    c: "cd-list"
  }, React.createElement("h4", null, "Also on the tape"), React.createElement("div", null, React.createElement(HlTracks, {
    N: N,
    id: t.id,
    bare: true
  }))), React.createElement(HlFoot, {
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
  const bill = (t, x, y, r, c) => React.createElement(HlAt, {
    x: x,
    y: y,
    w: 190,
    h: 430,
    c: "bk-bill " + c,
    style: {
      transform: `rotate(${r}deg)`
    }
  }, React.createElement("div", {
    className: "bk-in"
  }, React.createElement(HlCut, {
    p: t.players[1],
    s: s,
    x: 112,
    y: 92,
    h: 112
  }), React.createElement(HlCut, {
    p: t.players[0],
    s: s,
    x: 84,
    y: 226,
    h: 124
  })), React.createElement("div", {
    className: "bk-name"
  }, React.createElement(HlFit, null, t.players[0].first), React.createElement(HlFit, null, "& ", t.players[1].first)));
  return React.createElement(HlPost, {
    kind: "brick",
    label: `${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`
  }, React.createElement(HlAt, {
    x: 20,
    y: 18,
    w: 376,
    h: 34,
    c: "bk-top"
  }, React.createElement("span", null, label), React.createElement("span", null, hlNight(s), " night")), bill(m.ta, 12, 70, -1.8, "y"), bill(m.tb, 214, 94, 1.6, "r"), React.createElement(HlAt, {
    x: 0,
    y: 516,
    w: 416,
    h: 140,
    c: "bk-spray"
  }, score), next && React.createElement(HlAt, {
    x: m.winner === "a" ? 14 : 232,
    y: 58,
    w: 170,
    h: 34,
    c: "bk-next"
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
    kind: "shoes",
    label: `${hlNight(s)} night: the draw`
  }, React.createElement(HlAt, {
    x: 20,
    y: 20,
    w: 376,
    h: 66,
    c: "sh-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "The drop"), React.createElement("small", null, hlNight(s), " night", React.createElement("br", null), mhDay(s.date))), React.createElement(HlAt, {
    x: 8,
    y: 94,
    w: 400,
    h: 588,
    c: "sh-stack"
  }, gs.map(([g, L], i) => React.createElement("section", {
    key: g,
    "data-c": i % 2,
    style: {
      marginLeft: [0, 9, -4, 6, 0][i]
    }
  }, React.createElement("h4", null, g), React.createElement("div", null, React.createElement(HlPairs, {
    L: L
  }))))), React.createElement(HlFoot, {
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
    kind: "chain",
    label: `${hlNight(s)} night: points earned`
  }, React.createElement(HlSolo, {
    s: s,
    p: T[0],
    x: 115,
    y: 145,
    w: 186,
    h: 186,
    k: .74,
    at: .54,
    className: "ch-face"
  }), React.createElement(HlAt, {
    x: 20,
    y: 352,
    w: 376,
    h: 58,
    c: "ch-one"
  }, React.createElement(HlFit, null, T[0].name), React.createElement("b", null, "+", T[0].points)), React.createElement(HlAt, {
    x: 34,
    y: 418,
    w: 348,
    h: 262,
    c: "hp-rows ch-rows"
  }, React.createElement(HlTop, {
    T: T.slice(1)
  })), React.createElement(HlFoot, {
    s: s,
    left: note
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[3] = {
  tables: Boom,
  bracket: Twin,
  champions: Champs,
  single: Single,
  lineup: Lineup,
  draw: Draw,
  points: Points
};})();