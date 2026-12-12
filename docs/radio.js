"use strict";

// The same drawings are used in the live chapter and in its printed version.
// The SVG receives only fixed labels and numeric values from the controls.
const radioLab = (() => {
  const ink = "#163441", teal = "#087967", honey = "#ffd666", rust = "#b4452a";
  const grid = "#aec4c5", muted = "#4d6872", white = "#ffffff", blue = "#295e9d";
  const points = [[1,1,"00"],[-1,1,"01"],[-1,-1,"11"],[1,-1,"10"]];
  const gray = ["00","01","11","10"];
  const levels = [-3,-1,1,3];
  const fmt = n => Number(n.toFixed(3)).toLocaleString("ru-RU");
  const pair = (x,y) => "(" + fmt(x) + "; " + fmt(y) + ")";
  const rad = degrees => degrees * Math.PI / 180;
  const toFixed = x => Math.round(x*100)/100;

  function drawing(title, code, height = 460) {
    let source = '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="'+height+'" viewBox="0 0 800 '+height+'" role="img" aria-label="'+title+'">' +
      '<title>'+title+'</title><style>text{font-family:Segoe UI,Arial,sans-serif}.num{font-family:Consolas,monospace}</style>';
    function rect(x,y,w,h,fill,r = 0) {
      source += '<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+fill+'"/>';
    }
    function line(x1,y1,x2,y2,stroke = grid, width = 2, dash = "") {
      source += '<path d="M'+toFixed(x1)+' '+toFixed(y1)+' L'+toFixed(x2)+' '+toFixed(y2)+'" fill="none" stroke="'+stroke+'" stroke-width="'+width+'" stroke-dasharray="'+dash+'"/>';
    }
    function dot(x,y,r,fill,stroke = fill,sw = 1) {
      source += '<circle cx="'+toFixed(x)+'" cy="'+toFixed(y)+'" r="'+r+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+sw+'"/>';
    }
    function label(x,y,value,size=20,color=ink,weight=600,anchor="middle",mono=false) {
      source += '<text x="'+toFixed(x)+'" y="'+toFixed(y)+'" text-anchor="'+anchor+'" font-size="'+size+'" fill="'+color+'" font-weight="'+weight+'"'+(mono?' class="num"':'')+'>'+value+'</text>';
    }
    function arrow(x1,y1,x2,y2,color=teal) {
      const t=Math.atan2(y2-y1,x2-x1);
      line(x1,y1,x2,y2,color,4);
      for(const offset of [-0.48,0.48]) line(x2,y2,x2-13*Math.cos(t+offset),y2-13*Math.sin(t+offset),color,4);
    }
    function info(y, key, value, color=ink) {
      label(471,y,key,19,muted,500,"start");
      label(471,y+35,value,26,color,700,"start",true);
    }
    rect(0,0,800,height,"#f1f6f5",17);
    rect(25,23,7,30,teal,3);
    label(45,47,title,26,ink,700,"start");
    label(768,45,code,18,muted,600,"end",true);
    return {rect,line,dot,label,arrow,info,finish:()=>source+"</svg>"};
  }

  function result(value,note,d) {
    return {view:"radio",value,note,items:d.finish()};
  }

  function axes(d) {
    d.rect(54,80,352,352,white,10);
    d.line(66,256,395,256,muted);
    d.line(230,90,230,422,muted);
    d.label(393,244,"I",20);
    d.label(246,102,"Q",20);
  }

  function qpsk(index) {
    const d=drawing("Два бита выбирают одну точку","QPSK");
    axes(d);
    const [i,q,bits]=points[index];
    d.dot(230,256,Math.sqrt(2)*98,"none",grid,1.8);
    d.arrow(230,256,230+98*i,256-98*q);
    for(const [x,y,b] of points) {
      const active=bits===b, u=230+x*98,v=256-y*98;
      d.dot(u,v,active?13:8,active?honey:teal,ink,2);
      d.label(u,v-y*24+6,b,23,ink,700,"middle",true);
    }
    d.info(124,"Пара битов",bits);
    d.info(223,"Координаты I и Q",pair(i,q),teal);
    d.info(322,"Фаза от оси I",(45+index*90)+"°",blue);
    return result(bits+" → "+pair(i,q),"В этой карте первый бит выбирает знак Q, второй — знак I. Сравните точку с соседней и с противоположной.",d);
  }

  function pilot(angle,correct) {
    const d=drawing("Известный пилот и поворот канала","QPSK");
    axes(d);
    const pos = a => [230+131*Math.cos(rad(a)),256-131*Math.sin(rad(a))];
    const expected=pos(45), measured=pos(45+angle);
    d.dot(230,256,131,"none",grid,2);
    for(const a of [45,135,225,315]) d.dot(...pos(a),7,white,muted,2);
    d.arrow(230,256,...expected,teal);
    d.arrow(230,256,...measured,rust);
    if (angle!==0) {
      const pts=[];
      for(let j=0;j<=32;j++) {
        const a=rad(45+angle*j/32);
        pts.push([230+58*Math.cos(a),256-58*Math.sin(a)]);
      }
      for(let j=1;j<pts.length;j++)d.line(...pts[j-1],...pts[j],rust,3);
      if(Math.abs(angle)>30)d.arrow(...pts[28],...pts[32],rust);
    }
    d.dot(...expected,12,honey,teal,3);
    d.dot(...measured,7,rust);
    d.info(110,"Известный пилот","45° · (1; 1)",teal);
    d.info(202,"Угол после канала",fmt(45+angle)+"°",rust);
    d.info(294,"Поправка приёмника",fmt(correct?-angle:0)+"°",blue);
    d.label(471,403,"После · "+fmt(correct?45:45+angle)+"°",22,ink,650,"start");
    return result("Остаточный поворот · "+fmt(correct?0:angle)+"°",
      "Канал поворачивает весь пакет одинаково. Один известный пилот позволяет вернуть угол. Амплитуда в этом опыте постоянна.",d);
  }

  function qam(a,b,noise=false) {
    const d=drawing(noise?"К какой точке отнесут отсчёт?":"Две пары битов задают координаты","16-QAM",490);
    const x = t=>225+t*43, y = t=>261-t*43;
    d.rect(53,89,344,344,white,8);
    const i=noise?a:levels[a], q=noise?b:levels[b];
    const col = levels.findLastIndex(v=>i>=v-1);
    const row = levels.findLastIndex(v=>q>=v-1);
    const bits=gray[col]+gray[row];
    d.rect(x(levels[col])-42,y(levels[row])-42,84,84,"#ffedac",6);
    for(const v of [-2,0,2]) {
      d.line(x(v),89,x(v),433,v?grid:muted,1.7,v?"5 5":"");
      d.line(53,y(v),397,y(v),v?grid:muted,1.7,v?"5 5":"");
    }
    for (let j=0;j<4;j++) {
      const v=levels[j];
      d.label(x(v),459,v,19,ink);
      d.label(31,y(v)+6,v,19,ink);
      for(let k=0;k<4;k++){
        d.dot(x(v),y(levels[k]),7,j===col&&k===row?honey:teal,ink,1.5);
        if(!noise)d.label(x(v),y(levels[k])+29,gray[j]+gray[k],17,ink,600,"middle",true);
      }
    }
    d.label(417,267,"I");d.label(225,79,"Q");
    if (noise) {
      d.dot(x(-1),y(3),14,"none",blue,3);
      d.line(x(-1),y(3),x(i),y(q),rust,2.5,"5 3");
      d.dot(x(i),y(q),7,rust,white,2);
      d.info(111,"Передано · 0110","(−1; 3)",blue);
      d.info(193,"Принято",pair(i,q),rust);
      d.info(275,"Ближайшая точка",pair(levels[col],levels[row]),teal);
      d.info(357,"Решение",bits);
      const errors=[...bits].filter((bit,i)=>bit!=="0110"[i]).length;
      return result("Метка "+bits+" · неверных битов "+errors+" из 4",
        "Красная точка — измерение. Жёлтая область определяет решение. На границе выбираем больший уровень по этой оси.",d);
    }
    d.info(110,"Метка",bits);
    d.info(192,"I · первая пара",gray[col]+" → "+i,teal);
    d.info(274,"Q · вторая пара",gray[row]+" → "+q,blue);
    d.info(356,"Энергия I² + Q²",i*i+q*q);
    return result(bits+" → "+pair(i,q),"Углы и внутренние точки имеют разную энергию. Усредните I² + Q² по всем шестнадцати равновероятным точкам.",d);
  }
  function ofdm(offset, level) {
    const d=drawing("Компонента I двух тонов до деления на 8","1 мс",538);
    const n=8, second=2+offset;
    // The second frequency may lie between bins. Inspect all DFT magnitudes.
    const re=[], im=[];
    for (let t=0;t<n;t++) {
      const a=2*Math.PI*t/n;
      re.push((Math.cos(a)+level*Math.cos(second*a))/n);
      im.push((Math.sin(a)+level*Math.sin(second*a))/n);
    }
    const magnitudes=[];
    for(let k=0;k<n;k++){
      let i=0,q=0;
      for(let t=0;t<n;t++) {
        const a=2*Math.PI*t*k/n;
        i+=re[t]*Math.cos(a)+im[t]*Math.sin(a);
        q+=im[t]*Math.cos(a)-re[t]*Math.sin(a);
      }
      magnitudes.push(Math.hypot(i,q));
    }
    d.rect(24,78,752,240,white,12);
    const x=t=>151+t*74;
    for(const [f,amp,mid,color] of [[1,1,145,teal],[second,level,246,blue]]){
      d.label(43,mid+4,fmt(f)+" кГц",18,color,650,"start");
      d.line(x(0),mid,x(8),mid);
      const y=t=>mid-36*amp*Math.cos(2*Math.PI*t*f/n);
      // Only the eight black-edged discs are samples. Curves are visual guides.
      for(let j=0;j<128;j++)d.line(x(j/16),y(j/16),x((j+1)/16),y((j+1)/16),color,2);
      for(let j=0;j<n;j++)d.dot(x(j),y(j),5.5,color,ink,1);
    }
    for(let j=0;j<n;j++)d.label(x(j),304,j,17,muted,500);
    d.label(43,304,"Отсчёт n",17,muted,500,"start");
    d.label(35,357,"Модуль коэффициента после ДПФ",21,ink,650,"start");
    d.line(109,481,733,481);
    magnitudes.forEach((v,k)=>{
      const h=78*v;
      d.rect(x(k)-17,481-h,34,h,k===1?teal:k===2?blue:rust,4);
      d.label(x(k),471-h,fmt(v),17,ink,600);
      d.label(x(k),510,k,18,muted);
    });
    d.label(37,510,"Канал k",17,muted,500,"start");
    const leak=magnitudes.reduce((sum,v,i)=>sum+(i===1||i===2?0:v*v),0);
    const total=magnitudes.reduce((sum,v)=>sum+v*v,0);
    return result("Доля энергии за пределами k = 1 и 2 · "+fmt(100*leak/total)+" %",
      "Вверху показана действительная часть отдельных тонов до масштаба 1/8. Внизу — ДПФ комплексной суммы. Измените частоту второго тона и сравните соседние позиции.",d);
  }

  function prefix(g,delay) {
    const d=drawing("Где заканчивается эхо прошлого блока","OFDM",414);
    const n=8, bad=Math.max(0,delay-g);
    const x=j=>310+57*j;
    function cell(j,y,label,color){
      d.rect(x(j),y,52,48,color,6);
      d.label(x(j)+26,y+31,label,20,ink,700,"middle",true);
    }
    d.label(310,92,"Окно приёмника · 8 отсчётов",19,teal,650,"start");
    d.line(307,103,762,103,teal,3);
    d.label(25,149,"TX",21);
    for(let j=-4;j<n;j++){
      if(j>=0)cell(j,119,"x"+j,"#c6eadf");
      else if(j>=-g)cell(j,119,"x"+(n+j),honey);
      else cell(j,119,"a"+(n+g+j),"#e1e6eb");
    }
    d.label(25,238,"Эхо",19);
    for(let j=0;j<n;j++){
      const origin=j-delay;
      const name=origin< -g?"a"+(n+g+origin):"x"+((origin+n)%n);
      cell(j,207,name,origin< -g?"#ffc3ac":origin<0?honey:"#c6eadf");
    }
    if(delay>0)d.arrow(x(-delay)+26,171,x(0)+26,203,blue);
    d.label(64,239,"Задержка "+delay,18,muted,600,"start");
    for (const [j,txt,color] of [[0,"Текущий блок","#c6eadf"],[1,"Копия хвоста",honey],[2,"Прошлый блок","#e1e6eb"]]){
      const left=34+j*254;
      d.rect(left,284,22,22,color,4);
      d.label(left+32,302,txt,18,ink,500,"start");
    }
    d.rect(32,332,736,55,ink,10);
    d.label(49,366,"Полезное время · "+fmt(100*n/(n+g))+" %",20,white,650,"start");
    d.label(746,366,"Из прошлого блока · "+bad,19,white,600,"end");
    return result("G = "+g+" · задержка "+delay+" · затронуто позиций "+bad,
      bad ? "В начало окна ещё попадают отсчёты a предыдущего блока. Увеличьте префикс." :
        "В окне остались только отсчёты x. Эхо меняет их сумму, поэтому усиление и фазу поднесущих ещё нужно учитывать.",d);
  }
  return {qpsk,pilot,qam,ofdm,prefix};
})();

if (typeof module !== "undefined") module.exports = radioLab;
