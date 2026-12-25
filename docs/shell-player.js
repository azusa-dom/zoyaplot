// One state drives the model, the scientific plots and the review controls.
(() => {
  'use strict';
  const root = document.querySelector('#shell-player');
  if (!root || !window.ZoyaShell || !window.zoyaShellPlots || !window.zoyaMeshRenderer) return;
  const $ = selector => root.querySelector(selector);
  const mesh = $('#shell-mesh'), charts = $('#shell-charts'), stage = $('.shell-stage');
  const time = $('#shell-time'), run = $('#shell-play'), playLabel = run.querySelector('span');
  const home = root.parentElement, dialog = document.querySelector('#shell-dialog');
  const wide = $('#shell-expand');
  const arcButtons = [...root.querySelectorAll('[data-arc]')];
  const state = {percent:0, yaw:0, pitch:21, arc:60, angle:0};
  const stops = [...document.querySelectorAll('[data-time]')];
  let last = {}, images, frame = 0, enabled = false, playing = false, start = 0;
  let renderer, plots;
  try {
    renderer = window.zoyaMeshRenderer(mesh);
    plots = window.zoyaShellPlots(charts);
  } catch (error) {
    console.warn('Interactive renderer unavailable. Keeping paper view.',error);
    return;
  }
  function size(canvas,w,h) {
    const changed=canvas.width!==w || canvas.height!==h;
    if (changed) { canvas.width=w; canvas.height=h; }
    return changed;
  }
  function paint(now) {
    frame=0;
    if (!enabled || !stage.clientWidth) return;
    if (playing) state.percent=Math.floor(((now-start+12000)%12000)/12)/10;
    const ratio=Math.max(1,Math.min(2.5, stage.clientWidth*window.devicePixelRatio/1000));
    const resized=size(charts,Math.round(1000*ratio),Math.round(720*ratio));
    const meshRatio=Math.max(1.45,ratio);
    const shapeResized=size(mesh,Math.round(656*meshRatio),Math.round(188*meshRatio));
    const phases=[0,20,40,60].map(d=>Math.round(((state.percent+d)%100)*10)/1000);
    const changed=state.percent!==last.percent;
    if (changed || state.arc!==last.arc) {
      images=phases.map(t=>window.ZoyaShell.snapshot(t,state.arc));
      time.value=state.percent;
      if (!last.percent || last.percent%20===0 || state.percent%20===0) {
        stops.forEach(el=>el.setAttribute('aria-pressed',String(+el.dataset.time===state.percent%100)));
      }
      time.style.setProperty('--fill',state.percent+'%');
      $('#shell-percent').textContent=state.percent.toFixed(1)+'%';
      time.setAttribute('aria-valuetext','首列 '+state.percent+'%');
      $('#shell-rms').textContent=images[0].rms.toFixed(3)+' mm';
      $('#shell-phases').textContent=phases.map(t=>Math.round(t*1000)/10+'%').join('、');
      $('#shell-values').textContent=images.map(s=>s.rms.toFixed(3)).join('、');
    }
    if (changed) renderer.update(phases);
    if (changed || shapeResized || last.pitch!==state.pitch || last.yaw!==state.yaw) {
      renderer.draw(state.yaw,state.pitch);
    }
    if (changed || resized || last.arc!==state.arc || last.angle!==state.angle) {
      plots(images,state.arc,state.angle);
      $('#shell-angle').textContent=state.angle+'°';
      $('#shell-probe').style.setProperty('--fill', (state.angle+180)/3.6+'%');
    }
    last={...state};
    if (playing) schedule();
  }
  function schedule() {
    if (!frame && enabled) frame=requestAnimationFrame(paint);
  }
  function playback(next) {
    playing=next;
    if (playing) start=performance.now()-state.percent*120;
    playLabel.textContent=playing?'暂停':'播放';
    run.setAttribute('aria-pressed',String(playing));
    schedule();
  }
  function setTime(percent) {
    playback(false);
    state.percent=Math.round(Math.max(0,Math.min(100,percent))*10)/10;
    schedule();
  }
  run.onclick=()=>playback(!playing);
  time.oninput=()=>setTime(+time.value);
  function arc(width) {
    state.arc=width;
    arcButtons.forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.arc===width)));
    schedule();
  }
  arcButtons.forEach(b=>b.onclick=()=>arc(+b.dataset.arc));
  function rotate(yaw,pitch) {
    state.yaw=yaw%360;
    state.pitch=Math.max(-90,Math.min(90,pitch));
    schedule();
  }
  function resetView() { rotate(0,21); }
  mesh.ondblclick=resetView;
  $('#shell-reset').onclick=()=>{
    setAngle(0);
    setTime(0); resetView(); arc(60);
  };
  mesh.onkeydown=e=>{
    const step=e.shiftKey?20:5;
    switch (e.key) {
      case 'ArrowLeft': rotate(state.yaw-step,state.pitch); break;
      case 'ArrowRight': rotate(state.yaw+step,state.pitch); break;
      case 'ArrowUp': rotate(state.yaw,state.pitch+step); break;
      case 'ArrowDown': rotate(state.yaw,state.pitch-step); break;
      case 'Home': resetView(); break;
      default: return;
    }
    e.preventDefault();
  };
  // Capture keeps a drag continuous even after the pointer leaves a small plot.
  function drag(el,begin) {
    let move, pointer;
    el.onpointerdown=e=>{
      if (!e.isPrimary || e.button!==0) return;
      move=begin(e,el.getBoundingClientRect());
      if (!move) return;
      pointer=e.pointerId;
      el.setPointerCapture(pointer);
      el.classList.add('dragging');
      move(e);
    };
    el.onpointermove=e=>{if(e.pointerId===pointer && move) move(e);};
    el.onlostpointercapture=el.onpointercancel=()=>{
      pointer=undefined; move=null; el.classList.remove('dragging');
    };
  }
  drag(mesh,(first,r)=>{
    const {yaw,pitch}=state, speed=200/r.height;
    return e=>rotate(yaw+(e.clientX-first.clientX)*speed,pitch+(e.clientY-first.clientY)*speed);
  });
  root.querySelectorAll('[data-scrub]').forEach(el=>{
    drag(el,(_,r)=>e=>setTime(100*(e.clientX-r.left)/r.width));
  });
  function setAngle(a) {
    state.angle=Math.max(-180,Math.min(180,Math.round(a)));
    $('#shell-probe').value=state.angle;
    schedule();
  }
  $('#shell-probe').oninput=e=>setAngle(+e.target.value);
  root.querySelectorAll('[data-transect]').forEach(el=>{
    drag(el,(first,r)=>{
      const x0=(first.clientX-r.left)/r.width*614;
      const col=Math.min(3,Math.max(0,Math.floor((x0+5)/156)));
      return e=>setAngle(360*((e.clientX-r.left)*614/r.width-col*156)/146-180);
    });
  });
  wide.onclick=()=>{
    if (dialog.open) { dialog.close(); return; }
    dialog.append(root);
    dialog.showModal();
    wide.textContent='收起';
    wide.focus();
    schedule();
  };
  dialog.onclose=()=>{
    home.append(root); wide.textContent='放大';
    schedule(); wide.focus({preventScroll:true});
  };
  if (!dialog.showModal) wide.hidden=true;
  mesh.addEventListener('webglcontextlost',e=>{e.preventDefault();playback(false);});
  mesh.addEventListener('webglcontextrestored',()=>{
    renderer=window.zoyaMeshRenderer(mesh);last={};schedule();
  });
  new ResizeObserver(schedule).observe(stage);
  document.addEventListener('visibilitychange',()=>{if(document.hidden) playback(false);});
  new IntersectionObserver(([entry])=>{
    if (!entry.isIntersecting && playing && !dialog.open) playback(false);
  }).observe(root);
  window.zoyaLab = {
    seek:setTime,
    show(active) {
      if (!active) playback(false);
      enabled=active;
      home.hidden=!active;
      if (active) {last={};schedule();}
    }
  };
})();
