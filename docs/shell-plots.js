// All plot coordinates use the same 1000 × 720 drawing space, including hit testing.
(() => {
  'use strict';
  const {row, filtered, value, angles, colour, palette, gain} = window.ZoyaShell;
  const ink='#11171e', blue='#165c9c', red='#c02f42', grey='#414b56', rule='#bcc5d2';
  const xs=[104,260,416,572], left=742, wide=240;
  const font='"Helvetica Neue",Arial,sans-serif';

  function raster(width,height) {
    const canvas = document.createElement('canvas');
    canvas.width=width; canvas.height=height;
    const ctx=canvas.getContext('2d');
    const im=ctx.createImageData(width,height);
    return (values,limit) => {
      for (let i=0; i<values.length; i++) {
        const c=colour(values[i],limit), j=i*4;
        im.data[j]=c[0]; im.data[j+1]=c[1]; im.data[j+2]=c[2]; im.data[j+3]=255;
      }
      ctx.putImageData(im,0,0);
      return canvas;
    };
  }

  // Keep one full cycle visible. Only the four time cursors move on this map.
  const cycle=Array.from({length:401},(_,i)=>row(i/400,.5));
  const heat=new Float32Array(360*400);
  for(let j=0;j<360;j++) {
    for(let i=0;i<400;i++) heat[j*400+i]=value(cycle[i],angles[359-j]);
  }
  const phaseMap=raster(400,360)(heat,5.5);
  const ramp=document.createElement('canvas');
  ramp.width=256; ramp.height=1;
  const pen=ramp.getContext('2d');
  palette.forEach((c,i)=>{pen.fillStyle='rgb('+c.join(',')+')';pen.fillRect(i,0,1,1);});

  window.zoyaShellPlots = canvas => {
    const ctx=canvas.getContext('2d',{alpha:false});
    const tiles=xs.map(()=>raster(360,101));
    function text(x,y,s,size=17,align='left',c=ink,bold=false) {
      ctx.font=(bold?'bold ':'')+size+'px '+font;
      ctx.textBaseline='middle';
      ctx.fillStyle=c; ctx.textAlign=align; ctx.fillText(s,x,y);
    }
    function line(x,y,xx,yy,c=ink,lw=1.3,dash=[]) {
      ctx.strokeStyle=c; ctx.lineWidth=lw; ctx.setLineDash(dash);
      ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(xx,yy);ctx.stroke();ctx.setLineDash([]);
    }
    function dot(x,y,c=ink,square=false,r=4) {
      ctx.beginPath();
      if(square==='triangle') {
        ctx.moveTo(x,y-r-1);ctx.lineTo(x+r,y+r-1);ctx.lineTo(x-r,y+r-1);ctx.closePath();
      } else if(square) ctx.rect(x-r,y-r,2*r,2*r);
      else ctx.arc(x,y,r,0,Math.PI*2);
      ctx.fillStyle=square===true?'white':c; ctx.fill();
      ctx.lineWidth=1.8;ctx.strokeStyle=c;ctx.stroke();
    }
    function heading(x,y,key,label) {
      text(x,y,key,25,'left',ink,true);
      text(x+25,y+1,label,20,'left',ink,true);
    }
    function key(x,y,label,c,dash=[],square=false) {
      line(x,y,x+34,y,c,2.3,dash);dot(x+17,y,c,square,3.5);
      text(x+41,y+1,label,16,'left',c,true);
    }
    function scale(y,label,range) {
      text(464,y,label+'    −'+range,17,'right',grey);
      ctx.drawImage(ramp,476,y-6,121,12);
      text(606,y,'+'+range,17,'left',grey);
    }
    function image(tile,x,y,w,h) {
      ctx.imageSmoothingEnabled=false;
      ctx.drawImage(tile,x,y,w,h);
      ctx.imageSmoothingEnabled=true;
      ctx.strokeStyle=ink; ctx.lineWidth=1.05;ctx.strokeRect(x,y,w,h);
    }
    function tickX(x,y,s) {
      line(x,y,x,y+5);text(x,y+16,String(s).replace('-','−'),16,'center');
    }
    function tickY(x,y,s) {
      line(x-4,y,x,y);text(x-7,y,String(s).replace('-','−'),16,'right');
    }
    function frame(x,y,w,h,lo,hi,levels,show) {
      const Y=v=>y+h*(hi-v)/(hi-lo);
      for(const v of levels) {
        line(x,Y(v),x+w,Y(v),v===0?rule:'#e0e5ee',1);
        if(show) tickY(x,Y(v),v);
      }
      line(x,y,x,y+h);line(x,y+h,x+w,y+h);
      return Y;
    }
    function curve(x,w,Y,data,c,dash=[],lw=2.25) {
      ctx.beginPath();
      for(let i=0;i<data.length;i++) ctx.lineTo(x+w*i/(data.length-1),Y(data[i]));
      ctx.lineJoin='round';ctx.lineWidth=lw;ctx.strokeStyle=c;ctx.setLineDash(dash);ctx.stroke();
      ctx.setLineDash([]);
    }
    function difference(x,w,Y,s) {
      ctx.beginPath();
      for(let i=0;i<=360;i++) ctx.lineTo(x+w*i/360,Y(s.field[i]));
      for(let i=360;i>=0;i--) ctx.lineTo(x+w*i/360,Y(s.mean[i]));
      ctx.closePath();ctx.fillStyle='#f6d8df';ctx.fill();
    }
    function draw(snapshots,arc,angle) {
      ctx.setTransform(canvas.width/1000,0,0,canvas.height/720,0,0);
      ctx.fillStyle='#fff';ctx.fillRect(0,0,1000,720);
      line(664,1,664,717,rule);line(0,254,1000,254,rule);line(0,478,1000,478,rule);
      heading(3,15,'a','Simulated 3D shell');
      scale(16,'Radial offset (mm)',5.5);
      heading(675,15,'b','Phase–angle map');
      text(993,16,'h = 0.5',16,'right',grey);
      heading(3,273,'c','Smoothing error');
      scale(274,arc+'° mean − field (mm)',2);
      heading(675,273,'d','Local time course');
      text(993,274,angle+'°, h = 0.5',16,'right',grey);
      heading(3,496,'e','Mid-height profiles');
      key(295,497,'Field',ink);key(411,497,arc+'° mean',red,[7,4],true);
      text(650,497,'h = 0.5',16,'right',grey);
      heading(675,496,'f','Harmonic response');

      // Map, angular error images and corresponding angular transects.
      const j=angle+180;
      const at = t=>left+t*wide;
      const cursor=38+164*(180-angle)/360;
      image(phaseMap,left,38,wide,164);
      [-150,0,150].forEach(v=>tickY(left,38+164*(180-v)/360,v+'°'));
      line(left,cursor,left+wide,cursor,ink,1.6);
      for(const v of [0,25,50,75,100]) tickX(at(v/100),202,v);
      text(left+wide/2,239,'Phase (%)',17,'center');
      text(12,308,'1',16,'center',grey);text(12,371,'½',16,'center',grey);
      text(12,433,'0',16,'center',grey);
        for(let i=0;i<4;i++) {
        const s=snapshots[i], x=xs[i]-73, w=146;
        const phase=Math.round(s.t*1000)/10;
        text(xs[i],46,'Phase '+phase+'%',17,'center',i===0?blue:ink,true);
        line(at(s.t),38,at(s.t),202,i===0?blue:ink,i===0?2.3:1.2,[5,4]);
        dot(at(s.t),cursor,i===0?blue:ink,false,i===0?4.2:2.7);
        image(tiles[i](s.error,2),x,297,w,142);
        line(x,368,x+w,368,ink,1.4,[6,4]);
        const path=x+w*j/360;
        dot(path,368,ink,true,3.4);
        text(x+w/2,458,s.rms.toFixed(3)+' mm RMS',16,'center',i===0?blue:ink,i===0);
        const Y=frame(x,525,w,138,-5.5,5.5,[-5,0,5],i===0);
        difference(x,w,Y,s);
        line(path,525,path,663,rule,1.2,[3,5]);
        curve(x,w,Y,s.field,ink);
        curve(x,w,Y,s.mean,red,[7,4]);
        dot(path,Y(s.field[j])); dot(path,Y(s.mean[j]),red,true,3.7);
        for(const a of [-120,0,120]) tickX(x+w*(a+180)/360,663,a);
      }
      text(4,704,'Offset (mm)',16,'left',grey);text(341,704,'Angle (°)',17,'center');

      // The local trace shows the entire cycle. Mark only the four sampled phases.
      key(692,303,'Field',ink);key(823,303,arc+'° mean',red,[7,4],true);
      const Y=frame(left,323,wide,104,-5.5,5.5,[-5,0,5],true);
      for(let i=0;i<4;i++) {
        const s=snapshots[i];
        line(at(s.t),323,at(s.t),427,i===0?blue:rule,i===0?1.7:1,[4,4]);
      }
      ctx.save();ctx.translate(689,375);ctx.rotate(-Math.PI/2);
      text(0,0,'mm',16,'center');ctx.restore();
      curve(left,wide,Y,cycle.map(r=>value(r,angles[j])),ink);
      curve(left,wide,Y,cycle.map(r=>value(filtered(r,arc),angles[j])),red,[7,4]);
      for(const s of snapshots) {
        dot(at(s.t),Y(s.field[j]));dot(at(s.t),Y(s.mean[j]),red,true,3.7);
      }
      for(const v of [0,25,50,75,100]) tickX(at(v/100),427,v);
      text(left+wide/2,464,'Phase (%)',17,'center');

      // The transfer function depends on angular width, not on phase or camera.
      const F=frame(left,550,wide,113,-.32,1.08,[0,.5,1],true);
      ctx.save();ctx.translate(689,605);ctx.rotate(-Math.PI/2);
      text(0,0,'Gain',16,'center');ctx.restore();
      const X=n=>left+7+(wide-14)*(n-1)/7;
      [15,30,60].forEach((w,i)=>{
        const c=[blue,grey,red][i], dash=[[],[7,4],[3,3]][i];
        const values=Array.from({length:8},(_,n)=>gain(n+1,w));
        const selected=w===arc;
        const marker=i===2?'triangle':i===1;
        key(686+104*i,528,w+'°',c,dash,marker);
        if(selected) line(683+104*i,542,765+104*i,542,c,2.2);
        curve(X(1),wide-14,F,values,c,dash,selected?2.7:1.65);
        values.forEach((v,n)=>dot(X(n+1),F(v),c,marker,selected?3.9:2.7));
      });
      for(let i=1;i<=8;i++) tickX(X(i),663,i);
      text(left+wide/2,704,'Angular order',17,'center');
    }
    return draw;
  };
})();
