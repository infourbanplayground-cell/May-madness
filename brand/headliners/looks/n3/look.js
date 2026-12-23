(()=>{const first = r => `${r.players[0].first} & ${r.players[1].first}`;
function Pattern({
  D,
  s,
  N
}) {
  const gs = Object.keys(N.groups || {}),
    done = gs.every(g => N.groups[g].done);
  return React.createElement(HlPost, {
    kind: "beat",
    label: `${hlNight(s)} night: the groups`
  }, React.createElement("div", {
    className: "bt-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, "The beat"), React.createElement("small", null, done ? "A red pad is a win. Faded is out." : "A red pad is a win")), React.createElement("div", {
    className: "bt-body"
  }, gs.map(g => {
    const G = N.groups[g],
      n = G.standings.length - 1;
    return React.createElement("div", {
      key: g,
      className: "bt-screen"
    }, React.createElement("h4", null, g), React.createElement("div", null, G.standings.map(r => React.createElement("div", {
      key: r.id,
      className: "bt-row",
      "data-out": done && !r.q ? "" : undefined
    }, React.createElement("p", null, React.createElement("span", {
      className: "mh-fitline"
    }, first(r))), React.createElement("span", {
      className: "bt-pads"
    }, Array.from({
      length: n
    }, (_, i) => React.createElement("i", {
      key: i,
      "data-on": i < r.w ? "" : undefined
    })))))));
  })), React.createElement(HlFoot, {
    s: s
  }));
}
function Patch({
  D,
  s,
  N
}) {
  const K = N.knockout || {},
    C = N.champion,
    q = K.qf || [],
    sf = K.sf || [],
    po = K.po || [];
  const scr = (m, t, x, y, w, h, key) => m && React.createElement("div", {
    key: key,
    className: "pt-screen",
    style: {
      left: x,
      top: y,
      width: w,
      height: h
    }
  }, React.createElement("h4", null, t), ["a", "b"].map(k => React.createElement("div", {
    key: k,
    "data-lose": m.winner && m.winner !== k ? "" : undefined
  }, React.createElement("span", {
    className: "mh-fitline"
  }, (k === "a" ? m.ta : m.tb) ? mhPairName(k === "a" ? m.ta : m.tb) : m[k] || "To come"), React.createElement("b", null, m.winner ? k === "a" ? m.ga : m.gb : ""))));
  const say = (a, b, i) => React.createElement("div", {
    key: "t" + i,
    className: "pt-screen pt-say",
    style: {
      left: 14 + i * 198,
      top: 92,
      width: 190,
      height: 54
    }
  }, React.createElement("h4", null, a), React.createElement("p", null, b));
  return React.createElement(HlPost, {
    kind: "patch",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("div", {
    className: "bt-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s)), React.createElement("small", null, "The knockout, ", mhDay(s.date))), po.length ? po.map((m, i) => scr(m, `Play-off ${i + 1}`, 14 + i * 198, 92, 190, 54, "p" + i)) : [say("Pairs", (N.teams || []).length || 16, 0), say("One album", "One night", 1)], q.map((m, i) => scr(m, `Quarter ${i + 1}`, 12, 158 + i * 96, 176, 86, i)), sf.map((m, i) => scr(m, `Semi ${i + 1}`, 230, 206 + i * 192, 166, 86, "s" + i)), K.final && scr(K.final, "The final", 12, 572, 214, 98, "f"), React.createElement("div", {
    className: "pt-pad"
  }, React.createElement("small", null, "Champions"), C ? React.createElement(React.Fragment, null, React.createElement("div", {
    className: "mh-fitline"
  }, C.team.players[0].first, " &"), React.createElement("div", {
    className: "mh-fitline"
  }, C.team.players[1].first)) : React.createElement("div", null, "?")), React.createElement(HlFoot, {
    s: s
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[3] = {
  tables: Pattern,
  bracket: Patch
};})();