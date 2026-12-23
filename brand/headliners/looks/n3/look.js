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
    po = K.po || [],
    up = po.length ? 78 : 0;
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
  const H = po.length ? 80 : 98,
    y = i => 104 + up + i * (H + 9),
    sy = i => y(i * 2) + (H + 9) / 2,
    fy = y(4) + 8,
    fh = po.length ? 92 : 108;
  const cable = (x1, y1, x2, y2, c, k) => React.createElement("g", {
    key: k
  }, React.createElement("path", {
    d: `M${x1} ${y1} C${x1 + 34} ${y1 + 16} ${x2 - 34} ${y2 + 16} ${x2} ${y2}`,
    stroke: "#000",
    strokeOpacity: ".3",
    strokeWidth: "6",
    transform: "translate(2 5)"
  }), React.createElement("path", {
    d: `M${x1} ${y1} C${x1 + 34} ${y1 + 16} ${x2 - 34} ${y2 + 16} ${x2} ${y2}`,
    stroke: c,
    strokeWidth: "5"
  }), [[x1, y1], [x2, y2]].map(([a, b], i) => React.createElement("circle", {
    key: i,
    cx: a,
    cy: b,
    r: "6",
    fill: "#1C1C1E",
    stroke: c,
    strokeWidth: "2.5"
  })));
  return React.createElement(HlPost, {
    kind: "patch",
    label: `${hlNight(s)} night: the knockout`
  }, React.createElement("div", {
    className: "bt-head"
  }, React.createElement("div", {
    className: "hp-paint"
  }, hlNight(s)), React.createElement("small", null, "The knockout, ", mhDay(s.date))), po.map((m, i) => scr(m, `Play-off ${i + 1}`, 14 + i * 197, 98, 191, 72, "p" + i)), q.map((m, i) => scr(m, `Quarter ${i + 1}`, 14, y(i), 180, H, i)), sf.map((m, i) => scr(m, `Semi ${i + 1}`, 222, sy(i), 180, H, "s" + i)), K.final && scr(K.final, "The final", 14, fy, C ? 206 : 388, fh, "f"), C && React.createElement("div", {
    className: "pt-pad",
    style: {
      left: 226,
      top: fy,
      width: 176,
      height: fh
    }
  }, React.createElement("small", null, "Champions"), React.createElement("div", {
    className: "mh-fitline"
  }, C.team.players[0].first, " &"), React.createElement("div", {
    className: "mh-fitline"
  }, C.team.players[1].first)), React.createElement("svg", {
    className: "pt-wires",
    "data-under": "",
    viewBox: "0 0 416 740",
    fill: "none",
    strokeLinecap: "round",
    "aria-hidden": "true"
  }, K.final && sf.map((m, i) => React.createElement("g", {
    key: "w" + i
  }, [["#000", 6, 4, .3], [["#2E8C82", "#E4382B"][i], 5, 0, 1]].map(([c, w, o, a], j) => React.createElement("path", {
    key: j,
    transform: `translate(${o / 2} ${o})`,
    d: `M${398 - i * 0} ${sy(i) + H * .5} C${i ? 424 : 436} ${sy(i) + H} ${i ? 420 : 416} ${fy - 30} ${i ? 214 : 170} ${fy - 1}`,
    stroke: c,
    strokeOpacity: a,
    strokeWidth: w
  })), React.createElement("circle", {
    cx: "398",
    cy: sy(i) + H * .5,
    r: "6",
    fill: "#1C1C1E",
    stroke: ["#2E8C82", "#E4382B"][i],
    strokeWidth: "2.5"
  }), React.createElement("circle", {
    cx: i ? 214 : 170,
    cy: fy - 1,
    r: "6",
    fill: "#1C1C1E",
    stroke: ["#2E8C82", "#E4382B"][i],
    strokeWidth: "2.5"
  })))), React.createElement("svg", {
    className: "pt-wires",
    viewBox: "0 0 416 740",
    fill: "none",
    strokeLinecap: "round",
    "aria-hidden": "true"
  }, q.map((m, i) => cable(190, y(i) + H * .5, 228, sy(i >> 1) + H * (i % 2 ? .72 : .34), ["#E4382B", "#F2EFE6", "#F2B21B", "#2E8C82"][i], i))), React.createElement(HlFoot, {
    s: s
  }));
}
(window.HL_POSTS = window.HL_POSTS || {})[3] = {
  tables: Pattern,
  bracket: Patch
};})();