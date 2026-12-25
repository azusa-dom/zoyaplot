// Shared orthographic camera for four meshes. The renderers consume the same vertices.
(() => {
  'use strict';
  const {surface, colour} = window.ZoyaShell;
  const W = 656, H = 188, unit = Math.PI/180;
  const cells = [];
  for (let h=0; h<36; h++) {
    for (let j=0; j<72; j++) {
      const a = 4*(73*h+j);
      cells.push([a,a+4,a+296,a+292]);
    }
  }
  function camera(yaw, pitch) {
    const c = Math.cos(yaw*unit), s = Math.sin(yaw*unit);
    const e = Math.sin(pitch*unit), b = Math.cos(pitch*unit);
    const r = Math.sin(-14*unit), k = Math.cos(-14*unit);
    // Column-major rotation matrix. Positive z is nearer the observer.
    return [k*c-r*e*s,r*c+k*e*s,-b*s, -k*s-r*e*c,-r*s+k*e*c,-b*c, -r*b,k*b,e];
  }
  function faceColour(v, q) {
    return colour((v[q[0]+3]+v[q[1]+3]+v[q[2]+3]+v[q[3]+3])/4, 5.5);
  }

  function hardware(gl) {
    const program = gl.createProgram();
    function attach(type, source) {
      const shader = gl.createShader(type);
      gl.shaderSource(shader,source);
      gl.compileShader(shader);
      if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
      gl.attachShader(program,shader);
      gl.deleteShader(shader);
    }
    attach(gl.VERTEX_SHADER,`#version 300 es
      layout(location=0) in vec3 pos;
      layout(location=1) in vec3 colour;
      layout(location=2) in float column;
      layout(location=3) in vec2 cell;
      uniform mat3 camera;
      uniform float offset;
      out vec2 edge;
      flat out vec3 ink;
      void main(){
        vec3 p = camera * pos;
        vec2 centre = vec2((column - 1.5) * 164.0, -1.0);
        vec2 pt = centre + 2.02 * (p.xy - vec2(offset,0.0));
        gl_Position = vec4(pt / vec2(328.0,94.0), -p.z / 60.0, 1.0);
        edge = cell;
        ink = colour/255.0;
      }`);
    attach(gl.FRAGMENT_SHADER,`#version 300 es
      precision highp float;
      in vec2 edge;
      flat in vec3 ink;
      uniform float scaledUnit;
      out vec4 pixel;
      void main(){
        vec2 d = min(edge, vec2(1.0)-edge) / max(fwidth(edge), vec2(0.00001));
        float outline = 1.0-smoothstep(0.0,0.53*scaledUnit+0.31,min(d.x,d.y));
        pixel = vec4(mix(ink,vec3(0.064,0.09,0.12),outline*0.40),1.0);
      }`);
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
    gl.useProgram(program);
    const rotation = gl.getUniformLocation(program,'camera');
    const zoom = gl.getUniformLocation(program,'scaledUnit');
    const offset = gl.getUniformLocation(program,'offset');
    gl.enable(gl.DEPTH_TEST);
    gl.clearColor(1,1,1,1);
    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    // Give all four vertices of each quad a constant colour, matching the paper mesh.
    const stride = 9, data = new Float32Array(cells.length*4*4*stride);
    const index = new Uint16Array(cells.length*4*6);
    for (let i=0; i<cells.length*4; i++) {
      const a = 4*i;
      index.set([a,a+1,a+2,a,a+2,a+3],6*i);
      for (let j=0; j<4; j++) {
        const m = (a+j)*stride;
        data[m+6] = Math.floor(i/cells.length);
        data[m+7] = +(j===1 || j===2);
        data[m+8] = +(j>=2);
      }
    }
    gl.bufferData(gl.ARRAY_BUFFER,data.byteLength,gl.DYNAMIC_DRAW);
    for (const [i,n,start] of [[0,3,0],[1,3,3],[2,1,6],[3,2,7]]) {
      gl.enableVertexAttribArray(i);
      gl.vertexAttribPointer(i,n,gl.FLOAT,false,stride*4,start*4);
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,gl.createBuffer());
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,index,gl.STATIC_DRAW);
    return {
      update(phases) {
        let m = 0;
        for (const t of phases) {
          const v = surface(t);
          for (const q of cells) {
            const rgb = faceColour(v,q);
            for (const a of q) {
              data[m] = v[a]; data[m+1] = v[a+1]; data[m+2] = v[a+2];
              data[m+3] = rgb[0]; data[m+4] = rgb[1]; data[m+5] = rgb[2];
              m += stride;
            }
          }
        }
        gl.bufferSubData(gl.ARRAY_BUFFER,0,data);
      },
      draw(yaw, pitch) {
        gl.viewport(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight);
        gl.uniformMatrix3fv(rotation,false,camera(yaw,pitch));
        gl.uniform1f(zoom,gl.drawingBufferWidth/W);
        gl.uniform1f(offset,5*Math.cos(pitch*unit));
        gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
        gl.drawElements(gl.TRIANGLES,index.length,gl.UNSIGNED_SHORT,0);
      }
    };
  }

  // A projected, depth-sorted mesh also works when WebGL is disabled.
  function software(canvas) {
    const ctx = canvas.getContext('2d');
    const colours = new Map(window.ZoyaShell.palette.map(rgb => [rgb,'rgb('+rgb.join(',')+')']));
    let shells;
    return {
      update(phases) { shells = phases.map(surface); },
      draw(yaw,pitch) {
        const m = camera(yaw,pitch);
        ctx.setTransform(canvas.width/W,0,0,canvas.height/H,0,0);
        ctx.fillStyle = 'white';
        ctx.fillRect(0,0,W,H);
        ctx.lineWidth = .82;
        ctx.strokeStyle = 'rgba(17,23,30,.34)';
        shells.forEach((v, col) => {
          const pos = new Float32Array(v.length);
          for (let j=0; j<v.length; j+=4) {
            const x=v[j], y=v[j+1], z=v[j+2];
            pos[j] = 82+164*col+2.02*(m[0]*x+m[3]*y+m[6]*z-5*Math.cos(pitch*unit));
            pos[j+1] = 95-2.02*(m[1]*x+m[4]*y+m[7]*z);
            pos[j+2] = m[2]*x+m[5]*y+m[8]*z;
          }
          const faces = cells.map(q => ({q, d:pos[q[0]+2]+pos[q[1]+2]+pos[q[2]+2]+pos[q[3]+2]}));
          faces.sort((a,b) => a.d-b.d);
          for (const {q} of faces) {
            ctx.beginPath();
            for (const j of q) ctx.lineTo(pos[j],pos[j+1]);
            ctx.closePath();
            ctx.fillStyle = colours.get(faceColour(v,q));
            ctx.fill();
            ctx.stroke();
          }
        });
      }
    };
  }

  window.zoyaMeshRenderer = canvas => {
    const gl = canvas.getContext('webgl2',{alpha:false, antialias:true, depth:true});
    if (!gl) {
      canvas.dataset.engine = 'canvas';
      return software(canvas);
    }
    const renderer = hardware(gl);
    canvas.dataset.engine = 'webgl2';
    return renderer;
  };
})();
