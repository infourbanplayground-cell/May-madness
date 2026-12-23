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
    up = po.length ? 58 : 0,
    H = po.length ? 56 : 66;
  const plate = (m, t, x, y, w, k, h) => m && React.createElement("div", {
    key: k,
    className: "st-plate",
    style: {
      left: x,
      top: y,
      width: w,
      height: h || H
    }
  }, React.createElement("h4", null, t), ["a", "b"].map(j => React.createElement("div", {
    key: j,
    "data-lose": m.winner && m.winner !== j ? "" : undefined
  }, React.createElement("span", {
    className: "mh-fitline"
  }, (j === "a" ? m.ta : m.tb) ? mhPairName(j === "a" ? m.ta : m.tb) : m[j] || "To come"), React.createElement("b", null, m.winner ? j === "a" ? m.ga : m.gb : ""))));
  const y0 = 104 + up,
    y1 = y0 + H + 10,
    y2 = y1 + H + 18,
    y3 = y2 + H + 16,
    X = [24, 214],
    mid = [113, 303];
  return React.createElement(HlPost, {
    kind: "strings",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("svg", {
    className: "st-strings",
    viewBox: "0 0 416 740",
    fill: "none",
    "aria-hidden": "true"
  }, [0, 1].map(i => [-26, -20, 20, 26].map(o => React.createElement("g", {
    key: i + "" + o
  }, React.createElement("path", {
    d: `M${mid[i] + o} 18 L${mid[i] + o} ${y2 + H - 4} L${208 + (i ? 1 : -1) * 30 + o * .5} ${y3 + 30} L${208 + (i ? 1 : -1) * 18 + o * .3} 722`,
    stroke: "#3a1a08",
    strokeOpacity: ".4",
    strokeWidth: "2",
    transform: "translate(3 4)"
  }), React.createElement("path", {
    d: `M${mid[i] + o} 18 L${mid[i] + o} ${y2 + H - 4} L${208 + (i ? 1 : -1) * 30 + o * .5} ${y3 + 30} L${208 + (i ? 1 : -1) * 18 + o * .3} 722`,
    stroke: "#FBF3DC",
    strokeWidth: "1.6"
  }))))), React.createElement("div", {
    className: "st-head"
  }, React.createElement("div", {
    className: "hp-paint",
    dir: "rtl"
  }, "\u0644\u064A\u0644\u0629 \u062E\u0644\u064A\u062C\u064A\u0629"), React.createElement("small", null, "The knockout, ", mhDay(s.date))), po.map((m, i) => plate(m, `Play-off ${i + 1}`, X[i], 98, 178, "p" + i, 54)), q.map((m, i) => plate(m, `Quarter ${i + 1}`, X[i >> 1], i % 2 ? y1 : y0, 178, i)), sf.map((m, i) => plate(m, `Semi ${i + 1}`, X[i], y2, 178, "s" + i)), K.final && plate(K.final, "The final", 98, y3, 220, "f", 74), C && React.createElement("div", {
    className: "st-win"
  }, React.createElement("small", null, "Champions"), React.createElement("div", {
    className: "mh-fitline"
  }, C.team.players[0].first, " &"), React.createElement("div", {
    className: "mh-fitline"
  }, C.team.players[1].first)), React.createElement(HlFoot, {
    s: s
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[4] = {
  tables: Tapes,
  bracket: Strings
};})();