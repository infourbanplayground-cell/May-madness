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
(window.HL_POSTS = window.HL_POSTS || {})[6] = {
  tables: Sign,
  bracket: Piano
};})();