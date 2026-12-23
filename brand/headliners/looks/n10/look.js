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
(window.HL_POSTS = window.HL_POSTS || {})[10] = {
  tables: Score,
  bracket: Opera
};})();