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
(window.HL_POSTS = window.HL_POSTS || {})[5] = {
  tables: Booth,
  bracket: Bands
};})();