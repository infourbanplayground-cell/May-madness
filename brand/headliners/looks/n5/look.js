(()=>{function Booth({
  D,
  s,
  N
}) {
  const gs = Object.keys(N.groups || {}),
    done = gs.every(g => N.groups[g].done),
    five = gs.length > 4;
  return React.createElement(HlPost, {
    kind: "booth",
    label: `${hlNight(s)} night: the groups`
  }, React.createElement("div", {
    className: "bo-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "The booth"), React.createElement("small", null, "Fader up, more wins.", React.createElement("br", null), done ? "Faded is out." : "Where it stands.")), React.createElement("div", {
    className: "bo-body",
    "data-n": gs.length
  }, gs.map(g => {
    const G = N.groups[g],
      n = G.standings.length - 1;
    return React.createElement("div", {
      key: g,
      className: "bo-win"
    }, React.createElement("h4", null, "Group ", g), G.standings.map(r => React.createElement("div", {
      key: r.id,
      className: "bo-row",
      "data-out": done && !r.q ? "" : undefined
    }, React.createElement("p", null, five ? React.createElement("span", {
      className: "mh-fitline"
    }, r.players[0].first, " & ", r.players[1].first) : React.createElement(React.Fragment, null, React.createElement("span", {
      className: "mh-fitline"
    }, r.players[0].first, " &"), React.createElement("span", {
      className: "mh-fitline"
    }, r.players[1].first))), React.createElement("span", {
      className: "bo-fd"
    }, React.createElement("i", {
      className: "bo-slot"
    }), React.createElement("i", {
      className: "bo-cap",
      style: {
        left: `${10 + 80 * r.w / n}%`
      }
    })), React.createElement("b", null, r.w))));
  })), React.createElement(HlFoot, {
    s: s
  }));
}
function Bands({
  D,
  s,
  N
}) {
  const K = N.knockout || {},
    C = N.champion,
    q = K.qf || [],
    sf = K.sf || [],
    po = K.po || [];
  const band = (m, c, k) => React.createElement("div", {
    key: k,
    className: "wb-band",
    "data-c": c
  }, React.createElement("span", {
    className: "mh-fitline",
    "data-lose": m && m.winner === "b" ? "" : undefined
  }, m && m.ta ? mhPairName(m.ta) : m && m.a || "To come"), React.createElement("b", null, m && m.winner ? `${m.ga}-${m.gb}` : "v"), React.createElement("span", {
    className: "mh-fitline",
    "data-lose": m && m.winner === "a" ? "" : undefined
  }, m && m.tb ? mhPairName(m.tb) : m && m.b || "To come"));
  return React.createElement(HlPost, {
    kind: "bands",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("div", {
    className: "wb-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s)), React.createElement("small", null, "The knockout", React.createElement("br", null), mhDay(s.date))), React.createElement("div", {
    className: "wb-list",
    "data-po": po.length ? "" : undefined
  }, po.length > 0 && React.createElement("div", {
    className: "wb-round"
  }, React.createElement("h4", null, "Play-offs"), po.map((m, i) => band(m, 4, i))), React.createElement("div", {
    className: "wb-round"
  }, React.createElement("h4", null, "Quarter-finals"), [0, 1, 2, 3].map(i => band(q[i], i, i))), React.createElement("div", {
    className: "wb-round"
  }, React.createElement("h4", null, "Semi-finals"), [0, 1].map(i => band(sf[i], 4 + i, i))), React.createElement("div", {
    className: "wb-round"
  }, React.createElement("h4", null, "The final"), band(K.final, 6, "f"))), React.createElement("div", {
    className: "wb-pass"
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
    kind: "stage",
    label: `Champions: ${mhPairName(C)}`
  }, React.createElement(HlAt, {
    x: 0,
    y: 14,
    w: 416,
    h: 24,
    c: "sg5-top"
  }, "Main stage, ", hlNight(s), " night"), React.createElement(HlDuo, {
    s: s,
    pair: C.players,
    x: 44,
    y: 84,
    w: 328,
    h: 228,
    k: .62,
    at: .52,
    bg: bg,
    className: "led"
  }), React.createElement(HlAt, {
    x: 44,
    y: 306,
    w: 328,
    h: 74,
    c: "sg5-name"
  }, React.createElement(HlFit, null, mhPairName(C)), React.createElement("small", null, hlAlbum(s), ". ", hlVoucher())), React.createElement(HlAt, {
    x: 60,
    y: 384,
    w: 296,
    h: 114,
    c: "hp-rows sg5-rows"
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
  const T = hlTracks(N, t.id),
    W = Array.from({
      length: 58
    }, (_, i) => {
      const m = T[Math.floor(i / 58 * T.length)] || {
        me: 3,
        them: 3
      };
      return 14 + (m.me * 9 + i * 37 % 23) * (.55 + .45 * Math.abs(Math.sin(i * .9)));
    });
  return React.createElement(HlPost, {
    kind: "cdj",
    label: `The single by ${mhPairName(t)}`
  }, React.createElement(HlAt, {
    x: 18,
    y: 28,
    w: 380,
    h: 368,
    c: "cj-screen"
  }, React.createElement(HlDuo, {
    s: s,
    pair: t.players,
    x: 16,
    y: 16,
    w: 346,
    h: 226,
    k: .6,
    at: .52
  }), React.createElement("div", {
    className: "cj-now"
  }, React.createElement("span", null, "Now playing"), React.createElement("b", null, title)), React.createElement("div", {
    className: "cj-wave"
  }, W.map((h, i) => React.createElement("i", {
    key: i,
    style: {
      height: `${Math.min(100, h)}%`
    },
    "data-on": i < 34 ? "" : undefined
  })))), React.createElement(HlAt, {
    x: 18,
    y: 410,
    w: 232,
    h: 232,
    c: "cj-jog"
  }), React.createElement(HlAt, {
    x: 258,
    y: 424,
    w: 140,
    h: 200,
    c: "cj-say"
  }, React.createElement(HlFit, null, t.players[0].first), React.createElement(HlFit, null, "& ", t.players[1].first), React.createElement("small", null, line)), React.createElement(HlFoot, {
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
    kind: "towers",
    label: `${label}: ${mhPairName(m.ta)} v ${mhPairName(m.tb)}`
  }, React.createElement(HlAt, {
    x: 20,
    y: 12,
    w: 376,
    h: 24,
    c: "tw-top"
  }, React.createElement("span", null, label), React.createElement("span", null, hlNight(s), " night")), [m.ta, m.tb].map((t, i) => React.createElement(HlAt, {
    key: i,
    x: 18 + i * 204,
    y: 74,
    w: 176,
    h: 446,
    c: "tw-led"
  }, React.createElement(HlCut, {
    p: t.players[1],
    s: s,
    x: i ? 74 : 102,
    y: 92,
    h: 112
  }), React.createElement(HlCut, {
    p: t.players[0],
    s: s,
    x: i ? 98 : 76,
    y: 232,
    h: 126
  }), React.createElement("div", {
    className: "tw-name",
    "data-i": i
  }, React.createElement(HlFit, null, t.players[0].first), React.createElement(HlFit, null, "& ", t.players[1].first)))), React.createElement(HlAt, {
    x: 148,
    y: 526,
    w: 120,
    h: 74,
    c: "tw-score"
  }, score), next && React.createElement(HlAt, {
    x: m.winner === "a" ? 14 : 270,
    y: 540,
    w: 132,
    h: 44,
    c: "tw-next"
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
    kind: "times",
    label: `${hlNight(s)} night: the draw`
  }, React.createElement(HlAt, {
    x: 14,
    y: 22,
    w: 388,
    h: 652,
    c: "tt"
  }, React.createElement("div", {
    className: "tt-hole"
  }), React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s)), React.createElement("small", null, (N.teams || []).length, " pairs, ", gs.length, " stages. ", mhDay(s.date), ", ", s.time), React.createElement("div", {
    className: "tt-grid",
    style: {
      gridTemplateColumns: `repeat(${gs.length}, minmax(0, 1fr))`
    }
  }, gs.map(([g, L], i) => React.createElement("div", {
    key: g,
    "data-c": i
  }, React.createElement("h4", null, g), L.map((r, j) => React.createElement("p", {
    key: r.id,
    style: {
      flexGrow: [1.25, .9, 1.1, 1][(j + i) % 4]
    }
  }, React.createElement("span", {
    className: "mh-fitline"
  }, r.players[0].first), React.createElement("em", null, "+"), React.createElement("span", {
    className: "mh-fitline"
  }, r.players[1].first)))))), React.createElement("div", {
    className: "tt-fold"
  })), React.createElement(HlFoot, {
    s: s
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
    kind: "eq",
    label: `${hlNight(s)} night: points earned`
  }, React.createElement(HlAt, {
    x: 20,
    y: 24,
    w: 376,
    h: 92,
    c: "eq-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "Levels"), React.createElement("small", null, "Points from", React.createElement("br", null), hlNight(s), " night")), React.createElement(HlAt, {
    x: 10,
    y: 116,
    w: 396,
    h: 562,
    c: "eq-cols"
  }, T.map(p => {
    const n = Math.max(4, Math.round(17 * p.points / max));
    return React.createElement("div", {
      key: p.id
    }, React.createElement("b", null, "+", p.points), React.createElement("span", {
      className: "eq-face"
    }, React.createElement(HlCut, {
      p: p,
      s: s,
      x: 24,
      y: 26,
      h: 42
    })), Array.from({
      length: n
    }, (_, i) => React.createElement("i", {
      key: i,
      "data-t": i ? "n" : "c"
    })), React.createElement("small", null, p.first || p.name.split(" ")[0]));
  })), React.createElement(HlFoot, {
    s: s,
    left: "Streak bonus not included."
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[5] = {
  tables: Booth,
  bracket: Bands,
  champions: Champs,
  single: Single,
  lineup: Lineup,
  draw: Draw,
  points: Points
};})();