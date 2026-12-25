"use strict";
// Replay the diagnostic, not a new simulation or an interpolated time trace.
const lesson=DATA.lesson;
function resetLesson(){
  $("stepTime").value=1;
  $("fitSite").value=1;
}
function bindLesson(){
  lesson.fields.forEach((f,i)=>$("fitBudget").add(new Option(f.seconds+" s · "+f.n+" readings",i)));
  $("stepTime").oninput=()=>{stop();render();};
  $("runStep").onclick=()=>{
    if(timer){stop();return;}
    const slider=$("stepTime");
    if(+slider.value===+slider.max) slider.value=1;
    $("runStep").textContent="Ⅱ Pause";
    render();
    timer=setInterval(()=>{
      slider.stepUp();
      if(+slider.value===+slider.max) stop();
      render();
    },340);
  };
}

function drawStep(){
  const move=$("move").value, s=lesson.steps[move], n=+$("stepTime").value;
  const t=s.drive_hz.map((_,i)=>(i+1)*lesson.dt_ms), ms=t[n-1], drive=s.drive_hz[n-1];
  const start=s.start, end=s.end, target=s.target_hz, last=t.at(-1);
  $("stepMs").textContent=ms+" ms";
  $("command").textContent="("+start.join(", ")+") → ("+end.join(", ")+") Å";
  if(move==="XY"){
    $("motion").textContent="Stored Δf at z = 0 Å · A: start · B: destination";
    const plane0=preview.plane(0,0);
    const image=heat(0,range200.map(j=>Array.from(plane0.subarray(j*200,j*200+200))),lateral,"x");
    const path={type:"scatter",mode:"lines+markers+text",x:[start[0],end[0]],y:[start[1],end[1]],
      text:["A","B"],textposition:"top center",textfont:{size:16,color:"white"},
      line:{color:"white",dash:"dot"},marker:{size:10,color:"white"},hoverinfo:"skip"};
    plot("commandPlot",[image,path],mapLayout("x (Å)","y (Å)",true));
  }else{
    // Analytical zero-drift stage response for the documented default τz.
    const stage=u=>end[2]+(start[2]-end[2])*Math.exp(-u/15);
    $("motion").textContent="Model z = "+stage(ms).toFixed(3)+" Å · τz = 15 ms · zero drift";
    plot("commandPlot",[
      {x:[0,last],y:[end[2],end[2]],mode:"lines",line:{color:copper,dash:"dash"},name:"Command"},
      {x:[0,...t],y:[0,...t].map(stage),mode:"lines+markers",line:{color:teal},name:"Stage model"},
      ring(ms,stage(ms))],{...xyAxes("Time after command (ms)","Relative z (Å)"),
        showlegend:true,legend:{orientation:"h",y:1.2}});
  }
  const axes=xyAxes("Time after command (ms)","Frequency shift (Hz)");
  axes.xaxis.range=[0,last+5];
  const limits=[...s.drive_hz,target];
  axes.yaxis.range=[Math.min(...limits)-.2,Math.max(...limits)+.2];
  plot("drivePlot",[
    {x:[0,last],y:[target,target],mode:"lines",line:{color:copper,dash:"dash"},name:"Reference"},
    {x:t,y:s.drive_hz,mode:"lines+markers",line:{color:teal},name:"Drive",
      hovertemplate:"%{x} ms · %{y:.4f} Hz<extra></extra>"},
    ring(ms,drive)],axes,pt=>{
      if(pt.curveNumber===1){$("stepTime").value=pt.pointNumber+1;render();}
    });
  const delta=drive-target;
  const error=Math.abs(delta)<.0005?"< 0.0005":Math.abs(delta).toFixed(3);
  $("stepValue").textContent="At "+ms+" ms: drive "+drive.toFixed(3)+" Hz · final reference "+
    target.toFixed(3)+" Hz · absolute difference "+error+" Hz.";
  $("settling").textContent=(move==="XY"?"The lateral command takes effect immediately. ":
    "The stage approaches the new height while the PLL tracks a changing resonance. ")+
    "From "+s.sustained_within_35mHz_ms+" ms through "+last+
    " ms, every recorded drive value is within 0.035 Hz of the final reference.";
}

function drawFit(){
  const f=lesson.fields[+$("fitBudget").value], ids=f.indices, select=$("fitSite");
  if(select.length!==ids.length){
    const index=select.length?+select.value:1;
    select.replaceChildren(...ids.map((i,j)=>new Option("Reading "+(i+1),j)));
    select.value=Math.min(index,ids.length-1);
  }
  const j=+select.value, i=ids[j], [a,b,,dt]=replay.points[i];
  const [drive,phase]=replay.observed[replay.seeds.indexOf(lesson.seed)][i];
  const sample={type:"scatter",mode:"markers",x:ids.map(m=>replay.points[m][0]),
    y:ids.map(m=>replay.points[m][1]),marker:{size:13,color:f.corrected,showscale:true},
    hovertemplate:"(%{x}, %{y}) Å · %{marker.color:.3f} Hz<extra></extra>"};
  const raw=preview.plane(0,0), ix=replay.axis.map(v=>Math.round(v*10));
  const reference=ix.map(y=>ix.map(x=>raw[200*y+x]));
  const scale={colorscale:ibmScale,colorbar:{title:{text:"Hz"},thickness:9,outlinewidth:0,xpad:2}};
  Object.assign(sample.marker,scale,{cmin:fixedRanges[0][0],cmax:fixedRanges[0][1]});
  const field=z=>({type:"heatmap",z,x:replay.axis,y:replay.axis,...scale,
    zmin:fixedRanges[0][0],zmax:fixedRanges[0][1],zsmooth:false,
    hovertemplate:"(%{x:.1f}, %{y:.1f}) Å · %{z:.3f} Hz<extra></extra>"});
  const pick=pt=>{if(pt.curveNumber===0){select.value=pt.pointNumber;render();}};
  for(const [id,trace] of [["sitesPlot",sample],["fitPlot",field(f.fitted)],["refPlot",field(reference)]]){
    const mark=ring(a,b);
    Object.assign(mark.marker,{size:19,color:"transparent"});
    plot(id,[trace,mark],mapLayout("x (Å)","y (Å)",true),id==="sitesPlot"?pick:null);
  }
  $("fitCount").textContent=ids.length+" of "+f.n+" readings at this height";
  $("siteReading").textContent="("+a+", "+b+") Å · "+dt+" ms · drive "+drive.toFixed(3)+
    " Hz · phase "+phase.toFixed(2)+" mrad · estimated Δf "+f.corrected[j].toFixed(3)+" Hz";
  $("correction").textContent=dt===135?"At this site we use the drive directly after the longer dwell.":
    "The correction at this site is "+(f.corrected[j]-drive).toFixed(3)+" Hz relative to the recorded drive.";
}
