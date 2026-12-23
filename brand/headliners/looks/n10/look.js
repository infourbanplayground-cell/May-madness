(()=>{function Score({
  D,
  s,
  N
}) {
  const gs = Object.keys(N.groups || {}),
    done = gs.every(g => N.groups[g].done);
  return React.createElement(HlPost, {
    kind: "score",
    label: `${hlNight(s)} night: the groups`
  }, React.createElement("div", {
    className: "sc-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "The score"), React.createElement("small", null, "Every note is a win.", React.createElement("br", null), done ? "Faded is out." : "Where it stands.")), React.createElement("div", {
    className: "sc-body",
    "data-n": gs.length
  }, gs.map(g => React.createElement("div", {
    key: g,
    className: "sc-sheet"
  }, React.createElement("h4", null, "Group ", g), N.groups[g].standings.map(r => React.createElement("div", {
    key: r.id,
    className: "sc-row",
    "data-out": done && !r.q ? "" : undefined
  }, React.createElement("p", null, React.createElement("span", {
    className: "mh-fitline"
  }, r.players[0].first, " & ", r.players[1].first)), React.createElement("span", {
    className: "sc-stave"
  }, Array.from({
    length: r.w
  }, (_, i) => React.createElement("i", {
    key: i,
    style: {
      left: `${26 + i * 18}%`,
      bottom: `${[12, 28, 20, 36][i % 4]}%`
    }
  })))))))), React.createElement(HlFoot, {
    s: s
  }));
}
function Opera({
  D,
  s,
  N
}) {
  const K = N.knockout || {},
    C = N.champion,
    q = K.qf || [],
    sf = K.sf || [],
    po = K.po || [];
  const box = (m, t, k, w) => React.createElement("div", {
    key: k,
    className: "op-box",
    "data-w": w
  }, React.createElement("h4", null, t), ["a", "b"].map(z => {
    const T = m && (z === "a" ? m.ta : m.tb);
    return React.createElement("div", {
      key: z,
      "data-lose": m && m.winner && m.winner !== z ? "" : undefined
    }, React.createElement("span", {
      className: "mh-fitline"
    }, T ? mhPairName(T) : m && m[z] || "To come"), React.createElement("b", null, m && m.winner ? z === "a" ? m.ga : m.gb : ""));
  }));
  return React.createElement(HlPost, {
    kind: "opera",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("div", {
    className: "op-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s)), React.createElement("small", null, "The knockout", React.createElement("br", null), mhDay(s.date))), React.createElement("div", {
    className: "op-house",
    "data-po": po.length ? "" : undefined
  }, React.createElement("div", {
    className: "op-box",
    "data-w": "royal"
  }, React.createElement("h4", null, "The royal box"), React.createElement("small", null, "Champions"), React.createElement("div", {
    className: "mh-fitline"
  }, C ? mhPairName(C.team) : "?")), box(K.final, "The final", "f", "wide"), React.createElement("div", {
    className: "op-pair"
  }, box(sf[0], "Semi 1", 0), box(sf[1], "Semi 2", 1)), React.createElement("div", {
    className: "op-pair"
  }, box(q[0], "Quarter 1", 0), box(q[2], "Quarter 3", 2)), React.createElement("div", {
    className: "op-pair"
  }, box(q[1], "Quarter 2", 1), box(q[3], "Quarter 4", 3)), po.length > 0 && React.createElement("div", {
    className: "op-pair"
  }, po.map((m, i) => box(m, `Play-off ${i + 1}`, i)))), React.createElement(HlFoot, {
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
    kind: "gallery",
    label: `Champions: ${mhPairName(C)}`
  }, React.createElement(HlDuo, {
    s: s,
    pair: C.players,
    x: 63,
    y: 93,
    w: 290,
    h: 326,
    k: .42,
    at: .44,
    bg: bg,
    className: "ga-oil"
  }), React.createElement(HlAt, {
    x: 112,
    y: 468,
    w: 192,
    h: 46,
    c: "ga-plate"
  }, React.createElement(HlFit, null, hlAlbum(s)), React.createElement("small", null, hlNight(s), ", ", mhDay(s.date))), React.createElement(HlAt, {
    x: 20,
    y: 522,
    w: 376,
    h: 80,
    c: "ga-name"
  }, React.createElement(HlFit, null, mhPairName(C)), React.createElement("small", null, hlVoucher())), React.createElement(HlAt, {
    x: 24,
    y: 604,
    w: 368,
    h: 78,
    c: "ga-tracks"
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
    kind: "invite",
    label: `The single by ${mhPairName(t)}`
  }, React.createElement(HlAt, {
    x: 64,
    y: 62,
    w: 288,
    h: 410,
    c: "iv"
  }, React.createElement("small", null, "You are invited to hear"), React.createElement(HlDuo, {
    s: s,
    pair: t.players,
    x: 34,
    y: 34,
    w: 220,
    h: 196,
    k: .5,
    at: .46
  }), React.createElement("div", {
    className: "iv-t"
  }, React.createElement(HlFit, null, title)), React.createElement("p", null, "performed by"), React.createElement("div", {
    className: "iv-n"
  }, React.createElement(HlFit, null, mhPairName(t))), React.createElement("p", null, line)), React.createElement(HlFoot, {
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
    kind: "spot",
    label: `${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`
  }, React.createElement(HlAt, {
    x: 0,
    y: 60,
    w: 416,
    h: 330,
    c: "sp-a"
  }, React.createElement(HlCut, {
    p: m.ta.players[1],
    s: s,
    x: 186,
    y: 126,
    h: 122
  }), React.createElement(HlCut, {
    p: m.ta.players[0],
    s: s,
    x: 78,
    y: 132,
    h: 134
  })), React.createElement(HlAt, {
    x: 0,
    y: 320,
    w: 416,
    h: 330,
    c: "sp-b"
  }, React.createElement(HlCut, {
    p: m.tb.players[0],
    s: s,
    x: 232,
    y: 134,
    h: 122
  }), React.createElement(HlCut, {
    p: m.tb.players[1],
    s: s,
    x: 340,
    y: 140,
    h: 134
  })), React.createElement(HlAt, {
    x: 16,
    y: 296,
    w: 262,
    h: 52,
    c: "sp-name"
  }, React.createElement(HlFit, null, mhPairName(m.ta))), React.createElement(HlAt, {
    x: 138,
    y: 574,
    w: 262,
    h: 52,
    c: "sp-name"
  }, React.createElement(HlFit, null, mhPairName(m.tb))), React.createElement(HlAt, {
    x: 12,
    y: 414,
    w: 140,
    h: 90,
    c: "sp-score"
  }, score), React.createElement(HlAt, {
    x: 270,
    y: 66,
    w: 130,
    h: 90,
    c: "sp-top"
  }, React.createElement("b", null, label), React.createElement("span", null, hlNight(s), " night")), next && React.createElement(HlAt, {
    x: m.winner === "a" ? 20 : 226,
    y: m.winner === "a" ? 346 : 624,
    w: 170,
    h: 24,
    c: "sp-next"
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
  const arc = r => `M ${208 - r} 640 A ${r} ${r} 0 0 1 ${208 + r} 640`,
    R = [140, 228, 316, 404, 492],
    id = "hltier" + s.no;
  return React.createElement(HlPost, {
    kind: "tiers",
    label: `${hlNight(s)} night: the draw`
  }, React.createElement(HlAt, {
    x: 20,
    y: 20,
    w: 376,
    h: 66,
    c: "ti-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "Seating plan"), React.createElement("small", null, hlNight(s), " night", React.createElement("br", null), mhDay(s.date))), React.createElement("svg", {
    className: "ti-svg",
    viewBox: "0 0 416 740",
    "aria-hidden": "true"
  }, gs.map(([g, L], i) => {
    const r = R[i],
      row = [L.slice(0, Math.ceil(L.length / 2)), L.slice(Math.ceil(L.length / 2))];
    return React.createElement("g", {
      key: g
    }, [r + 18, r - 5, r - 25].map((q, j) => React.createElement(React.Fragment, {
      key: j
    }, React.createElement("path", {
      id: `${id}${i}${j}`,
      d: arc(q),
      fill: "none"
    }), React.createElement("text", {
      className: j ? "ti-p" : "ti-g",
      textAnchor: "middle"
    }, React.createElement("textPath", {
      href: `#${id}${i}${j}`,
      startOffset: "50%"
    }, j ? row[j - 1].map(x => `${x.players[0].first} & ${x.players[1].first}`).join("   ·   ") : `Group ${g}`)))));
  })), React.createElement(HlAt, {
    x: 128,
    y: 584,
    w: 160,
    h: 70,
    c: "ti-podium"
  }, (N.teams || []).length, " pairs", s.doublePoints ? React.createElement("br", null) : null, s.doublePoints ? "Double points" : ""), React.createElement(HlFoot, {
    s: s
  }));
}
function Points({
  D,
  s,
  T,
  note
}) {
  return React.createElement(HlPost, {
    kind: "honour",
    label: `${hlNight(s)} night: points earned`
  }, React.createElement(HlSolo, {
    s: s,
    p: T[0],
    x: 136,
    y: 92,
    w: 144,
    h: 168,
    k: .58,
    at: .48,
    className: "ho-face"
  }), React.createElement(HlAt, {
    x: 44,
    y: 266,
    w: 328,
    h: 84,
    c: "ho-one"
  }, React.createElement("small", null, "First chair"), React.createElement(HlFit, null, T[0].name, " ", React.createElement("em", null, "+", T[0].points))), React.createElement(HlAt, {
    x: 56,
    y: 356,
    w: 304,
    h: 272,
    c: "hp-rows ho-rows"
  }, React.createElement(HlTop, {
    T: T.slice(1)
  })), React.createElement(HlFoot, {
    s: s,
    left: note
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[10] = {
  tables: Score,
  bracket: Opera,
  champions: Champs,
  single: Single,
  lineup: Lineup,
  draw: Draw,
  points: Points
};})();