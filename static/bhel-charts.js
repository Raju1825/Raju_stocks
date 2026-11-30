function drawChart(id, rows, series, bars) {
  const svg = document.getElementById(id);
  const add = (tag, attrs, text) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
    if (text !== undefined) node.textContent = text;
    svg.append(node);
    return node;
  };
  const values = rows.flatMap(row => series.map(([key]) => row[key])).filter(Number.isFinite);
  const low = bars ? 0 : Math.min(...values);
  const high = Math.max(...values);
  const x = i => 95 + (i + 0.5) * 650 / rows.length;
  const y = value => high === low ? (bars ? 180 : 100) : 180 - (value - low) * 160 / (high - low);
  for (const value of new Set([low, high])) {
    add("text", {x: 88, y: y(value), "text-anchor": "end"}, value.toLocaleString("en-IN"));
    add("line", {x1: 95, x2: 745, y1: y(value), y2: y(value), stroke: "#ddd"});
  }
  add("text", {x: 95, y: 210}, rows[0].date);
  add("text", {x: 745, y: 210, "text-anchor": "end"}, rows[rows.length - 1].date);
  for (const [key, color] of series) {
    const points = [];
    rows.forEach((row, i) => {
      if (!Number.isFinite(row[key])) return;
      const px = x(i), py = y(row[key]);
      if (bars) {
        add("line", {x1: px, x2: px, y1: 180, y2: py, stroke: color,
          "stroke-width": Math.min(20, 500 / rows.length)});
      } else {
        points.push([px, py]);
      }
    });
    if (points.length === 1) add("circle", {cx: points[0][0], cy: points[0][1], r: 3, fill: color});
    if (points.length > 1) add("polyline", {points: points.join(" "), stroke: color, fill: "none", "stroke-width": 2});
  }
}

async function loadHistory() {
  const status = document.getElementById("history-status");
  try {
    const response = await fetch(document.getElementById("history").dataset.url);
    if (!response.ok) throw new Error(`Trading history: HTTP ${response.status}`);
    const rows = await response.json();
    if (!rows.length) throw new Error("No trading sessions");
    drawChart("price-chart", rows, [["close", "#1766ab"], ["sma20", "#ab5100"], ["sma50", "#763c9b"]], false);
    drawChart("volume-chart", rows, [["volume", "#1766ab"]], true);
    document.getElementById("charts").hidden = false;
    status.textContent = `${rows.length} sessions through ${rows[rows.length - 1].date}. Each average starts only after its full window.`;
  } catch (error) {
    console.error(error);
    status.textContent = "Trading history unavailable. Charts and moving averages cannot be displayed. Refresh to retry.";
  }
}

loadHistory();
