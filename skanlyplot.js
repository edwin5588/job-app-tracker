function renderSkanlyPlot(elementId, apps, statusColors) {
  const accounts = [...new Set(apps.map(a => a.account))];
  const statuses = Object.keys(statusColors).filter(s => apps.some(a => a.status === s));
  const labels = accounts.concat(statuses);
  const colors = accounts.map(() => '#111').concat(statuses.map(s => statusColors[s].fg));

  const source = [], target = [], value = [], linkColor = [];
  accounts.forEach((acc, ai) => {
    statuses.forEach((st, si) => {
      const v = apps.filter(a => a.account === acc && a.status === st).length;
      if (!v) return;
      source.push(ai);
      target.push(accounts.length + si);
      value.push(v);
      linkColor.push(statusColors[st].bg);
    });
  });

  const data = [{
    type: 'sankey',
    orientation: 'h',
    node: {
      pad: 16,
      thickness: 12,
      line: { color: 'white', width: 0 },
      label: labels,
      color: colors,
    },
    link: { source, target, value, color: linkColor },
  }];

  const layout = {
    font: { size: 12, family: 'Helvetica, Arial, sans-serif', color: '#111' },
    margin: { l: 10, r: 10, t: 10, b: 10 },
  };

  Plotly.newPlot(elementId, data, layout, { displayModeBar: false, responsive: true });
}
