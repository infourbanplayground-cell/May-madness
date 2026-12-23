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
      "data-lose": w === "b" ? "" : undefined
    }, m.ta ? mhPairName(m.ta) : m.a || "To come"), React.createElement("b", null, w ? `${m.ga}-${m.gb}` : "v"), React.createElement("span", {
      "data-lose": w === "a" ? "" : undefined
    }, m.tb ? mhPairName(m.tb) : m.b || "To come"));
  };
  const side = (n, a, b) => React.createElement("div", {
    className: "lb-side"
  }, React.createElement("h4", null, "Side ", n), a.map(row), b && React.createElement(React.Fragment, null, React.createElement("small", null, "Semi-final"), row(b, "s")));
  return React.createElement(HlPost, {
    kind: "label",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("svg", {
    className: "lb-disc",
    viewBox: "0 0 416 740",
    "aria-hidden": "true"
  }, Array.from({
    length: 26
  }, (_, i) => React.createElement("circle", {
    key: i,
    cx: "208",
    cy: "360",
    r: 296 + i * 8,
    fill: "none",
    stroke: "#fff",
    strokeOpacity: i % 5 ? .07 : .2
  })), React.createElement("path", {
    d: "M208 360 L420 -60 L520 60Z M208 360 L-4 780 L-104 660Z",
    fill: "#fff",
    opacity: ".1"
  }), React.createElement("circle", {
    cx: "208",
    cy: "360",
    r: "288",
    fill: "#F2541B"
  }), React.createElement("circle", {
    cx: "208",
    cy: "360",
    r: "280",
    fill: "none",
    stroke: "#FFE9C2",
    strokeWidth: "2"
  }), React.createElement("circle", {
    cx: "208",
    cy: "360",
    r: "13",
    fill: "#14060B"
  })), React.createElement("div", {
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
(window.HL_POSTS = window.HL_POSTS || {})[2] = {
  tables: Juke,
  bracket: Label
};})();