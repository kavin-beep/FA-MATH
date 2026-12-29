// Live link between Python and the engine: current numbers go out to the header, the logo and the machines, and what
// a visitor does to a machine (raises the pistons, tilts the plank, rolls the die) comes back as new control values.
// A change stays on the waiting list until Python reports the same value. Changes made in quick succession travel
// together, so a second one cannot wipe out the first.
export default function (component) {
  const { data, setTriggerValue } = component;
  const go = (n) => {
    const I = window.__wv;
    if (!I) { if (n < 100) setTimeout(() => go(n + 1), 60); return; }
    const wait = (I.wait = I.wait || {}), d = data || {};
    const post = () => setTriggerValue('set', { ...wait });
    I.send = (o) => { Object.assign(wait, o); I.again = 0; clearTimeout(I.late); post(); };
    clearTimeout(I.late);
    Object.keys(wait).forEach((k) => { if (d[k] === undefined || Math.abs(d[k] - wait[k]) < 0.006) delete wait[k]; });
    I.setState(d);
    if (Object.keys(wait).length) I.late = setTimeout(() => {
      I.again = (I.again || 0) + 1;
      if (I.again <= 2) { post(); return; }
      Object.keys(wait).forEach((k) => delete wait[k]); I.setState(d); // give up and show what Python has
    }, 1200);
  };
  go(0);
}
