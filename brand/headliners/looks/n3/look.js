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
(window.HL_POSTS = window.HL_POSTS || {})[3] = {
  tables: Boom,
  bracket: Twin
};})();