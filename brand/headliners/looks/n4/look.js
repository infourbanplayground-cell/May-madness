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
(window.HL_POSTS = window.HL_POSTS || {})[4] = {
  tables: Tapes,
  bracket: Strings
};})();