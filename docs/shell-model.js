// Browser counterpart of examples/gallery/wave.py. Angles and window widths
// use degrees, phase is a fraction of one cycle, and distances are in mm.
(() => {
  'use strict';
  const rad = Math.PI / 180;
  const {cos, sin, exp} = Math;
  function gain(order, width) {
    const x = order * width * rad / 2;
    return x === 0 ? 1 : sin(x) / x;
  }
  function basis(degrees) {
    const a = degrees * rad;
    return [cos(2*a), sin(2*a), cos(3*a), sin(3*a), cos(5*a), sin(5*a)];
  }
  const angles = Array.from({length:361}, (_,i) => basis(i - 180));

  // Factor the angle out of each harmonic so 360 samples share one row evaluation.
  function row(t, h) {
    const p = t * 2 * Math.PI;
    const x = 1.7 * (h - 0.5) - p;
    const a = 2.7 * (0.8 + 0.2*cos(p));
    const b = 1.4 * (0.7 + 0.3*cos(2*p - 0.5));
    const c = 1.15 * (0.2 + 0.8*exp(-(((h - 0.5 - 0.26*sin(p))/0.30)**2)));
    const z = 5*x + 1.65*sin(6*h + p) - 2*p;
    return [a*cos(2*x), -a*sin(2*x), b*sin(3*x+p), b*cos(3*x+p), c*cos(z), -c*sin(z)];
  }
  function filtered(r, width) {
    const a = gain(2,width), b = gain(3,width), c = gain(5,width);
    return [a*r[0], a*r[1], b*r[2], b*r[3], c*r[4], c*r[5]];
  }
  function value(r, k) {
    return r[0]*k[0] + r[1]*k[1] + r[2]*k[2] + r[3]*k[3] + r[4]*k[4] + r[5]*k[5];
  }
  function snapshot(t, width) {
    const error = new Float32Array(101*360);
    const field = new Float64Array(361);
    const mean = new Float64Array(361);
    let sum = 0;
    for (let h=0; h<=100; h++) {
      const r = row(t, h/100), s = filtered(r,width);
      const diff = s.map((v,i) => v - r[i]);
      for (let j=0; j<360; j++) {
        const v = value(diff,angles[j]);
        error[(100-h)*360+j] = v;
        sum += v*v;
      }
      if (h === 50) {
        for (let j=0; j<=360; j++) {
          field[j] = value(r, angles[j]);
          mean[j] = value(s, angles[j]);
        }
      }
    }
    return {t, field, mean, error, rms:Math.sqrt(sum/error.length)};
  }

  // No flat sprites. Each frame deforms 72 × 36 quads on a periodic shell.
  const rings = Array.from({length:73}, (_,j) => {
    const a = (j*5-180)*rad;
    return [sin(a), -cos(a)];
  });
  function surface(t) {
    const vertices = new Float32Array(73*37*4);
    for (let i=0; i<=36; i++) {
      const h = i/36, r = row(t,h);
      const base = 29*Math.sqrt(1-(0.96*(1-h))**2);
      for (let j=0; j<=72; j++) {
        const u = value(r, angles[5*j]), m = 4*(i*73+j);
        vertices[m] = (base+u)*rings[j][0];
        vertices[m+1] = (base+u)*rings[j][1];
        vertices[m+2] = 62*(h-0.54);
        vertices[m+3] = u;
      }
    }
    return vertices;
  }
  // Same seven stops and 256 entries as THEME.cmap('div') in the paper exports.
  const stops = [0x163c77,0x286eb1,0x88b5df,0xfafafb,0xefa5ad,0xc02f42,0x8b1937];
  const palette = Array.from({length:256}, (_,i) => {
    const x = i*6/255, j = Math.min(5, Math.floor(x));
    return [16,8,0].map(shift => Math.round(((stops[j]>>shift)&255)*(1-x+j) +
      ((stops[j+1]>>shift)&255)*(x-j)));
  });
  function colour(v, max) {
    return palette[Math.max(0,Math.min(255,Math.floor((v/max+1)*128)))];
  }
  const model = {gain, angles, row, filtered, value, snapshot, surface, colour, palette};
  if (typeof module !== 'undefined' && module.exports) module.exports = model;
  else window.ZoyaShell = model;
})();
